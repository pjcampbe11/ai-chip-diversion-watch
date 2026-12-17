# AI Chip Diversion Watch

Smuggled Nvidia AI chips, the primary-source paper trail behind them, and what they mean for the race toward self-accelerating AI.

Inside: the federal smuggling cases and how the diversion actually worked; what Jensen Huang said under oath; the Lutnick hearing; the export rules Washington wrote in response; Nvidia's own SEC filings; Beijing's official position; who is ahead on compute and models; what is on the record about frontier-lab security; an assessment of how long until a Chinese lab reaches the recursive self-improvement (RSI) threshold Anthropic says it has crossed, and what follows; and `chipwatch.py`, a standard-library Python tool that checks the same primary sources for anything new.

> Status as of 2026-12-17. Built only on primary records: court filings, sworn testimony, the Federal Register, SEC filings, lab disclosures, PRC government statements and published research. Indictments are allegations, and every defendant is presumed innocent. The RSI timeline is my own analysis, labeled as such, with the arithmetic shown. The Lutnick hearing section is checked against the committee's official video captions, with timestamps.

## Contents

- [About the diversion](#about-the-diversion)
  - [At a glance](#at-a-glance)
  - [Timeline](#timeline)
  - [The chips, in plain terms](#the-chips-in-plain-terms)
  - [How the chips got out: the court record](#how-the-chips-got-out-the-court-record)
- [The record](#the-record)
  - [What was said under oath](#what-was-said-under-oath)
  - [The Lutnick hearing (Dec 17, 2026)](#the-lutnick-hearing-dec-17-2026)
  - [How Washington is closing the doors](#how-washington-is-closing-the-doors)
  - [Nvidia's own filings](#nvidias-own-filings)
  - [Beijing's official position](#beijings-official-position)
- [Who is ahead](#who-is-ahead)
- [Frontier labs: what is on the record](#frontier-labs-what-is-on-the-record)
- [Assessment: how long until China hits the RSI threshold, and then what](#assessment-how-long-until-china-hits-the-rsi-threshold-and-then-what)
- [A security engineer's read](#a-security-engineers-read)
- [What to watch](#what-to-watch)
- [Repo layout](#repo-layout)
- [Using chipwatch.py](#using-chipwatchpy)
- [Testing and validation](#testing-and-validation)
- [Evidence gaps](#evidence-gaps)
- [Sources](#sources)
- [License](#license)

## About the diversion

Export controls are the main US lever on Chinese AI. They try to limit the compute that trains and runs frontier models. Every smuggled server, and every GPU hour rented abroad, goes around that lever. The stakes rose in 2026, when AI labs began reporting that their own models are speeding up AI research itself.

### At a glance

| Item | Detail |
| --- | --- |
| What | Nvidia H100, H200 and B200 data-center GPU servers diverted to China in violation of US export controls |
| Scale in court | About $2.5B alleged in the largest case (SDNY), $300M+ in a second (CDCA), at least $160M in a third (SDTX), plus two smaller cases |
| Main routes | Shell buyers, a bypassed compliance hold, Taiwan and Southeast Asia transshipment, fake labels, dummy servers staged for inspectors, and GPUs rented in Southeast Asian data centers |
| Central company | Megaspeed International (Singapore), on the Entity List since Nov 23, 2026. Not charged; denies wrongdoing |
| Nvidia's position | Jensen Huang resigned as CEO and from the board on Nov 11, 2026. Under oath on Dec 1 he acknowledged diversion, and he denies Nvidia knowingly sold to diverters. Nvidia is not charged |
| US response | Remote-access rule (91 FR 74970, effective Nov 19, 2026); Entity List; five prosecutions; Nvidia stopped shipping H200s to China in Nov 2026 |
| Balance | US holds about 11x China's installed AI compute; smuggled chips are about 38% of China's; Chinese models trail by about 7 months |
| RSI question | Anthropic says its internal Model 7 crossed its "Automated R&D in key domains" threshold (2.17x progress speed-up). My central estimate for a Chinese lab: late 2027 to mid 2028. Stolen weights would cut that to months |

### Timeline

| Date | Event |
| --- | --- |
| Jul 31, 2025 | China's Cyberspace Administration summons Nvidia over alleged "backdoor" risks in the H20 |
| Nov 13, 2025 | Anthropic reports a Chinese state-sponsored group (GTG-1002) used Claude Code for intrusions |
| Nov 20, 2025 | DOJ (M.D. Fla.) charges four people with exporting Nvidia GPUs to China via Malaysia and Thailand |
| Dec 8, 2025 | DOJ (S.D. Tex.) announces Operation Gatekeeper: $160M+ of H100/H200s, relabeled as "SANDKYAN" |
| Jan 2026 | BIS moves H200-class chips to case-by-case licensing for China |
| Jan 30, 2026 | Ex-Google engineer Linwei Ding convicted of economic espionage over AI supercomputer secrets |
| Feb 23, 2026 | Anthropic discloses industrial-scale distillation by DeepSeek, Moonshot and MiniMax |
| Mar 19, 2026 | DOJ (S.D.N.Y.) charges a US server maker's cofounder and two others over ~$2.5B of diverted servers |
| Mar 25, 2026 | DOJ (N.D. Ga.) charges three people over chips routed to China via Thailand |
| Apr 23, 2026 | White House OSTP issues NSTM-4 on "industrial-scale" adversarial distillation |
| Oct 1, 2026 | DOJ (C.D. Cal.) arrests Greg Lui over $300M+ of GPU servers smuggled to China |
| Nov 11-12, 2026 | Jensen Huang resigns as Nvidia's President, CEO and director; CFO Colette Kress named interim CEO ([8-K](https://www.sec.gov/Archives/edgar/data/0001045810/000104581026000082/nvda-20261111.htm)) |
| Nov 16-19, 2026 | BIS remote-access rule announced, then published and effective. MOFCOM and MFA promise countermeasures |
| Nov 2026 | Nvidia stops shipping H200 into China |
| Nov 23, 2026 | Megaspeed and six affiliates added to the Entity List |
| Nov 30, 2026 | Nvidia expands compliance program; Fleet Intelligence required for non-US neoclouds |
| Dec 1, 2026 | Huang, now former CEO, gives a sworn House transcribed interview; acknowledges diversion |
| Dec 3, 2026 | Huang testifies before Senate Banking |
| Dec 8, 2026 | Superseding SDNY indictment adds Shuwei "Sam" Shao and ties the scheme to Megaspeed |
| Dec 9, 2026 | Nvidia 10-Q discloses the H200 halt and Megaspeed shareholder suits |
| Dec 10, 2026 | Anthropic says internal Model 7 crossed its automated-R&D threshold; AI R&D risk now "uncertain" |
| Dec 15, 2026 | Shao resigns as chairman of Shanghai-listed Lettall Electronic |
| Dec 17, 2026 | Lutnick testifies before Senate Banking: says Bessent's trade team, not Commerce, sets China export policy, and that the first request to list Megaspeed came from State on Sept 9, 2026. Committee asks Nvidia's board, general counsel and BIS's under secretary to testify by Jan 29, 2027 |

### The chips, in plain terms

The servers in these cases carry Nvidia **Hopper** (H100, H200) and **Blackwell** (B200) data-center GPUs. They are the hardware that trains and serves frontier models.

| Chip | Generation | Memory | Memory bandwidth | Dense FP8 compute | Status for China (Dec 2026) |
| --- | --- | --- | --- | --- | --- |
| H100 | Hopper | 80 GB HBM3 | 3.35 TB/s | ~1,979 TFLOPS | Barred since 2022 |
| H200 | Hopper | 141 GB HBM3e | 4.8 TB/s | ~1,979 TFLOPS | Licensable case by case since Jan 2026, but Nvidia stopped shipping to China in Nov 2026 |
| B200 | Blackwell | 180–192 GB HBM3e | 8 TB/s | ~4,500 TFLOPS | Barred |

Sources: [Nvidia H200 datasheet](https://www.nvidia.com/en-eu/data-center/h200/) (it lists FP8 *with sparsity* as 3,958 TFLOPS; dense is half), [SemiAnalysis InferenceX B200](https://inferencex.semianalysis.com/chips/b200).

**The analogy.** Think of a GPU as a factory. Compute is the factory floor and memory bandwidth is the loading dock. Training is mostly a factory-floor problem. Serving a model to users is mostly a loading-dock problem, because every generated word means pulling the model's weights out of memory again. That is why the H200, which only added memory to the H100, is still a big deal for inference.

**Why one chip is not the unit that matters.** One smuggled server is an 8-GPU node. Thousands of nodes, plus high-speed networking and Nvidia's software stack, make a training cluster.

#### The autonomy link

```mermaid
flowchart LR
    DC["Data-center GPUs<br/>H100 / H200 / B200"] -->|train| M["Frontier models<br/>reasoning, coding, perception"]
    M -->|distill / deploy| E["Edge modules<br/>Jetson Thor (Blackwell)"]
    E --> R["Robots, vehicles,<br/>autonomous systems"]
    M -->|automate| RD["AI research itself<br/>(the RSI question)"]
    RD -->|better models| M
```

- BIS has said since 2022 that advanced chips help the PRC improve military decision-making, planning and logistics, and its autonomous military systems ([BIS, Oct 2022](https://www.bis.gov/node/20292)).
- Nvidia frames "physical AI" as models that understand the real world and plan actions, running on its Jetson Thor robotics processors ([Nvidia, CES 2026](https://nvidianews.nvidia.com/news/nvidia-releases-new-physical-ai-models-as-global-partners-unveil-next-generation-robots)).
- The same clusters that train chatbots also train perception and control models. Autonomy comes along with the compute.

### How the chips got out: the court record

At least five federal cases since late 2025 show, in prosecutors' own words, how controlled hardware moves. The three largest are below; the first two rows are the same New York case. Two of the three independently allege the same trick: dummy servers staged for inspectors. Note that DOJ releases from late 2026 use the government's new term "Super Intelligence (SI)" for what most people still call AI.

```mermaid
flowchart TD
    A["Front buyer with clean story<br/>SE Asian cloud firm / US reseller"] --> B["Insider at server integrator<br/>routes orders around compliance hold"]
    B --> C["Shell layering<br/>Japanese company, pass-through firms"]
    C --> D["Taiwan facility, then<br/>'Company-1' in Southeast Asia"]
    D --> E["Repacked in unmarked boxes<br/>or relabeled as fake brand"]
    E --> F["Mainland China end users<br/>incl. PLA-linked conglomerate (alleged)"]
    D -.->|"audit / Commerce inspection"| G["Dummy servers staged<br/>labels swapped with hair dryer"]
    H["No hardware moves at all"] --> I["Rent GPUs in Johor / Thailand<br/>over the network"]
    I --> F
```

| Case | Date | What the government alleges | Status |
| --- | --- | --- | --- |
| *United States v. Liaw, Chang and Shao*, S2 26 Cr. 100, SDNY (superseding) | Dec 8, 2026 | Shao financed Nvidia GPU server purchases for Singapore's Megaspeed and its customers and shipped them to China, using his companies as fronts. Customers allegedly include a Chinese conglomerate with PLA ties; one Shao company allegedly makes components for Chinese missile and radar systems. Liaw allegedly worked around the manufacturer's Feb 2025 compliance hold on Megaspeed by having a broker order through a Japanese company. Charges: conspiracy to violate ECRA (20-year max), smuggling (5), defrauding the US (5). | Liaw (US citizen) awaiting trial. Chang (Taiwan) and Shao (PRC) fugitives. [DOJ release 26-1450](https://justice.gov/opa/pr/three-defendants-charged-superseding-indictment-conspiring-divert-us-technology-china) |
| *United States v. Liaw, Chang and Sun*, SDNY (original) | Mar 19, 2026 | About $2.5B of servers bought by "Company-1" in 2024–2025, with at least $510M diverted between late April and mid-May 2025. Route: the manufacturer's Taiwan facility, then Company-1 in Southeast Asia, then repacked in unmarked boxes for China. Thousands of non-working dummy servers staged for an August 2025 internal audit and a Commerce inspection, with labels and serial stickers swapped using a hair dryer. | Sun was replaced by Shao in the superseding indictment. [SDNY release](https://www.justice.gov/usao-sdny/pr/three-charged-conspiring-unlawfully-divert-us-artificial-intelligence-technology-china) |
| *United States v. Lui*, CDCA | Oct 1, 2026 | Greg Lui (aka Yiu Kong Lui), owner of a San Gabriel Valley tech company, allegedly smuggled more than $300M of GPU servers to China using false paperwork, staged dummy servers and third-country transshipment. The FBI says he "sold the Chinese government hundreds of millions of dollars' worth" of the technology. Charges: ECRA conspiracy, outbound smuggling, money-laundering conspiracy. | Arrested Oct 1, 2026. [DOJ release](https://www.justice.gov/opa/pr/california-man-arrested-smuggling-more-300-million-export-controlled-computer-servers-china) |
| Operation Gatekeeper, SDTX | Dec 8, 2025 | At least $160M of H100/H200 GPUs exported or attempted, Oct 2024 to May 2025. Nvidia labels replaced with "SANDKYAN," a fake brand. Goods declared as generic computer parts; straw buyers; a Hong Kong logistics firm and a China-based AI company named as co-conspirators. Over $50M of hardware and cash seized. | Hao Global and its owner pleaded guilty Oct 10, 2025; two others charged. [DOJ release](https://www.justice.gov/opa/pr/us-authorities-shut-down-major-china-linked-ai-tech-smuggling-network) |

Two smaller cases follow the same pattern through Malaysia and Thailand:

- **MDFL, Nov 2025.** Two US citizens and two PRC nationals are charged with conspiring from Sept 2023 to Nov 2025 to export Nvidia GPUs to China through Malaysia and Thailand ([DOJ, M.D. Fla.](https://www.justice.gov/usao-mdfl/pr/us-citizens-and-chinese-nationals-arrested-exporting-artificial-intelligence)).
- **NDGA, Mar 25, 2026.** A Chinese national and two US citizens are charged with seeking millions of dollars of export-controlled chips from a California hardware company for shipment to China through Thailand ([DOJ, N.D. Ga.](https://www.justice.gov/usao-ndga/pr/chinese-national-and-two-us-citizens-charged-conspiring-smuggle-artificial)).

Notes on the record:

- The indictments never name the manufacturer. Super Micro has publicly identified itself as the company and says Megaspeed did not pass its compliance process.
- The chip models (B200, H200, and in the March case H100) come from published quotations of the indictment text, not from the DOJ press releases. The indictment PDFs are linked from those releases.
- Nvidia and Super Micro are not charged. Megaspeed is not charged and denies that Shao ever worked for it.

## The record

What the people and agencies involved have said and filed, in their own documents.

### What was said under oath

```mermaid
timeline
    title Huang on diversion
    2025 : Computex - denies evidence of diversion (as reported)
    Dec 1, 2026 : House transcribed interview - acknowledges evidence of diversion
    Dec 3, 2026 : Senate Banking - "no company alone can stop smuggling"
```

- **House Foreign Affairs and China Select Committees, transcribed interview, Dec 1, 2026.** The transcript is 253 pages and was released Dec 4. The committee's own page index points to the parts that matter: the diversion acknowledgment (p. 14 line 19 to p. 16 line 13), his knowledge of Megaspeed (pp. 16–19), whether he knew Chinese intelligence wanted Nvidia chips and information (pp. 20–21), whether Nvidia is helping China train on Blackwells (pp. 212–213), and selling Blackwell to China (p. 238). The committee counts 138 "I do not recall" answers. ([Committee release](https://foreignaffairs.house.gov/news/press-releases/chairmen-mast-and-moolenaar-release-complete-transcript-of-jensen-huang-transcribed-interview); the hosted transcript is titled "Redacted.")
- **Minority statement on the same interview.** Ranking Member Meeks says Huang now agrees some chips were diverted. He also says the White House gave guidance on the testimony, and that Nvidia donated to the White House ballroom shortly before H200 sales to China were allowed ([Meeks](https://democrats-foreignaffairs.house.gov/2026/12/meeks-issues-statement-on-transcribed-interview-with-nvidia-ceo-jensen-huang/)).
- **Senate Banking written statement, Dec 3, 2026.** Huang states that Nvidia "has not sold restricted chips to any customer it believed was diverting," that "no company alone can stop smuggling," and that he "did not believe Megaspeed was diverting chips to China." He denies giving Alice Huang sensitive information and says he never received a defensive briefing about her ([written statement, PDF](https://www.banking.senate.gov/imo/media/doc/huang_testimony_12-3-26.pdf)). The full hearing transcript is at [Tech Policy Press](https://www.techpolicy.press/transcript-of-nvidia-ceo-jensen-huangs-testimony-before-the-senate-banking-committee).

### The Lutnick hearing (Dec 17, 2026)

Commerce Secretary Howard Lutnick testified under oath before Senate Banking on Dec 17, 2026, at a hearing titled "Oversight of U.S. Export Controls" (Hart 216; gaveled in about 9:15 a.m. ET, adjourned about 12:33 p.m.). The [committee hearing page](https://www.banking.senate.gov/hearings/oversight-of-u-s-export-controls/) carries the archived video and his [written testimony (PDF)](https://www.banking.senate.gov/wp-content/uploads/meetings/637c9382-a7ce-4c99-91e9-bb59a37d4491/Lutnick-Testimony-12-17-26_673b2038-195c-48cc-b5cb-d68d830fa1f0.pdf).

What the primary record says going in:

- The committee voted Dec 3 to authorize a subpoena if he did not appear. Commerce then said he would testify voluntarily ([Commerce](https://www.commerce.gov/news/press-releases/2026/12/us-department-commerce-secretary-howard-lutnick-will-appear-senate)).
- On Dec 14, a bipartisan group led by Ranking Member Warren, including Senators Banks, Kennedy and Kim, wrote to Lutnick citing "Commerce's ongoing delays in addressing documented national security risks" and asked for answers before the hearing.
- The central question is why Megaspeed was not put on the Entity List until Nov 23, 2026, months after other agencies reportedly favored listing it.

Lutnick's own account before the hearing, from his social media posts as reported by [CBS News](https://www.cbsnews.com/live-updates/howard-lutnick-senate-hearing-nvidia-chips-jensen-huang/). These are his claims, not findings:

- BIS opened its Megaspeed investigation in late 2024, ran an on-site end-use check in 2025, and requested Nvidia financial information in May 2025.
- Nvidia put Megaspeed on its own no-sale list in June 2025.
- Enforcement is up: 162 indictments versus 112, 20 times more export-control penalties in 2025, and 50% more enforcement staff. His written testimony puts the penalties at $16M in 2024 versus $324M in 2025, and at the hearing he said enforcement staff grew 50% "to just under 300 people." The indictment counts appear in neither.

Also reported going in, not yet public as documents: a June 2026 State Department cable describing "systemic, industrial-scale diversion," with at least $1.2B of Nvidia chips reaching China through Taiwan-based networks over 18 months. Commerce disputes that characterization. Separately, the Senate Intelligence Committee is seeking nearly seven years of intelligence on tech diversion to China.

#### What Lutnick said (checked against the official video captions)

Every quote and claim below was checked against the closed captions of the committee's [archived video](https://www.banking.senate.gov/hearings/oversight-of-u-s-export-controls/) (3 h 33 m). Timestamps in brackets are from that video. Captions are a live record and can garble words, so a few quotes are trimmed to the parts the captions show clearly. The committee's printed transcript will take much longer: its newest posted transcript is from February 2025. Live coverage used for context: [CBS News](https://www.cbsnews.com/live-updates/howard-lutnick-senate-hearing-nvidia-chips-jensen-huang/), [PBS NewsHour / AP](https://www.pbs.org/newshour/politics/live-updates-commerce-secretary-lutnick-testifies-in-senate-hearing-on-ai-chips-and-china), [The Hill](https://thehill.com/homenews/administration/6287503-lutnick-hearing-bessent-commerce-bis-megaspeed-nvidia-huang/), [CNBC](https://www.cnbc.com/2026/12/17/howard-lutnick-testimony-live-updates.html).

**Timeline Lutnick gave under oath**

| Date | Event, per Lutnick |
| --- | --- |
| Jun 2025 | Nvidia puts Megaspeed on its private no-sale list |
| Oct 2025 | He says he learned of the Megaspeed problem from New York Times reporting, and that from then the whole End-User Review Committee knew Megaspeed was under investigation [01:00, 01:12] |
| Sep 9, 2026 | The State Department asks to add Megaspeed to the Entity List; he says this was the first such request [01:08] |
| Nov 2026 | Megaspeed added to the Entity List |

**The Megaspeed delay**

- **His defense.** Listing decisions belong to the interagency End-User Review Committee (Commerce, War/Defense, State, Energy). Recommending companies is "not the Secretary of Commerce's job, even in the slightest" [02:08]. He said Nvidia's no-sale list was "effectively the same" as the Entity List [00:54], and that listing Megaspeed earlier would have "had no effect" [01:12].
- **Bessent.** Treasury Secretary Bessent had said Treasury, State and USTR wanted Megaspeed listed for months but "Commerce has the pen." Asked by Sen. Warren, Lutnick said: "No, he was wrong when he said that on television" [00:50]. To Sen. Warnock: "That is completely wrong," and "We were not the holdup. You will see documents that prove we were not the holdup" [02:09–02:10]. Asked by Sen. Cortez Masto whether anyone asked him not to list Megaspeed: "Of course not" [01:44].
- **Holding off on China.** "The trade team runs the China relationship." He said "over 100 companies" were asked to be put on the list, and the trade team "thought it would be better to work it out with China and have strategic stability with China" [01:48]. Later: the trade team, "led by Secretary Bessent," decided not to list companies "because of their relationship with China" [02:52].
- **Senators' rebuttals.**
    - Sen. Britt got him to agree that a company's no-sell list is an internal, private document that neither Commerce nor DOJ is told about [02:16], while the Entity List binds every US supplier. Citing a trade-data firm, she said Megaspeed's Malaysian affiliate, Speed Matrix, kept receiving equipment from other suppliers during Commerce's 13-month wait, including a shipment worth over $2 billion in November 2025. Lutnick said he wasn't aware of it [02:19].
    - Sen. Kennedy said Lutnick's claim that the two lists are the same is not true, and that "anybody with a brain above a single cell organism" knows it. Lutnick replied that it is "technically true" [01:35–01:36].
    - Sen. Kim got him to agree that Commerce, as a committee member, could have triggered a review before Sept 9 [02:21]. Kim said Commerce had made "zero additions" to the Entity List worldwide before November 2026, and called on him to resign [02:22, 02:27].
    - Lutnick agreed that Nvidia kept doing business with Megaspeed's affiliates after putting Megaspeed on its no-sell list ("It did") [01:44], and said "some percentage" of what Megaspeed bought reached China [00:57].

- **Who sets China export policy.** In the closing round, Sen. Warren asked whether Commerce is the primary agency for export controls. Lutnick: "With respect to China, the trade team would be charged with China export control policy. I am an implementer" [03:23]. He named USTR Jamieson Greer as in charge, alongside Bessent [01:09, 01:25]. Asked if he was responsible for anything the team does, he called himself a "coordinator" and implementer, and said "the trade team makes decisions" [03:26].

**H200 licenses**

- He said about 127,000 chips were sold to China under the H200 license, which was "nonmilitary, only for social media and e-commerce," and that a "25% tariff" was charged on them, paid to the US Treasury [01:04, 01:54–01:56].
- Asked by Sen. Tillis whether a reviewing agency objected, he said yes: "State disagreed on the H200 license, which the President was positive for" [01:22]. Warren noted he had also said War (Defense) and Energy approved [03:25].
- Asked by Sen. Kennedy how China got so many Nvidia chips, he blamed the Biden administration's approval of the H800 and H20, which he said sold "a million and a half" without a license: "I don't know why they were so star-struck by Jensen Huang. This department was not" [01:37–01:38].

**Other testimony**

- **AI Diffusion Rule.** Defending its cancellation to Sen. Van Hollen: "It was not a serious rule" [01:34].
- **Draft license shown to China.** Asked by Chairman Scott, he agreed that Nvidia's general counsel, Tim Teter, "shared it with Chinese counterparties who commented on it because they would be accepting the license" [00:42].
- **Jensen Huang.**
    - Asked by Sen. Warnock whether Huang should be indicted: "I don't." Whether Huang put national security at risk: "Not that I know of" [02:07].
    - Asked by Sen. Banks whether Huang should be investigated: "Sure. If we have suspicion of anything, we should investigate, right? Trust but verify." Whether DOJ investigated him: "That I truly don't know" [02:43–02:44].
    - He described a text from Huang: "$40 billion of sales gone because of your licenses" [00:41]. Asked by Scott to give the committee all his communications with Nvidia and Huang, he said "Yes" [00:43].
- **Indictments.** In his opening: "Based on what I know I expect Alice Huang and her associate to be eventually and I think very soon indicted" [00:39]. Neither has been charged. Asked by Sen. Banks whether DOJ told him: "I said from what I know, I expect her to be indicted. I will leave it to the Department of Justice" [02:42]. Asked by Sen. Alsobrooks whether he cleared it with DOJ, he stressed that he said "I expect"; the captions of the rest of his answer are garbled [03:01]. Live coverage reported him saying he cleared that wording with DOJ. Asked afterward, Attorney General Todd Blanche said, "That's not knowledge I have," and that he does not "authorize or not authorize Cabinet members to say things" (as reported by CBS News).
- **Conflicts.** To Sen. Reed on Cantor Fitzgerald: "I divested when I came in here" [01:05]. Asked by Sen. Cortez Masto whether he knew President Trump was trading Nvidia stock: "No" [01:44]. He denied pulling BIS agents onto his security detail ("I did not… I was not involved. I didn't know"); Sen. Warner replied, "I do not believe you at all, sir" [01:14–01:15].

**Committee action**

- Chairman Scott announced that he and Ranking Member Warren are sending letters asking Nvidia's board, General Counsel Tim Teter and Commerce Under Secretary Jeff Kessler to appear, and "if they won't do it voluntarily we will compel them" [00:39]. The Jan 29, 2027 date comes from news reports of the letters, which were not yet posted.
- Closing the hearing, Scott said he will introduce legislation for two things [03:30]. First, to codify and enforce BIS's [affiliates rule](https://www.bis.gov/press-release/department-commerce-expands-entity-list-cover-affiliates-listed-entities), which extends licensing restrictions to companies at least 50% owned by a listed entity. Second, stronger know-your-customer requirements.
- Scott said the committee needs to hear from Bessent and Greer, and asked Lutnick for all relevant texts, emails and records on Nvidia and chip smuggling, including from his personal devices. Senators' written questions are due by noon Dec 24; Lutnick then has 45 days to answer [03:31–03:32].
- In her closing, Warren said Lutnick's testimony blamed the President, Bessent, Rubio, Hegseth and Greer, and said she does not understand why he is still Secretary of Commerce [03:27–03:28].

> **Status:** Checked against the official video captions on Dec 17, 2026. The printed committee transcript is not expected for many months; differences, if any, will be noted here. Run `python chipwatch.py check lutnick` to pull new primary records.

### How Washington is closing the doors

```mermaid
flowchart LR
    subgraph Channels
        S1["Physical smuggling"]
        S2["Front buyers in SE Asia"]
        S3["Remote rental abroad"]
        S4["Distillation via API"]
        S5["Weights / insider theft"]
    end
    subgraph Controls
        C1["ECRA prosecutions"]
        C2["Entity List: Megaspeed + 6"]
        C3["Remote-access IFR, 91 FR 74970"]
        C4["NSTM-4 + lab anti-distillation"]
        C5["Lab security, RAND SL levels"]
    end
    S1 --- C1
    S2 --- C2
    S3 --- C3
    S4 --- C4
    S5 --- C5
```

- **Remote-access rule.** *Addressing Remote Access to Advanced Semiconductors*, 91 FR 74970, FR Doc. 2026-23529. Effective Nov 19, 2026; comments due Jan 19, 2027 ([Federal Register text](https://thefederalregister.org/documents/2026-23529/addressing-remote-access-to-advanced-semiconductors)). What it does:
    - Bars knowingly exporting covered chips to any data center, anywhere, that gives more than **12,000,000 aggregate TPP** to companies headquartered in Macau or Country Group D:5, which includes China. That is about 760 H100 SXMs; an H100 is roughly 15,800 TPP.
    - Adds a license requirement for **Indonesia, Malaysia, Singapore, Thailand and Brazil**.
    - Gives data centers already serving those companies **90 days** to obtain a license.
    - Formally rescinds the AI Diffusion Rule, including the model-weights control ECCN 4E091, which the rule says was never enforced.
    - Its stated rationale: offshore compute could let entities of concern train models for WMD, cyberattacks, algorithmic theft or disinformation.
- **Entity List, Nov 23, 2026.** BIS added Megaspeed International Pte. Ltd. (alias 7Road International), Apex Enterprise Solutions and Swiftdata in Singapore; MSFusion, PT Megaspeed International and Speedmatrix in Malaysia; and Megaspeed (Thailand) ([BIS rule, public inspection](https://public-inspection.federalregister.gov/2026-23999.pdf)).
- **H200 licensing.** In January 2026, BIS moved chips up to H200 and MI325X performance to case-by-case review ([FR public inspection 2026-00789](https://public-inspection.federalregister.gov/2026-00789.pdf); [IFP analysis](https://ifp.org/ai-chip-supply-diversion/)). Blackwell and Rubin stay barred. In practice the opening has closed. Per Nvidia's Dec 9, 2026 10-Q, the PRC government restricted the licensed sales, Nvidia took a $0.4B H200 charge, and in November 2026 it stopped shipping H200 to China. It is not pursuing licenses for a successor. Licensed H200s also had to pass inspection in the US and paid a 25% tariff on import.

### Nvidia's own filings

Nvidia's SEC filings show tens of billions of dollars billed to Singapore while almost none of it physically ships there. That is not proof of diversion. It is the blind spot diverters exploit.

| Filing | What it says |
| --- | --- |
| [10-Q, quarter to Jul 2024](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000264/nvda-20240728.htm) | Revenue by geography is based on customer billing location; most Singapore-associated shipments went elsewhere. Singapore: $5.6B in the quarter. |
| [10-K, fiscal 2025](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000023/nvda-20250126.htm) | $23,684M billed to Singapore (18% of $130,497M). "Customers use Singapore to centralize invoicing while our products are almost always shipped elsewhere." "Shipments to Singapore were less than 2% of fiscal year 2025 total revenue." |
| [10-Q, quarter to Apr 2025](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000116/nvda-20250427.htm) | Singapore was 20% of revenue. "Over 99% of controlled Data Center compute revenue billed to Singapore was for orders from U.S.-based customers." |
| [10-Q, quarter to Jul 2025](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000209/nvda-20250727.htm) | Singapore $10.2B in the quarter. |
| [8-K, Nov 11, 2026](https://www.sec.gov/Archives/edgar/data/0001045810/000104581026000082/nvda-20261111.htm) | The board "accepted the resignation of Jen-Hsun Huang, as NVIDIA's President, Chief Executive Officer and member of the Board, effective immediately." CFO Colette Kress is interim CEO; Harvey C. Jones becomes the board's first chair. |
| [10-Q, quarter to Oct 25, 2026 (filed Dec 9, 2026)](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000101/nvda-20261025.htm) | "In November 2026, we announced that we are no longer shipping H200 into the China market." It also discloses that PRC restrictions limited licensed H200 sales, a $0.4B H200 charge, $2.4B of Data Center Hopper revenue to China in the quarter, and the Nov 19 remote-access rule. It also discloses shareholder litigation: a securities class action (amended complaint Nov 13, 2026) alleging misleading statements about Megaspeed and Huang's relationships for Dec 19, 2024 to Nov 12, 2026, and derivative suits including *Schnipper v. Huang* (No. 3:26-cv-14131). |
| [Compliance release, Nov 30, 2026](https://investor.nvidia.com/news/press-release-details/2026/NVIDIA-Announces-Expanded-National-Security-and-Export-Controls-Compliance-Programs/) | Fleet Intelligence, introduced 2025, covers over 100,000 data-center GPUs and becomes required for non-US neoclouds for BIS audits. Post-shipment site checks continue. The chief security officer will report to the CEO. |

By my arithmetic, the 10-K caps physical Singapore shipments at about $2.6B, so more than $21B billed to Singapore in fiscal 2025 shipped somewhere else. Nvidia later switched to reporting by customer headquarters, which removes the Singapore line.

### Beijing's official position

- **Commerce Ministry (MOFCOM), Nov 17, 2026, on the remote-access rule.** The spokesperson said the US "generalizes national security" and abuses export controls, departs from the consensus reached by the two heads of state, and threatens supply-chain stability. China "will take countermeasures" if the US persists ([MOFCOM statement as republished by Guangming Daily](https://m.gmw.cn/2026-11/17/content_1304587277.htm)).
- **Foreign Ministry, Nov 17, 2026.** Spokesperson Guo Jiakun called the rule "typical economic coercion and long-arm jurisdiction" ([Guangming Daily, compiling MFA and MOFCOM](https://m.gmw.cn/2026-11/18/content_1304587277.htm)).
- **Cyberspace Administration (CAC), Jul 31, 2025.** Citing China's Cybersecurity, Data Security and Personal Information Protection laws, the CAC summoned Nvidia over "vulnerability and backdoor" risks in the H20. It pointed to US proposals for chip tracking and to claims that remote shutdown was technically mature ([The Paper, quoting CAC's official account](https://www.thepaper.cn/newsDetail_forward_31271551)). Nvidia replied that its chips have no backdoors ([TMTPost](https://www.tmtpost.com/7644871.html)).
- **Shanghai Stock Exchange filing, Dec 15, 2026.** Jiangsu Lettall Electronic (603629.SS) disclosed that Shao resigned as chairman for "personal reasons." He remains an actual controller with a combined 37.45% stake ([HK01, quoting the filing](https://global.hk01.com/即时国际/60422283/遭美国起诉涉转运英伟达芯片-邵树伟辞利通电子董事长等职务)).
- **Megaspeed.** Director Tan Yong Pong says Shao was never an employee or authorized to act for the company, that Megaspeed may sue him, and that it is cooperating with US authorities (same HK01 report).

**The irony for security engineers.** Washington wants attestation and geolocation built into exported chips. Beijing's regulator calls that a backdoor. Any tracking mandate pushes Chinese buyers further toward Huawei, and toward smuggled chips with tracking blocked.

## Who is ahead

The most complete open estimate is Pilz and Khan, [*A US-China Net Assessment in AI Compute*](https://arxiv.org/pdf/2612.07852) (Center for Technology & Statecraft with IFP, Dec 3, 2026). Their unit is B300-equivalents (1 B300e ≈ 2.5 H100e).

| Measure (end-2026 estimates) | Value |
| --- | --- |
| US vs China installed AI compute | ~11x (range 7–17x); ~13x counting allies |
| China's installed compute | ~1.5M B300e, 6.9% of the world |
| Smuggled chips added to China | ~170K B300e in 2025; ~240K in 2026 (80% CI 110K–510K) |
| Smuggled share of China's compute | ~38% |
| Compute Chinese firms rent abroad | ~670K B300e, about a third of their total; ByteDance alone ~400K, mostly in Southeast Asia |
| Share of that rental put at risk by the Nov 2026 rule | About half |
| Chinese domestic AI-chip output, 2026 | ~310K B300e, about 2% of US company sales |
| HBM stacks made in 2026 | China ~1.7M vs 100M+ in the rest of the world |

Other primary research points the same way:

- [Epoch AI](https://epochai.substack.com/p/how-far-behind-nvidia-is-huawei) finds Huawei's 2026 flagship, the Ascend 950, delivers about 7x less compute than Nvidia's B300 and about half an H100. Epoch also projects the usable-HBM gap shrinking from 73x in 2026 to 11x by 2028 ([Epoch, Huawei roadmap](https://epoch.ai/publications/huaweis-roadmap-to-2031)).
- [Epoch AI's capabilities comparison](https://epoch.ai/data-insights/us-vs-china-eci) (data through Jan 2026) finds every frontier model since 2023 was American. Chinese models trail by **7 months on average (minimum 4, maximum 14)**. Xu and Huang ([arXiv 2612.11833](https://arxiv.org/pdf/2612.11833)), with data to Nov 1, 2026, cite an Institute for Progress estimate of a 6.5-month lag.

**The short version.** The US is far ahead on compute and only months ahead on models. The next section explains the gap between those two facts.

## Frontier labs: what is on the record

No primary source documents the theft of a US frontier model's weights. Primary sources do document three other kinds of leak.

| Date | Source | What it documents |
| --- | --- | --- |
| Nov 13, 2025 | [Anthropic threat report](https://assets.anthropic.com/m/ec212e6566a0d47/original/Disrupting-the-first-reported-AI-orchestrated-cyber-espionage-campaign.pdf) | A group Anthropic assesses "with high confidence" as Chinese state-sponsored (GTG-1002) used Claude Code to attempt intrusions into about 30 targets in tech, finance, chemicals and government. It succeeded in a small number. |
| Jan 30, 2026 (sentenced Sept 1, 2026) | [DOJ, N.D. Cal.](https://www.justice.gov/usao-ndca/pr/former-google-engineer-found-guilty-economic-espionage-and-theft-confidential-ai) | Ex-Google engineer Linwei Ding was convicted on 7 counts of economic espionage and 7 of trade-secret theft for taking secrets on Google's AI supercomputer hardware and software for PRC-aligned ventures. He was sentenced to 12 months minus one day. |
| Feb 23, 2026 | [Anthropic disclosure](https://anthropic.com/news/detecting-and-preventing-distillation-attacks) | DeepSeek, Moonshot and MiniMax ran "industrial-scale" distillation: about 24,000 fraudulent accounts and over 16 million exchanges, aimed at reasoning, agentic coding and tool use. One proxy network ran more than 20,000 accounts at once. |
| Apr 23, 2026 | NSTM-4, White House OSTP ([PDF](https://whitehouse.gov/wp-content/uploads/2026/04/NSTM-4.pdf)) | The White House finds "deliberate, industrial-scale campaigns," principally China-based, to distill US models. It commits to intelligence sharing and accountability measures. |
| Dec 10, 2026 | [Anthropic risk report update](https://www.anthropic.com/news/risk-report-updates) | Stopping the most capable threat actors from stealing weights is "unlikely to be feasible for any frontier AI developer as of today." Anthropic now requires highly restricted compute clusters for its most capable models. |

**The reference framework.** RAND's [*Securing AI Model Weights*](https://www.rand.org/pubs/research_reports/RRA2849-1.html) (Nevo et al., 2024) maps 38 attack vectors and defines five security levels. It concludes that defending against top cyber-capable nation-states cannot rest on a few "silver bullet" measures. RAND's Aug 2026 follow-on specifies SL3 as 262 controls adapted from NIST SP 800-53 ([RAND RRA4704-1](https://www.rand.org/pubs/research_reports/RRA4704-1.html)).

## Assessment: how long until China hits the RSI threshold, and then what

*This section is analysis. Inputs are cited; the combining is mine.*

### What the threshold actually is

People often call it SRI; the field term is **RSI**, recursive self-improvement. Anthropic's version is a threshold in its Responsible Scaling Policy called **"Automated R&D in key domains."** Per its [Dec 10, 2026 AI R&D Risk Update](https://www.anthropic.com/dec-2026-aird-risk-update) (49 pages), the threshold is met in either of two ways:

1. Models can fully replace Anthropic's research scientists and engineers at competitive cost (within 5x).
2. AI progress has dramatically accelerated, meaning roughly **double the rate of progress** in aggregate capabilities, plausibly attributable to automating AI R&D.

What Anthropic found:

- **Model 7**, an unreleased internal model, is the first model it has judged to cross the threshold, under the second test (p. 33).
- Its capability index (AECI, the Anthropic Epoch Capabilities Index) shows a slope increase of **2.17x (95% CI 1.74x–2.67x)**. The trend break is around October 2025, moving from about 15 to about 33 index points per year (pp. 8, 14). The estimate is sensitive to method; one variant gives 1.78x (p. 40).
- **Not crossed:** full substitution for staff. The company says "we don't think our models can fully substitute for our research staff" (p. 5). It says full recursive self-improvement is not something its models can do today (p. 13).
- **Outlook:** "substantial further acceleration might become technically feasible in the next 3–12 months" (p. 19). Its best guess is that at least one competitor will soon have models comparable to Model 7, if one does not already (p. 34).
- **Response:** AI R&D risk rating moved from "low" to "uncertain." The next frontier pretraining run was pushed from November 2026 to at least January 2027.

### What "China reaching it" would mean

A Chinese lab would need two things:

- **(a) A Model-7-class model.** That is a capability question, measured in months of lag.
- **(b) Enough compute to run that model as an army of automated researchers and experiments.** That is a compute question. Here China's roughly 11x deficit bites much harder than it does for training a single model.

```mermaid
flowchart LR
    subgraph Inputs
        A["Domestic chips<br/>~2% of US output"]
        B["Smuggled chips<br/>~38% of China's compute"]
        C["Rented compute abroad<br/>~1/3 of total, half now at risk"]
        D["Licensed H200s<br/>Nvidia halted shipments Nov 2026"]
        E["Distillation of US models"]
        F["Stolen weights"]
    end
    A --> T["Training runs"]
    B --> T
    C --> T
    T --> G["(a) Model-7-class capability"]
    E -->|"shortcut, several months"| G
    F -->|"shortcut, near-zero lag"| G
    G --> H{"(b) Enough inference compute<br/>to run automated research?"}
    B --> H
    C --> H
    D --> H
    H -->|yes| I["~2x faster progress<br/>RSI-threshold equivalent"]
    H -->|no| J["Capable model,<br/>limited acceleration"]
```

### How much each channel buys China

Xu and Huang ([arXiv 2612.11833](https://arxiv.org/pdf/2612.11833)) estimate that a **10x** change in training compute is worth about **5.5 months** of US-equivalent progress. Using that rule of thumb (my arithmetic):

| Channel | Size | Effect on China's model lag |
| --- | --- | --- |
| Smuggled chips | ~38% of China's compute (Pilz & Khan) | Removing them: 5.5 × log10(1/0.62) ≈ **1.1 months** |
| Remote rental the new rule can cut | About half of a third, so roughly 1/6 of total | 5.5 × log10(6/5) ≈ **0.4 months** |
| Distillation | IFP estimates lag would be about 13 months without it vs 6.5 with it (as cited by Xu & Huang, who call it not robust) | **Up to ~6 months** |
| Stolen frontier weights | n/a | Lag drops to **near zero** for that model |

**The surprising result.** For *training* a single model, smuggling buys China only about a month. Distillation and theft are much bigger levers.

But smuggling matters far more for **(b)**. Automated R&D means running many copies of a model as researchers, plus their experiments, around the clock. That is inference-heavy and scales with the number of GPUs you hold. A 38% cut in compute is a 38% cut in automated research capacity. That is a direct reduction in how much acceleration China can buy, not a one-month delay.

### Timeline estimate

| Step | Assumption | Low | Central | High |
| --- | --- | --- | --- | --- |
| US internal frontier crosses threshold | Model 7, Dec 2026 | Dec 2026 | Dec 2026 | Dec 2026 |
| Chinese lag behind *released* US frontier | Epoch: avg 7 mo, range 4–14 | +4 mo | +7 mo | +14 mo |
| Extra lead of US *internal* models over released ones | **Unknown; my assumption** | +0 mo | +3 mo | +6 mo |
| Extra delay because China has ~1/11 the compute for automated research | **My assumption** | +0 mo | +4 mo | +8 mo |
| **Chinese lab reaches an equivalent ~2x acceleration** | | **~Apr 2027** | **~Feb 2028** (window late 2027 to mid 2028) | **~Apr 2029** |

**Confidence: low.** The two rows marked as my assumptions are not measurements. The low case needs everything to break China's way, including continued distillation and more rented or smuggled compute.

What shifts the estimate:

- **Faster:** a stolen Model-7-class weight file (months, gated only by inference hardware); a resumption of H200 or successor sales, which Nvidia has halted for now; distillation that keeps working; the remote-access rule leaking.
- **Slower:** anti-distillation measures working (Xu & Huang find the estimated distillation benefit fell from about 4.6 to about 1.4 capability points between 2025 and 2026); remote-access enforcement; location verification; the proposed SAFE Chips Act's 30-month license ban.

### And then what

1. **Compute becomes the whole game.** Once a lab can turn GPUs into automated researchers, every GPU is worth more. Expect smuggling and rental incentives to rise sharply, and pressure to reopen H200-class sales, which Nvidia halted in November 2026.
2. **Proliferation risk.** Many leading Chinese models are released as open weights. An open model that can meaningfully automate AI research would be impossible to recall. Anthropic warns that distilled models are unlikely to keep safeguards, and that open-sourcing them multiplies the risk ([Anthropic](https://anthropic.com/news/detecting-and-preventing-distillation-attacks)).
3. **Theft becomes the shortest path.** Anthropic's own update says threat actors could use stolen weights or leaked IP to speed up their own AI progress (p. 18), and that no frontier developer can currently stop the most capable state actors (p. 3). In my judgment, one successful theft would be worth more to China than years of chip smuggling.
4. **Visibility drops.** About 38% of China's compute already sits outside any vendor telemetry. Self-accelerating research on unmonitored clusters is the scenario export controls were never designed to see.
5. **Racing pressure.** If US labs believe a Chinese lab is close behind on automated R&D, pauses like Anthropic's pretraining delay get harder to sustain.

## A security engineer's read

The indictments read like an incident report for a perimeter built on trusting declared identity.

| Technique in the record | Security analogue | Control that would have caught it |
| --- | --- | --- |
| Orders routed through a Japanese company to dodge a compliance hold (SDNY) | Identity spoofing, proxy chaining | Beneficial-ownership KYC across the reseller chain |
| Co-founder at the integrator allegedly coordinates diversion | Insider threat with privileged access | Separation of duties; compliance independent of sales |
| Dummy servers and hair-dryer label swaps to pass audits (SDNY) | Spoofed attestation, tampered evidence | Hardware-rooted attestation, not visual inspection |
| "SANDKYAN" relabeling; goods declared as generic parts (SDTX) | Masquerading | Customs data matching on weight and declared value |
| Renting GPUs in Southeast Asia | Remote access through a pivot host | Remote-access rule plus data-center KYC |

**Judging the fixes:**

- **Fleet Intelligence** is software telemetry running on hosts the adversary may control. It catches careless diverters, not determined ones.
- **CSET** finds ping-based location verification plus physical inspections the most robust option. It also warns that adversaries can spoof location, and that the method cannot detect diversion to an unauthorized user at a permitted site ([CSET, Sept 2026](https://cset.georgetown.edu/publication/tracking-ai-chips/)).
- **The underlying method** comes from [Brass and Aarne (IAPS)](https://www.iaps.ai/s/Location-Verification-for-AI-Chips.pdf): measure round-trip time to trusted servers, signed with a key built into the chip. The speed of light sets a hard limit on how far away the chip can be.

## What to watch

- Follow-ups to the Lutnick hearing: the printed transcript; his answers to written questions (due 45 days after the Dec 24 deadline for senators' questions); his Nvidia and Huang communications; testimony requested from Nvidia's board, Tim Teter and Under Secretary Kessler (reported deadline Jan 29, 2027); whether Bessent and Greer testify; Scott's affiliates-rule and know-your-customer bill.
- *United States v. Liaw et al.* and *United States v. Lui*: discovery and trial, plus extradition attempts for the two fugitives in the SDNY case.
- Megaspeed-related securities and derivative suits against Nvidia and Huang.
- The remote-access rule's 90-day licensing window (about mid-February 2027) and the comment period closing Jan 19, 2027.
- The proposed SAFE Chips Act (30-month license denial) and the Chip Security Act (location verification).
- Anthropic's next risk report, and any competitor disclosing an automated-R&D threshold crossing.
- Huawei's next-generation Ascend and whether a major Chinese model trains on it.

## Repo layout

```
ai-chip-diversion-watch/
├── README.md                 this write-up
├── chipwatch.py              delta tracker (standard library only, Python 3.9+)
├── data/
│   └── known_state.json      documents the repo already knows (seeded from this README)
├── tests/
│   └── test_chipwatch.py     17 offline tests with canned API responses
├── CHANGELOG.md
└── LICENSE
```

## Using chipwatch.py

`chipwatch.py` is a single Python script that uses only the standard library. It checks the same primary sources this README uses and tells you what is **new since the repo last saw it**.

```bash
python chipwatch.py topics                  # list tracked topics and their sources
python chipwatch.py check megaspeed         # keyword -> topic -> primary sources -> delta
python chipwatch.py check "remote access" --since 2026-11-01
python chipwatch.py check all --save        # record new items as known
python chipwatch.py check lutnick --json    # machine-readable output
```

How it works:

1. Your keyword is matched to a topic, such as `diversion-cases`, `export-rules`, `nvidia-filings`, `lab-security` or `rsi-capabilities`. A keyword that matches no topic runs as a free-text search across all sources.
2. Each topic queries fixed primary sources:
    - Federal Register API
    - SEC EDGAR (Nvidia filings plus full-text search)
    - DOJ press-release API
    - arXiv API
    - Anthropic and Epoch AI sitemaps
3. Results are compared against `data/known_state.json`. Its seed list is the documents cited in this README.
4. You get a delta: items the repo does not know yet. `--save` adds them so the next run only shows newer items.

SEC requires a contact in the User-Agent header. Set `CHIPWATCH_CONTACT="you@example.com"` before running.

## Testing and validation

| Check | Result |
| --- | --- |
| Unit tests (`python -m unittest discover -s tests`) | 17/17 pass on Linux (Python 3.12) and Windows (Python 3.12.10) |
| Live run, all topics | Every source answered except MOFCOM's English site, which failed a TLS handshake from the test network |
| Delta logic | Same document via a mirror, an arXiv `/pdf` vs `/abs` link, or a versioned id is recognized as already known |
| Mermaid diagrams | All 5 render with `@mermaid-js/mermaid-cli` |
| Contents links | Every in-page link resolves to a heading |
| Source check | Key figures re-read from the primary document (SEC 10-K and 10-Q text, DOJ releases, Federal Register, Anthropic's AI R&D Risk Update) |

Notes on the sources the tool uses:

- **DOJ:** the press-release API's keyword filter is ignored, but its title filter works. The tool queries by title word ("Export", "Divert", "Smuggl", "China"), then filters by topic terms. Late-2026 releases say "Super Intelligence (SI)" instead of "AI", so that phrase is a search term.
- **SEC full-text search:** returns HTTP 500 when spaces are encoded as `+`. The tool encodes them as `%20`.
- **SEC:** fair-access rules ask for contact details in the User-Agent. Set `CHIPWATCH_CONTACT` before running.

## Evidence gaps

These claims circulate widely, but I could not tie them to a primary document I read, so this README does not rely on them:

- **SemiAnalysis's "1.5 GW of restricted Nvidia chips in China."** It is behind a paywall. Pilz and Khan's open estimate is used instead.
- **The New York Times report that Megaspeed executives had contact with Chinese intelligence, and claims that Alice Huang is a spy.** Neither appears in the DOJ releases. China denies it; Huang denies it under oath.
- **The Financial Times-reported security assessment of OpenAI and Anthropic (Dec 2026).** The underlying assessment is not public.
- **The NSTM-4 PDF.** It is an image-only scan that I could not machine-read. Its contents here come from multiple independent summaries.
- **The full 253-page House transcript.** Cited through the committee's page index, not read end to end.
- **The June 2026 State Department cable** on "industrial-scale diversion." Reported by CBS News; not public.
- **The full superseding indictment.** Chip models come from published quotations of it.

## Sources

All accessed Dec 17, 2026. Primary records unless marked otherwise.

**Courts and DOJ**
- [Superseding indictment release, 26-1450](https://justice.gov/opa/pr/three-defendants-charged-superseding-indictment-conspiring-divert-us-technology-china)
- [SDNY original indictment release](https://www.justice.gov/usao-sdny/pr/three-charged-conspiring-unlawfully-divert-us-artificial-intelligence-technology-china)
- [United States v. Lui, CDCA](https://www.justice.gov/opa/pr/california-man-arrested-smuggling-more-300-million-export-controlled-computer-servers-china)
- [MDFL GPU case](https://www.justice.gov/usao-mdfl/pr/us-citizens-and-chinese-nationals-arrested-exporting-artificial-intelligence)
- [NDGA chip case](https://www.justice.gov/usao-ndga/pr/chinese-national-and-two-us-citizens-charged-conspiring-smuggle-artificial)
- [Operation Gatekeeper, SDTX](https://www.justice.gov/opa/pr/us-authorities-shut-down-major-china-linked-ai-tech-smuggling-network)
- [Ding verdict, N.D. Cal.](https://www.justice.gov/usao-ndca/pr/former-google-engineer-found-guilty-economic-espionage-and-theft-confidential-ai)

**Congress**
- [House transcript release and page index](https://foreignaffairs.house.gov/news/press-releases/chairmen-mast-and-moolenaar-release-complete-transcript-of-jensen-huang-transcribed-interview)
- [Meeks statement](https://democrats-foreignaffairs.house.gov/2026/12/meeks-issues-statement-on-transcribed-interview-with-nvidia-ceo-jensen-huang/)
- [Huang Senate written statement](https://www.banking.senate.gov/imo/media/doc/huang_testimony_12-3-26.pdf)
- [Lutnick hearing page and archived video](https://www.banking.senate.gov/hearings/oversight-of-u-s-export-controls/)
- [Lutnick written testimony, Dec 17, 2026 (PDF)](https://www.banking.senate.gov/wp-content/uploads/meetings/637c9382-a7ce-4c99-91e9-bb59a37d4491/Lutnick-Testimony-12-17-26_673b2038-195c-48cc-b5cb-d68d830fa1f0.pdf)
- [Nvidia 8-K on Huang's resignation, Nov 11, 2026](https://www.sec.gov/Archives/edgar/data/0001045810/000104581026000082/nvda-20261111.htm)

**Regulation and the executive branch**
- [91 FR 74970, remote-access rule](https://thefederalregister.org/documents/2026-23529/addressing-remote-access-to-advanced-semiconductors)
- [Entity List additions](https://public-inspection.federalregister.gov/2026-23999.pdf)
- [BIS 2022 rationale](https://www.bis.gov/node/20292)
- [NSTM-4](https://whitehouse.gov/wp-content/uploads/2026/04/NSTM-4.pdf)
- [Commerce on Lutnick testimony](https://www.commerce.gov/news/press-releases/2026/12/us-department-commerce-secretary-howard-lutnick-will-appear-senate)

**Nvidia**
- [10-Q Jul 2024](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000264/nvda-20240728.htm)
- [10-K fiscal 2025](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000023/nvda-20250126.htm)
- [10-Q Apr 2025](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000116/nvda-20250427.htm)
- [10-Q Jul 2025](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000209/nvda-20250727.htm)
- [10-Q Oct 2026 (filed Dec 9, 2026)](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000101/nvda-20261025.htm)
- [Compliance release](https://investor.nvidia.com/news/press-release-details/2026/NVIDIA-Announces-Expanded-National-Security-and-Export-Controls-Compliance-Programs/)
- [H200 datasheet](https://www.nvidia.com/en-eu/data-center/h200/)
- [Physical AI release](https://nvidianews.nvidia.com/news/nvidia-releases-new-physical-ai-models-as-global-partners-unveil-next-generation-robots)

**PRC**
- [MOFCOM statement (Guangming Daily)](https://m.gmw.cn/2026-11/17/content_1304587277.htm)
- [MFA and MOFCOM (Guangming Daily)](https://m.gmw.cn/2026-11/18/content_1304587277.htm)
- [CAC summons (The Paper)](https://www.thepaper.cn/newsDetail_forward_31271551)
- [Lettall exchange filing (HK01)](https://global.hk01.com/即时国际/60422283/遭美国起诉涉转运英伟达芯片-邵树伟辞利通电子董事长等职务)

**AI labs**
- [Anthropic distillation disclosure](https://anthropic.com/news/detecting-and-preventing-distillation-attacks)
- [Anthropic GTG-1002 report](https://assets.anthropic.com/m/ec212e6566a0d47/original/Disrupting-the-first-reported-AI-orchestrated-cyber-espionage-campaign.pdf)
- [Anthropic risk report updates, Dec 10, 2026](https://www.anthropic.com/news/risk-report-updates)
- [AI R&D Risk Update](https://www.anthropic.com/dec-2026-aird-risk-update)

**Research**
- [Pilz and Khan, arXiv 2612.07852](https://arxiv.org/pdf/2612.07852)
- [Xu and Huang, arXiv 2612.11833](https://arxiv.org/pdf/2612.11833)
- [Epoch, US vs China ECI](https://epoch.ai/data-insights/us-vs-china-eci)
- [Epoch on Huawei](https://epochai.substack.com/p/how-far-behind-nvidia-is-huawei)
- [Epoch Huawei roadmap](https://epoch.ai/publications/huaweis-roadmap-to-2031)
- [RAND weights security](https://www.rand.org/pubs/research_reports/RRA2849-1.html)
- [RAND SL3](https://www.rand.org/pubs/research_reports/RRA4704-1.html)
- [CSET location verification](https://cset.georgetown.edu/publication/tracking-ai-chips/)
- [Brass and Aarne, IAPS](https://www.iaps.ai/s/Location-Verification-for-AI-Chips.pdf)


## License

MIT for the code (`chipwatch.py`, tests). See [LICENSE](LICENSE). The write-up quotes public government and company records; corrections are welcome as issues with a link to the primary document.

Not legal or investment advice.
