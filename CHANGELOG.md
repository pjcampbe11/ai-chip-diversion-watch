# Changelog

## 2026-12-17 - Hearing section checked against official video

- Lutnick hearing section rechecked against closed captions of the committee's archived video (3 h 33 m), with timestamps on every quote. Corrected: the Bessent "holdup" quote, the "implementer" quote, Britt's $2B figure (a Speed Matrix shipment in Nov 2025, per a trade-data firm), Kim's zero-additions claim, the Trump Nvidia stock answer, and the DOJ "I expect" exchange. Removed one claim the video does not support (that Lutnick doesn't believe Huang knew of the diversion). Added Scott's document demand, the Dec 24 / 45-day written-questions schedule, Warren's closing, and Kennedy's exchange with Lutnick's "technically true" reply
- Added Jensen Huang's Nov 11, 2026 resignation as Nvidia President, CEO and director (Nvidia 8-K) to the at-a-glance table, the timeline and the filings table
- Added Lutnick's written testimony (penalties $16M in 2024 vs $324M in 2025)
- Fixed the broken committee hearing link; re-seeded `data/known_state.json` (53 cited documents)

## 2026-12-17 - Initial release

- README: primary-source write-up (hearing section finalized from live coverage after the Dec 17 Lutnick hearing adjourned) on Nvidia AI chip diversion to China. Covers five federal cases (SDNY, CDCA, SDTX, MDFL, NDGA), Huang's sworn testimony, the Dec 17 Lutnick hearing, the BIS remote-access rule (91 FR 74970) and Entity List additions, Nvidia's SEC filings (including the Dec 9, 2026 10-Q on the H200 halt), PRC government statements, US-China compute balance, frontier-lab security, and an RSI-timeline assessment built on Anthropic's Dec 10, 2026 AI R&D Risk Update
- Five Mermaid diagrams: autonomy link, diversion kill chain, Huang testimony timeline, channels vs controls, China's path to an RSI-equivalent
- `chipwatch.py`: delta tracker across the Federal Register, SEC EDGAR (submissions and full-text search), DOJ press releases, arXiv, Anthropic and Epoch AI sitemaps, and official listing pages (Senate Banking, House Foreign Affairs, BIS, PRC MFA, MOFCOM)
- `data/known_state.json`: seeded with every document cited in the README
- `tests/test_chipwatch.py`: 17 offline tests
- Validation: tests 17/17 on Linux and Windows, all Mermaid diagrams render, all contents links resolve, live run reaches every source except MOFCOM's English site
