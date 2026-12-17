"""
Offline tests for chipwatch.py.

Every network call is replaced with a fake fetcher that returns canned
responses shaped like the real APIs. That lets us check parsing, topic
routing, delta logic and state saving without touching the internet.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

# Make the repo root importable no matter where the tests are run from.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import chipwatch as cw  # noqa: E402


# --- Canned responses, shaped like each real API --------------------------

FR_JSON = json.dumps({"results": [
    {"title": "Addressing Remote Access to Advanced Semiconductors", "document_number": "2026-23529",
     "html_url": "https://www.federalregister.gov/documents/2026/11/19/2026-23529/addressing-remote-access",
     "publication_date": "2026-11-19"},
    {"title": "Additions to the Entity List", "document_number": "2027-00001",
     "html_url": "https://www.federalregister.gov/documents/2027/01/05/2027-00001/additions-to-the-entity-list",
     "publication_date": "2027-01-05"},
]})

SEC_SUBMISSIONS_JSON = json.dumps({"name": "NVIDIA CORP", "filings": {"recent": {
    "form": ["10-Q", "4", "10-K"],
    "accessionNumber": ["0001045810-26-000300", "0001045810-26-000299", "0001045810-25-000023"],
    "primaryDocument": ["nvda-20261026.htm", "xslF345X05/form4.xml", "nvda-20250126.htm"],
    "filingDate": ["2026-11-19", "2026-11-18", "2025-02-26"],
    "reportDate": ["2026-10-26", "", "2025-01-26"],
}}})

SEC_FTS_JSON = json.dumps({"hits": {"hits": [
    {"_id": "0000950170-26-000777:smci-10q.htm",
     "_source": {"ciks": ["0001375365"], "display_names": ["Super Micro Computer, Inc."],
                 "form": "10-Q", "file_date": "2026-11-10"}},
]}})

DOJ_JSON = json.dumps({"results": [
    {"title": "Three Defendants Charged in Superseding Indictment with Conspiring to Divert U.S. Technology to China",
     "url": "https://www.justice.gov/opa/pr/three-defendants-charged-superseding-indictment-conspiring-divert-us-technology-china",
     "date": "1796774400", "body": "servers integrating Nvidia GPUs ... Megaspeed"},
    {"title": "Man Sentenced for Unrelated Fraud", "url": "/opa/pr/unrelated", "date": "1796774400",
     "body": "bank fraud"},
    {"title": "New GPU Export Case Unsealed", "url": "/opa/pr/new-gpu-case", "date": "1797379200",
     "body": "export control violations involving Nvidia H200 GPUs"},
]})

ARXIV_XML = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry><id>http://arxiv.org/abs/2612.07852v1</id><title>A US-China Net
     Assessment in AI Compute</title><published>2026-12-03T00:00:00Z</published></entry>
  <entry><id>http://arxiv.org/abs/2701.00001v1</id><title>New Paper on Chip Smuggling</title>
     <published>2027-01-02T00:00:00Z</published></entry>
</feed>"""

SITEMAP_XML = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://www.anthropic.com/news/risk-report-updates</loc><lastmod>2026-12-10</lastmod></url>
  <url><loc>https://www.anthropic.com/news/new-risk-report-2027</loc><lastmod>2027-02-01</lastmod></url>
  <url><loc>https://www.anthropic.com/careers</loc><lastmod>2027-02-01</lastmod></url>
</urlset>"""

SITEMAP_INDEX_XML = """<?xml version="1.0" encoding="UTF-8"?>
<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <sitemap><loc>https://epoch.ai/sitemap-1.xml</loc></sitemap>
</sitemapindex>"""

EPOCH_CHILD_XML = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://epoch.ai/data-insights/us-vs-china-eci</loc><lastmod>2026-01-06</lastmod></url>
  <url><loc>https://epoch.ai/data-insights/huawei-output-2027</loc><lastmod>2027-01-15</lastmod></url>
</urlset>"""

HEARINGS_HTML = """<html><body>
  <a href="/hearings/oversight-of-us-export-controls">Oversight of U.S. Export Controls</a>
  <a href="/hearings/prudential-regulators">Oversight of Prudential Regulators</a>
  <a href="https://www.banking.senate.gov/imo/media/doc/lutnick_testimony_12-17-26.pdf">Lutnick testimony</a>
</body></html>"""


def fake_fetch(url: str) -> str:
    """Route each URL to its canned response, the way the real network would."""
    if "federalregister.gov/api" in url:
        return FR_JSON
    if "data.sec.gov/submissions" in url:
        return SEC_SUBMISSIONS_JSON
    if "efts.sec.gov" in url:
        return SEC_FTS_JSON
    if "justice.gov/api" in url:
        return DOJ_JSON
    if "export.arxiv.org" in url:
        return ARXIV_XML
    if url == "https://www.anthropic.com/sitemap.xml":
        return SITEMAP_XML
    if url == "https://epoch.ai/sitemap.xml":
        return SITEMAP_INDEX_XML
    if url == "https://epoch.ai/sitemap-1.xml":
        return EPOCH_CHILD_XML
    if "banking.senate.gov/hearings" in url:
        return HEARINGS_HTML
    raise cw.urllib.error.URLError("no canned response for " + url)


class AdapterParsing(unittest.TestCase):
    """Each adapter turns its source's format into Items correctly."""

    def setUp(self):
        cw.set_fetcher(fake_fetch)

    def test_federal_register(self):
        items = cw.federal_register("remote access")
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0].date, "2026-11-19")
        self.assertIn("2026-23529", items[0].title)

    def test_sec_submissions_filters_forms_and_builds_archive_url(self):
        items = cw.sec_submissions()
        self.assertEqual([i.title.split()[2] for i in items], ["10-Q", "10-K"])  # Form 4 dropped
        self.assertEqual(items[1].url,
                         "https://www.sec.gov/Archives/edgar/data/1045810/000104581025000023/nvda-20250126.htm")

    def test_sec_fulltext(self):
        items = cw.sec_fulltext("diverted to China")
        self.assertEqual(items[0].url,
                         "https://www.sec.gov/Archives/edgar/data/1375365/000095017026000777/smci-10q.htm")

    def test_doj_filters_and_absolutizes(self):
        items = cw.doj_press(["nvidia", "gpu"])
        urls = [i.url for i in items]
        self.assertEqual(len(items), 2)  # the unrelated fraud release is dropped
        self.assertIn("https://www.justice.gov/opa/pr/new-gpu-case", urls)
        self.assertRegex(items[0].date, r"^\d{4}-\d{2}-\d{2}$")

    def test_arxiv_collapses_whitespace_in_titles(self):
        items = cw.arxiv("export controls")
        self.assertEqual(items[0].title, "A US-China Net Assessment in AI Compute")

    def test_sitemap_filters_by_path(self):
        items = cw.sitemap("https://www.anthropic.com/sitemap.xml", ["risk-report"], "Anthropic")
        self.assertEqual(len(items), 2)          # careers page dropped
        self.assertEqual(items[0].date, "2027-02-01")  # newest first

    def test_sitemap_index_follows_children(self):
        items = cw.sitemap("https://epoch.ai/sitemap.xml", ["china", "huawei"], "Epoch AI")
        self.assertEqual(len(items), 2)

    def test_page_links(self):
        items = cw.page_links("https://www.banking.senate.gov/hearings", ["export", "lutnick"], "Senate Banking")
        self.assertEqual(len(items), 2)
        self.assertTrue(items[0].url.startswith("https://www.banking.senate.gov/hearings/"))


class DeltaLogic(unittest.TestCase):
    """The core promise: only report what the repo does not already know."""

    def setUp(self):
        cw.set_fetcher(fake_fetch)
        self.state = {"known": {"export-rules": [
            # Same document as the FR API returns, linked differently (www, trailing slash).
            {"url": "https://federalregister.gov/documents/2026/11/19/2026-23529/addressing-remote-access/"}]}}

    def test_known_items_are_suppressed_after_normalization(self):
        raw = cw.run_jobs([("FR", lambda: cw.federal_register("x"))])
        delta = cw.compute_delta(raw, self.state)
        self.assertEqual([i.date for i in delta[0].items], ["2027-01-05"])

    def test_since_filter_keeps_undated_items(self):
        raw = [cw.SourceResult("s", "s", items=[cw.Item("https://a.gov/1", "old", "2026-01-01"),
                                                 cw.Item("https://a.gov/2", "undated", ""),
                                                 cw.Item("https://a.gov/3", "new", "2027-01-01")])]
        delta = cw.compute_delta(raw, {"known": {}}, since="2026-12-01")
        self.assertEqual([i.title for i in delta[0].items], ["undated", "new"])

    def test_duplicates_across_sources_reported_once(self):
        same = cw.Item("https://a.gov/doc", "dup", "2027-01-01")
        raw = [cw.SourceResult("s1", "s1", items=[same]), cw.SourceResult("s2", "s2", items=[same])]
        delta = cw.compute_delta(raw, {"known": {}})
        self.assertEqual(sum(len(r.items) for r in delta), 1)

    def test_errors_do_not_stop_other_sources(self):
        def boom():
            raise cw.urllib.error.URLError("down")
        raw = cw.run_jobs([("broken", boom), ("FR", lambda: cw.federal_register("x"))])
        self.assertEqual(raw[0].error, "network: down")
        self.assertEqual(len(raw[1].items), 2)


    def test_same_document_via_mirror_or_other_url_form_is_known(self):
        state = {"known": {"x": [
            {"url": "https://thefederalregister.org/documents/2026-23529/addressing-remote-access-to-advanced-semiconductors"},
            {"url": "https://arxiv.org/pdf/2612.07852"}]}}
        raw = cw.run_jobs([("FR", lambda: cw.federal_register("x")), ("arXiv", lambda: cw.arxiv("x"))])
        delta = cw.compute_delta(raw, state)
        titles = [i.title for r in delta for i in r.items]
        self.assertEqual(len(titles), 2)  # only the genuinely new FR doc and arXiv paper
        self.assertTrue(any("2027-00001" in t for t in titles))
        self.assertIn("New Paper on Chip Smuggling", titles)


class TopicRouting(unittest.TestCase):

    def test_keywords(self):
        self.assertEqual(cw.resolve_topics("megaspeed"), ["diversion-cases"])
        self.assertEqual(cw.resolve_topics("Remote Access"), ["export-rules"])
        self.assertEqual(cw.resolve_topics("SRI"), ["rsi-capabilities"])
        self.assertEqual(cw.resolve_topics("lutnick"), ["hearings"])
        self.assertEqual(cw.resolve_topics("zzz-nothing"), [])
        self.assertEqual(len(cw.resolve_topics("all")), len(cw.TOPICS))

    def test_whole_word_matching(self):
        # "sec" must not grab "security"-style keywords by substring.
        self.assertNotIn("nvidia-filings", cw.resolve_topics("lab security"))


class EndToEnd(unittest.TestCase):
    """Run the real CLI entry point against fakes and a temp state file."""

    def setUp(self):
        cw.set_fetcher(fake_fetch)
        self.tmp = tempfile.TemporaryDirectory()
        self.orig = cw.STATE_PATH
        cw.STATE_PATH = Path(self.tmp.name) / "known_state.json"

    def tearDown(self):
        cw.STATE_PATH = self.orig
        self.tmp.cleanup()

    def test_save_then_rerun_shows_nothing_new(self):
        self.assertEqual(cw.main(["check", "export-rules", "--save"]), 0)
        saved = json.loads(cw.STATE_PATH.read_text())
        self.assertGreater(len(saved["known"]["export-rules"]), 0)
        raw = cw.run_jobs(cw.TOPICS["export-rules"]["jobs"])
        self.assertEqual(sum(len(r.items) for r in cw.compute_delta(raw, cw.load_state())), 0)

    def test_all_sources_failing_returns_exit_3(self):
        def offline(_url):
            raise cw.urllib.error.URLError("offline")
        cw.set_fetcher(offline)
        self.assertEqual(cw.main(["check", "megaspeed", "--json"]), 3)


if __name__ == "__main__":
    unittest.main()
