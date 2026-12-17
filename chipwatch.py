#!/usr/bin/env python3
"""
chipwatch.py - delta tracker for the AI Chip Diversion Watch repo.

WHAT THIS DOES
--------------
You give it a keyword ("megaspeed", "remote access", "lutnick", "rsi", ...).
It maps the keyword to a TOPIC. Each topic is wired to a fixed set of
PRIMARY sources (Federal Register, SEC EDGAR, DOJ, arXiv, official sites).
It queries those sources, then compares what it finds against
data/known_state.json - the list of documents this repo already cites.
Anything not in that file is reported as NEW. That is the "delta".

    python chipwatch.py topics
    python chipwatch.py check megaspeed
    python chipwatch.py check "remote access" --since 2026-11-01
    python chipwatch.py check all --save
    python chipwatch.py check lutnick --json

DESIGN RULES
------------
1. Standard library only. No pip installs, so it runs anywhere Python 3.9+ runs.
2. Primary sources only. Every adapter hits an official API, an official
   sitemap, or an official page. No news sites, no aggregators.
3. Fail soft. One source being down must not kill the run. Each source's
   error is reported next to its results, and the run continues.
4. Nothing is written unless you pass --save. A plain "check" is read-only.

SEC NOTE
--------
SEC's fair-access policy requires a descriptive User-Agent with contact info.
Set CHIPWATCH_CONTACT="you@example.com" before running. Without it the
script still runs, but SEC may throttle or refuse requests.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Optional

# ---------------------------------------------------------------------------
# Paths and constants
# ---------------------------------------------------------------------------

# The known-state file lives next to this script in data/, so the script works
# no matter which directory you run it from.
REPO_ROOT = Path(__file__).resolve().parent
STATE_PATH = REPO_ROOT / "data" / "known_state.json"

# Network timeout per request, in seconds. Official APIs are usually fast;
# anything slower than this is treated as a soft failure for that source.
TIMEOUT_SECONDS = 25

# Small pause between requests to the same family of hosts. Keeps us well
# inside SEC's 10-requests-per-second limit and is polite to everyone else.
REQUEST_PAUSE_SECONDS = 0.3

# Nvidia's SEC Central Index Key (CIK). Zero-padded to 10 digits for the
# data.sec.gov submissions endpoint.
NVIDIA_CIK = "0001045810"


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class Item:
    """One document found at a source.

    url    - canonical link to the primary document (used as the identity key)
    title  - human-readable title as the source gives it
    date   - ISO date string (YYYY-MM-DD) when the source provides one, else ""
    source - which adapter found it (e.g. "federal_register")
    """
    url: str
    title: str
    date: str = ""
    source: str = ""


@dataclass
class SourceResult:
    """What one source returned during a run: items, or an error string."""
    source: str
    query: str
    items: List[Item] = field(default_factory=list)
    error: Optional[str] = None


# ---------------------------------------------------------------------------
# HTTP layer
# ---------------------------------------------------------------------------
# All network access goes through ONE function, http_get(). The tests replace
# it with a fake, so every adapter can be tested offline with canned responses.

def _user_agent() -> str:
    """Build a User-Agent string. SEC requires contact info in it."""
    contact = os.environ.get("CHIPWATCH_CONTACT", "contact-not-set")
    return f"chipwatch/1.0 (AI chip diversion research; {contact})"


def http_get(url: str) -> str:
    """Fetch a URL and return the body as text.

    Raises urllib.error.URLError / HTTPError on failure; callers catch those
    and record them as a soft error for that source.
    """
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": _user_agent(),
            "Accept": "application/json, application/atom+xml, application/xml, text/html;q=0.9, */*;q=0.5",
        },
    )
    with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as resp:
        charset = resp.headers.get_content_charset() or "utf-8"
        body = resp.read().decode(charset, errors="replace")
    time.sleep(REQUEST_PAUSE_SECONDS)
    return body


# The active fetcher. Tests swap this out via set_fetcher().
_FETCH: Callable[[str], str] = http_get


def set_fetcher(fn: Callable[[str], str]) -> None:
    """Replace the network fetcher (used by tests to run offline)."""
    global _FETCH
    _FETCH = fn


def fetch(url: str) -> str:
    return _FETCH(url)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def normalize_url(url: str) -> str:
    """Reduce a URL to a stable identity key so the same document always
    compares equal, however it was linked.

    - lowercases the scheme and host, and forces https
    - drops a leading "www."
    - drops the #fragment
    - drops a trailing slash on the path
    - keeps the query string (some official URLs need it)
    """
    parts = urllib.parse.urlsplit(url.strip())
    host = parts.netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    path = urllib.parse.unquote(parts.path).rstrip("/") or "/"
    return urllib.parse.urlunsplit(("https", host, path, parts.query, ""))


# Patterns for stable document IDs embedded in official URLs. Matching on these
# means the same document is recognized even when linked from a mirror or a
# different URL form (e.g. arXiv /abs/ vs /pdf/, or a versioned arXiv id).
FR_DOC_RE = re.compile(r"(?<!\d)(20\d{2}-\d{5})(?!\d)")          # Federal Register doc number
ARXIV_RE = re.compile(r"arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5})")   # arXiv id, version dropped
SEC_ACC_RE = re.compile(r"/edgar/data/\d+/(\d{18})/")              # SEC accession number


def identity_keys(url: str) -> set:
    """All the keys that identify one document: its normalized URL, plus any
    official document ID found in it (FR doc number, arXiv id, SEC accession)."""
    keys = {normalize_url(url)}
    low = url.lower()
    if "federalregister" in low:
        for m in FR_DOC_RE.findall(url):
            keys.add("fr:" + m)
    m = ARXIV_RE.search(low)
    if m:
        keys.add("arxiv:" + m.group(1))
    m = SEC_ACC_RE.search(url)
    if m:
        keys.add("sec:" + m.group(1))
    return keys


def to_iso_date(value) -> str:
    """Best-effort conversion of the many date formats sources use to YYYY-MM-DD.

    Handles ISO strings ("2026-12-08", "2026-12-08T10:00:00Z") and unix
    timestamps (DOJ's API returns those as strings). Returns "" if unknown.
    """
    if value is None or value == "":
        return ""
    text = str(value).strip()
    if text.isdigit():
        try:
            return dt.datetime.fromtimestamp(int(text), tz=dt.timezone.utc).date().isoformat()
        except (OverflowError, OSError, ValueError):
            return ""
    match = re.match(r"(\d{4}-\d{2}-\d{2})", text)
    return match.group(1) if match else ""


def contains_any(text: str, terms: Iterable[str]) -> bool:
    """Case-insensitive "does any term appear in text" check."""
    low = text.lower()
    return any(t.lower() in low for t in terms)


# ---------------------------------------------------------------------------
# Source adapters
# ---------------------------------------------------------------------------
# Each adapter takes a query (and sometimes filter terms) and returns a list of
# Items. Adapters only parse; they never decide what is "new" - that happens
# later, in compute_delta(), against the known-state file.

def federal_register(term: str) -> List[Item]:
    """Federal Register public API (no key needed).

    Docs: https://www.federalregister.gov/developers/documentation/api/v1
    We search documents from the Bureau of Industry and Security (BIS), the
    agency that writes export controls, newest first.
    """
    params = [
        ("conditions[term]", term),
        ("conditions[agencies][]", "industry-and-security-bureau"),
        ("order", "newest"),
        ("per_page", "20"),
        ("fields[]", "title"),
        ("fields[]", "html_url"),
        ("fields[]", "publication_date"),
        ("fields[]", "document_number"),
    ]
    url = "https://www.federalregister.gov/api/v1/documents.json?" + urllib.parse.urlencode(params)
    data = json.loads(fetch(url))
    items = []
    for doc in data.get("results", []) or []:
        if not doc.get("html_url"):
            continue
        items.append(Item(
            url=doc["html_url"],
            title=f'{doc.get("title", "").strip()} (FR Doc. {doc.get("document_number", "?")})',
            date=to_iso_date(doc.get("publication_date")),
            source="federal_register",
        ))
    return items


def sec_submissions(cik: str = NVIDIA_CIK, forms: Iterable[str] = ("10-K", "10-Q", "8-K")) -> List[Item]:
    """SEC EDGAR submissions API: the company's recent filings list.

    Endpoint: https://data.sec.gov/submissions/CIK##########.json
    The "recent" block holds parallel arrays (form[i], filingDate[i], ...),
    so we zip them together by index.
    """
    url = f"https://data.sec.gov/submissions/CIK{cik}.json"
    data = json.loads(fetch(url))
    recent = (data.get("filings") or {}).get("recent") or {}
    wanted = set(forms)
    cik_int = str(int(cik))  # Archive paths use the CIK without leading zeros.
    items = []
    for i, form in enumerate(recent.get("form", [])):
        if form not in wanted:
            continue
        accession = recent["accessionNumber"][i]
        primary_doc = recent["primaryDocument"][i]
        items.append(Item(
            url=f"https://www.sec.gov/Archives/edgar/data/{cik_int}/{accession.replace('-', '')}/{primary_doc}",
            title=f'{data.get("name", "Company")} {form} ({recent.get("reportDate", [""] * (i + 1))[i] or "period n/a"})',
            date=to_iso_date(recent["filingDate"][i]),
            source="sec_submissions",
        ))
    return items[:20]


def sec_fulltext(query: str, forms: str = "10-K,10-Q,8-K", ciks: str = "") -> List[Item]:
    """SEC EDGAR full-text search (the API behind efts.sec.gov).

    Finds any filer's 10-K/10-Q/8-K text that mentions the phrase. Useful for
    catching other companies (server makers, cloud firms) disclosing diversion.
    Each hit's _id is "<accession>:<filename>".
    """
    params = {"q": f'"{query}"', "forms": forms}
    if ciks:
        params["ciks"] = ciks  # restrict to one filer, e.g. Nvidia
    # quote_via=quote encodes spaces as %20; EFTS returns HTTP 500 for "+".
    url = "https://efts.sec.gov/LATEST/search-index?" + urllib.parse.urlencode(params, quote_via=urllib.parse.quote)
    data = json.loads(fetch(url))
    items = []
    for hit in ((data.get("hits") or {}).get("hits") or [])[:20]:
        src = hit.get("_source") or {}
        hit_id = hit.get("_id", "")
        if ":" not in hit_id or not src.get("ciks"):
            continue
        accession, filename = hit_id.split(":", 1)
        cik_int = str(int(src["ciks"][0]))
        names = ", ".join(src.get("display_names") or []) or "Unknown filer"
        items.append(Item(
            url=f"https://www.sec.gov/Archives/edgar/data/{cik_int}/{accession.replace('-', '')}/{filename}",
            title=f'{names} - {src.get("form", "?")} mentioning "{query}"',
            date=to_iso_date(src.get("file_date")),
            source="sec_fulltext",
        ))
    return items


def doj_press(terms: Iterable[str], title_filters: Iterable[str] = ("Export", "Divert", "Smuggl", "China")) -> List[Item]:
    """US Department of Justice press-release API.

    Endpoint: https://www.justice.gov/api/v1/press_releases.json
    Tested behavior (Dec 2026): the API's parameters[title] filter works as a
    substring match on titles, but its keyword filter is ignored. So we ask for
    the newest 50 releases whose TITLE contains each filter word, then keep only
    releases whose title or body mentions one of our topic terms.
    """
    terms = list(terms)
    items, seen = [], set()
    for word in title_filters:
        params = {"pagesize": "50", "sort": "date", "direction": "DESC", "parameters[title]": word}
        url = "https://www.justice.gov/api/v1/press_releases.json?" + urllib.parse.urlencode(params)
        data = json.loads(fetch(url))
        for rel in data.get("results", []) or []:
            title = (rel.get("title") or "").strip()
            body = rel.get("body") or ""
            link = rel.get("url") or ""
            if link.startswith("/"):
                link = "https://www.justice.gov" + link
            if not link or link in seen or not contains_any(title + " " + body, terms):
                continue
            seen.add(link)
            items.append(Item(url=link, title=title, date=to_iso_date(rel.get("date")), source="doj_press"))
    items.sort(key=lambda it: it.date, reverse=True)
    return items


ATOM_NS = {"a": "http://www.w3.org/2005/Atom"}


def arxiv(query: str) -> List[Item]:
    """arXiv API (Atom feed), newest submissions first.

    Docs: https://info.arxiv.org/help/api/user-manual.html
    The query is searched across all fields.
    """
    # A query that already uses arXiv field syntax (abs:, ti:, all:, AND) is
    # passed through as-is; plain text is searched as an exact phrase.
    search = query if re.search(r"\b(abs|ti|all|au|cat):", query) else f'all:"{query}"'
    params = {
        "search_query": search,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
        "max_results": "15",
    }
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(params)
    root = ET.fromstring(fetch(url))
    items = []
    for entry in root.findall("a:entry", ATOM_NS):
        link = (entry.findtext("a:id", default="", namespaces=ATOM_NS) or "").strip()
        title = " ".join((entry.findtext("a:title", default="", namespaces=ATOM_NS) or "").split())
        if link:
            items.append(Item(url=link, title=title,
                              date=to_iso_date(entry.findtext("a:published", default="", namespaces=ATOM_NS)),
                              source="arxiv"))
    return items


SITEMAP_NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def sitemap(sitemap_url: str, terms: Iterable[str], label: str) -> List[Item]:
    """Read an official site's sitemap.xml and keep URLs whose path matches.

    Works for sites with no API (Anthropic, Epoch AI). The sitemap gives us
    every public page plus, usually, a last-modified date. If the sitemap is
    an index pointing at child sitemaps, we follow one level down.
    """
    root = ET.fromstring(fetch(sitemap_url))
    terms = [t.lower() for t in terms]
    locs: List[tuple] = []

    # Sitemap index: follow each child sitemap (one level only, max 10).
    children = root.findall("s:sitemap", SITEMAP_NS)
    if children:
        for child in children[:10]:
            child_url = child.findtext("s:loc", default="", namespaces=SITEMAP_NS).strip()
            if not child_url:
                continue
            try:
                child_root = ET.fromstring(fetch(child_url))
            except (urllib.error.URLError, ET.ParseError, TimeoutError):
                continue  # one broken child sitemap should not sink the rest
            for u in child_root.findall("s:url", SITEMAP_NS):
                locs.append((u.findtext("s:loc", default="", namespaces=SITEMAP_NS),
                             u.findtext("s:lastmod", default="", namespaces=SITEMAP_NS)))
    else:
        for u in root.findall("s:url", SITEMAP_NS):
            locs.append((u.findtext("s:loc", default="", namespaces=SITEMAP_NS),
                         u.findtext("s:lastmod", default="", namespaces=SITEMAP_NS)))

    items = []
    for loc, lastmod in locs:
        loc = (loc or "").strip()
        # Match on the URL path only; titles are not in sitemaps.
        path = urllib.parse.urlsplit(loc).path.lower()
        if loc and any(t in path for t in terms):
            slug = path.rstrip("/").rsplit("/", 1)[-1].replace("-", " ")
            items.append(Item(url=loc, title=f"{label}: {slug}", date=to_iso_date(lastmod), source=f"sitemap:{label}"))
    # Newest first when dates exist.
    items.sort(key=lambda it: it.date, reverse=True)
    return items[:25]


HREF_RE = re.compile(r'<a\b[^>]*href="([^"#]+)"[^>]*>(.*?)</a>', re.IGNORECASE | re.DOTALL)
TAG_RE = re.compile(r"<[^>]+>")


def page_links(page_url: str, terms: Iterable[str], label: str) -> List[Item]:
    """Scan one official listing page (e.g. a committee's hearings page) for
    links whose text or URL mentions any of our terms.

    This is the fallback for official sites with neither an API nor a usable
    sitemap. It is deliberately simple: no JavaScript, just the served HTML.
    """
    html = fetch(page_url)
    terms = list(terms)
    seen = set()
    items = []
    for href, inner in HREF_RE.findall(html):
        text = " ".join(TAG_RE.sub(" ", inner).split())
        absolute = urllib.parse.urljoin(page_url, href)
        key = normalize_url(absolute)
        if key in seen or not contains_any(text + " " + absolute, terms):
            continue
        seen.add(key)
        items.append(Item(url=absolute, title=f"{label}: {text or absolute}", source=f"page:{label}"))
    return items[:25]


# ---------------------------------------------------------------------------
# Topic registry
# ---------------------------------------------------------------------------
# A topic = aliases (keywords that select it) + a list of (label, callable)
# source jobs. Each job is a zero-argument lambda so it can be run, timed and
# error-trapped uniformly in run_topic().

# Words that mark a DOJ release as being about AI-chip diversion. "super
# intelligence" is included because late-2026 DOJ releases use the
# government's new term "Super Intelligence (SI)" in place of "AI".
DIVERSION_TERMS = ["nvidia", "gpu", "graphics processing", "megaspeed", "artificial intelligence",
                   "super intelligence", "ai chip", "semiconductor"]

TOPICS: Dict[str, dict] = {
    "diversion-cases": {
        "description": "Criminal cases: SDNY Liaw/Chang/Shao (Megaspeed), SDTX Operation Gatekeeper, new indictments",
        "aliases": ["megaspeed", "smuggling", "smuggled", "diversion", "supermicro", "super micro",
                    "liaw", "shao", "gatekeeper", "indictment", "doj"],
        "jobs": [
            ("DOJ press releases", lambda: doj_press(DIVERSION_TERMS)),
            ("SEC full-text: 'Megaspeed' (any filer)", lambda: sec_fulltext("Megaspeed")),
        ],
    },
    "export-rules": {
        "description": "BIS rules: remote-access IFR, Entity List, H200 licensing, chip-security mandates",
        "aliases": ["remote access", "entity list", "bis", "export rule", "h200", "tpp", "chip security",
                    "federal register", "license"],
        "jobs": [
            ("Federal Register: advanced computing", lambda: federal_register("advanced computing")),
            ("Federal Register: Entity List", lambda: federal_register("Entity List")),
            ("Federal Register: remote access", lambda: federal_register("remote access")),
        ],
    },
    "nvidia-filings": {
        "description": "Nvidia's own SEC filings (Singapore billing, export-control risk factors)",
        "aliases": ["nvidia", "nvda", "singapore", "10-k", "10-q", "sec", "fleet intelligence", "huang"],
        "jobs": [
            ("SEC EDGAR: Nvidia filings", lambda: sec_submissions(NVIDIA_CIK)),
            ("SEC full-text: Nvidia filings mentioning 'export control'", lambda: sec_fulltext("export control", ciks=NVIDIA_CIK)),
        ],
    },
    "hearings": {
        "description": "Congressional record: Senate Banking (Huang, Lutnick), House Foreign Affairs / China Select",
        "aliases": ["lutnick", "hearing", "senate", "house", "testimony", "transcript", "congress", "warren", "scott"],
        "jobs": [
            ("Senate Banking hearings page", lambda: page_links(
                "https://www.banking.senate.gov/hearings", ["export", "nvidia", "lutnick", "chip"], "Senate Banking")),
            ("House Foreign Affairs press releases", lambda: page_links(
                "https://foreignaffairs.house.gov/news/press-releases", ["nvidia", "huang", "chip", "export", "megaspeed"],
                "House Foreign Affairs")),
            ("BIS news and updates", lambda: page_links(
                "https://www.bis.gov/news-updates", ["chip", "semiconductor", "advanced computing", "entity list",
                                                    "remote access", "gpu", "super intelligence"], "BIS")),
        ],
    },
    "lab-security": {
        "description": "Frontier-lab security: distillation, weights theft, state-sponsored misuse, insider cases",
        "aliases": ["distillation", "weights", "theft", "espionage", "insider", "lab security", "gtg-1002", "ding"],
        "jobs": [
            ("Anthropic sitemap", lambda: sitemap("https://www.anthropic.com/sitemap.xml",
                                                  ["distillation", "espionage", "threat", "risk-report", "security"], "Anthropic")),
            ("arXiv: model weight security", lambda: arxiv('abs:"model weights" AND abs:security')),
            ("DOJ: AI trade secrets", lambda: doj_press(["artificial intelligence", "super intelligence", "ai model"],
                                                 title_filters=("Trade Secret", "Espionage"))),
        ],
    },
    "rsi-capabilities": {
        "description": "Recursive self-improvement / automated AI R&D thresholds and the US-China capability gap",
        "aliases": ["rsi", "sri", "recursive", "self-improvement", "automated r&d", "model 7", "aeci", "eci",
                    "capability gap", "benchmark", "rsp"],
        "jobs": [
            ("Anthropic sitemap: risk reports / RSP", lambda: sitemap("https://www.anthropic.com/sitemap.xml",
                                                                     ["risk-report", "aird", "responsible-scaling", "rsp"], "Anthropic")),
            ("Epoch AI sitemap: China / ECI", lambda: sitemap("https://epoch.ai/sitemap.xml",
                                                             ["china", "eci", "huawei", "capabilities-index"], "Epoch AI")),
            ("arXiv: automated AI R&D", lambda: arxiv('abs:"automated AI research" OR abs:"recursive self-improvement"')),
        ],
    },
    "compute-balance": {
        "description": "US vs China compute estimates, Huawei output, smuggled-compute estimates",
        "aliases": ["compute", "huawei", "ascend", "hbm", "china compute", "net assessment", "b300"],
        "jobs": [
            ("arXiv: export controls + China", lambda: arxiv('abs:"export controls" AND abs:China')),
            ("arXiv: AI chips + verification/smuggling", lambda: arxiv('abs:"AI chips" AND (abs:smuggling OR abs:verification)')),
            ("Epoch AI sitemap: Huawei / China", lambda: sitemap("https://epoch.ai/sitemap.xml",
                                                                ["huawei", "china"], "Epoch AI")),
        ],
    },
    "china-official": {
        "description": "PRC government statements: MOFCOM and Foreign Ministry (English sites)",
        "aliases": ["mofcom", "beijing", "prc", "china official", "foreign ministry", "countermeasures", "cac"],
        "jobs": [
            ("MOFCOM English news", lambda: page_links(
                "https://english.mofcom.gov.cn/", ["export control", "semiconductor", "chip", "countermeasure"], "MOFCOM")),
            ("PRC Foreign Ministry press conferences", lambda: page_links(
                "https://www.fmprc.gov.cn/eng/xw/fyrbt/", ["press conference"], "MFA")),
        ],
    },
}


def resolve_topics(keyword: str) -> List[str]:
    """Map a user keyword to one or more topic names.

    - "all" returns every topic.
    - An exact topic name returns that topic.
    - Otherwise any topic whose alias appears in the keyword (or vice versa)
      is selected. An empty list means "no match": the caller then runs a
      free-text search instead.
    """
    kw = keyword.strip().lower()
    if kw == "all":
        return list(TOPICS)
    if kw in TOPICS:
        return [kw]
    hits = []
    for name, spec in TOPICS.items():
        if any(_phrase_match(alias, kw) for alias in spec["aliases"]):
            hits.append(name)
    return hits


def _phrase_match(alias: str, keyword: str) -> bool:
    """True when the alias appears in the keyword as whole word(s), or the
    keyword appears in the alias as whole word(s).

    Whole-word matching matters: a plain substring test would let the alias
    "sec" match the keyword "security" and pull in the wrong topic.
    """
    def has(needle: str, hay: str) -> bool:
        return re.search(r"(?<![\w-])" + re.escape(needle) + r"(?![\w-])", hay) is not None
    return has(alias, keyword) or has(keyword, alias)


def freetext_jobs(keyword: str) -> List[tuple]:
    """Jobs for a keyword that matched no topic: search every searchable
    primary source for the raw phrase."""
    return [
        ("Federal Register (BIS)", lambda: federal_register(keyword)),
        ("SEC full-text", lambda: sec_fulltext(keyword)),
        ("DOJ press releases", lambda: doj_press([keyword])),
        ("arXiv", lambda: arxiv(keyword)),
    ]


# ---------------------------------------------------------------------------
# Known state (what the repo already cites)
# ---------------------------------------------------------------------------

def load_state(path: Optional[Path] = None) -> dict:
    """Load data/known_state.json. Missing file = empty state, not an error.
    The path is looked up at call time so tests can point STATE_PATH elsewhere."""
    path = path or STATE_PATH
    if not path.exists():
        return {"version": 1, "updated": "", "known": {}}
    with path.open("r", encoding="utf-8") as fh:
        state = json.load(fh)
    state.setdefault("known", {})
    return state


def save_state(state: dict, path: Optional[Path] = None) -> None:
    """Write state atomically: write a temp file, then rename over the real one,
    so a crash mid-write cannot leave a half-written JSON file behind."""
    path = path or STATE_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    state["updated"] = dt.date.today().isoformat()
    tmp = path.with_suffix(".json.tmp")
    with tmp.open("w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=2, ensure_ascii=False, sort_keys=True)
        fh.write("\n")
    tmp.replace(path)


def known_keys(state: dict) -> set:
    """Every known URL, normalized, across all topics. A document already cited
    under one topic is not "new" just because a different topic found it."""
    keys = set()
    for entries in state.get("known", {}).values():
        for entry in entries:
            keys |= identity_keys(entry["url"])
    return keys


def compute_delta(results: List[SourceResult], state: dict, since: str = "") -> List[SourceResult]:
    """Filter each source's items down to those the repo does not know yet.

    since - optional YYYY-MM-DD. Items with a date older than this are dropped.
            Items with NO date are kept (we cannot prove they are old).
    Also de-duplicates across sources within the same run.
    """
    known = known_keys(state)
    seen_this_run = set()
    out = []
    for res in results:
        fresh = []
        for item in res.items:
            keys = identity_keys(item.url)
            if keys & known or keys & seen_this_run:
                continue
            if since and item.date and item.date < since:
                continue
            seen_this_run |= keys
            fresh.append(item)
        out.append(SourceResult(source=res.source, query=res.query, items=fresh, error=res.error))
    return out


def record_new(state: dict, topic: str, delta: List[SourceResult]) -> int:
    """Add delta items to the state under the given topic. Returns count added."""
    bucket = state.setdefault("known", {}).setdefault(topic, [])
    existing = {normalize_url(e["url"]) for e in bucket}
    added = 0
    today = dt.date.today().isoformat()
    for res in delta:
        for item in res.items:
            key = normalize_url(item.url)
            if key in existing:
                continue
            bucket.append({"url": item.url, "title": item.title, "date": item.date,
                           "source": item.source, "first_seen": today})
            existing.add(key)
            added += 1
    return added


# ---------------------------------------------------------------------------
# Running
# ---------------------------------------------------------------------------

def run_jobs(jobs: List[tuple]) -> List[SourceResult]:
    """Run each source job, trapping errors so one failure does not stop the
    others. The error text is kept and shown to the user."""
    results = []
    for label, job in jobs:
        try:
            results.append(SourceResult(source=label, query=label, items=job()))
        except urllib.error.HTTPError as exc:
            results.append(SourceResult(source=label, query=label, error=f"HTTP {exc.code}"))
        except urllib.error.URLError as exc:
            results.append(SourceResult(source=label, query=label, error=f"network: {exc.reason}"))
        except (json.JSONDecodeError, ET.ParseError) as exc:
            results.append(SourceResult(source=label, query=label, error=f"unparseable response: {exc}"))
        except (TimeoutError, KeyError, IndexError, ValueError) as exc:
            results.append(SourceResult(source=label, query=label, error=f"{type(exc).__name__}: {exc}"))
    return results


def print_report(topic: str, description: str, delta: List[SourceResult], totals: Dict[str, int]) -> None:
    """Human-readable report for one topic."""
    print(f"\n=== {topic} ===")
    print(f"    {description}")
    for res in delta:
        fetched = totals.get(res.source, 0)
        if res.error:
            print(f"  [!] {res.source}: {res.error}")
            continue
        print(f"  [{len(res.items):>2} new / {fetched:>2} checked] {res.source}")
        for item in res.items:
            date = item.date or "no date"
            print(f"       + {date}  {item.title}")
            print(f"                     {item.url}")


def cmd_topics(_args) -> int:
    """`topics` subcommand: list topics, aliases and sources."""
    for name, spec in TOPICS.items():
        print(f"{name}\n    {spec['description']}")
        print(f"    keywords: {', '.join(spec['aliases'])}")
        for label, _ in spec["jobs"]:
            print(f"    source:   {label}")
    print("\nAny other keyword runs a free-text search across Federal Register, SEC, DOJ and arXiv.")
    return 0


def cmd_check(args) -> int:
    """`check` subcommand: query sources, diff against known state, report."""
    if args.since and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", args.since):
        print("--since must be YYYY-MM-DD", file=sys.stderr)
        return 2

    state = load_state()
    topic_names = resolve_topics(args.keyword)
    plan = []
    if topic_names:
        for name in topic_names:
            plan.append((name, TOPICS[name]["description"], TOPICS[name]["jobs"]))
    else:
        plan.append((f"free-text:{args.keyword}", f'No topic matched "{args.keyword}"; searching all sources',
                     freetext_jobs(args.keyword)))

    report = []
    total_new = 0
    any_success = False
    for name, description, jobs in plan:
        raw = run_jobs(jobs)
        totals = {r.source: len(r.items) for r in raw}
        any_success = any_success or any(r.error is None for r in raw)
        delta = compute_delta(raw, state, since=args.since or "")
        total_new += sum(len(r.items) for r in delta)
        if args.save:
            record_new(state, name, delta)
        report.append({"topic": name, "description": description,
                       "sources": [{"source": r.source, "checked": totals.get(r.source, 0), "error": r.error,
                                    "new": [asdict(i) for i in r.items]} for r in delta]})
        if not args.json:
            print_report(name, description, delta, totals)

    if args.save:
        save_state(state)

    if args.json:
        print(json.dumps({"keyword": args.keyword, "since": args.since, "total_new": total_new,
                          "saved": bool(args.save), "results": report}, indent=2, ensure_ascii=False))
    else:
        print(f"\n{total_new} new item(s) not yet in the repo." + (" Saved to known state." if args.save and total_new else ""))
        if not args.save and total_new:
            print("Run again with --save to mark them as known.")

    # Exit codes: 0 = ran fine, 3 = every source failed (likely offline).
    return 0 if any_success else 3


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Check primary sources for AI-chip-diversion updates the repo does not know yet.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_topics = sub.add_parser("topics", help="list tracked topics and sources")
    p_topics.set_defaults(func=cmd_topics)

    p_check = sub.add_parser("check", help="query sources for a keyword and report the delta")
    p_check.add_argument("keyword", help='topic keyword, topic name, free text, or "all"')
    p_check.add_argument("--since", default="", help="only show items dated on/after YYYY-MM-DD")
    p_check.add_argument("--save", action="store_true", help="record new items in data/known_state.json")
    p_check.add_argument("--json", action="store_true", help="machine-readable output")
    p_check.set_defaults(func=cmd_check)
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
