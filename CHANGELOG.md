# Changelog

## 2026-12-17 - Initial release

- README: primary-source write-up (hearing section finalized from live coverage after the Dec 17 Lutnick hearing adjourned) on Nvidia AI chip diversion to China. Covers five federal cases (SDNY, CDCA, SDTX, MDFL, NDGA), Huang's sworn testimony, the Dec 17 Lutnick hearing, the BIS remote-access rule (91 FR 74970) and Entity List additions, Nvidia's SEC filings (including the Dec 9, 2026 10-Q on the H200 halt), PRC government statements, US-China compute balance, frontier-lab security, and an RSI-timeline assessment built on Anthropic's Dec 10, 2026 AI R&D Risk Update
- Five Mermaid diagrams: autonomy link, diversion kill chain, Huang testimony timeline, channels vs controls, China's path to an RSI-equivalent
- `chipwatch.py`: delta tracker across the Federal Register, SEC EDGAR (submissions and full-text search), DOJ press releases, arXiv, Anthropic and Epoch AI sitemaps, and official listing pages (Senate Banking, House Foreign Affairs, BIS, PRC MFA, MOFCOM)
- `data/known_state.json`: seeded with every document cited in the README
- `tests/test_chipwatch.py`: 17 offline tests
- Validation: tests 17/17 on Linux and Windows, all Mermaid diagrams render, all contents links resolve, live run reaches every source except MOFCOM's English site
