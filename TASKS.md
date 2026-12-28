# RoamGate — Road to March 1, 2027 (NFL Innovation Hub Challenge)

- [x] Scaffold repo, deterministic core engine, unit tests, interactive HTML demo, and Word spec
- [x] Document NFL 2027 Official Rules §14 (Marks) & §15 (AI Disclosure / No-Training) guardrails
- [x] Add full house-standard docs (`moat_register.yaml`, `MOAT_ARCHITECTURE.md`, `UNIT_ECONOMICS.md`, `EVALUATION_METHODOLOGY.md`, `IP_AND_LICENSING.md`, `RESEARCH_AGENDA.md`, `DEFENSIBILITY_ROADMAP.md`, `THREAT_MODEL.md`, `CALL_FOR_STARTUPS_FIT.md`)
- [x] Add zero-dependency REST API (`src/roamgate/server.py`) exposing `/v1/health`, `/v1/route`, `/v1/rebalance`, `/v1/simulate`, `/v1/replay-60k`
- [x] Build 60k-seat ingress wave + 30-min cellular outage replay simulator (`benchmarks/ingress_60k.py`: avg wait **48.5%** lower, peak wait **77.0%** lower)
- [ ] Run real validation test (campus/community event or 20+ beta testers) & record metrics
- [ ] Deploy hosted live demo URL (no login wall required for judges)
- [ ] Record 2-minute product walkthrough & pitch video
- [ ] Export PDF pitch deck from `docs/submission/NFL_2027_APPLICATION_KIT.md`
- [ ] Submit before **March 1, 2027 at 11:59 PM PT** (include AI disclosure statement)
