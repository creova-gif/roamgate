# RoamGate

Offline-resilient venue operations, real-time gate rebalancing, and localized fan-flow routing built specifically for the **NFL Innovation Hub Challenge 2027** (powered by Accenture).

- **Primary Track:** Intelligent Operations & Decisioning (*A Smarter Game*)
- **Secondary Tracks:** Personalized Fan Experience & Commerce (*A Closer Game*), Global Fan Growth & Local Relevance (*A Bigger Game*)
- **License Model:** Open-Core (MIT core routing engine + `/ee` multi-venue federation & ticketing/POS adapters)
- **Submission Deadline:** March 1, 2027 (11:59 PM PT)

## Quick Start

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
open demo/index.html
```

## Rule Compliance

- **No NFL Marks (Official Rules §14):** Uses neutral venue/zone identifiers (`Demo Bowl`, `Gate-A/B/C`) with zero league or club logos, names, or assets.
- **No Training on Organizer Data (Official Rules §15.2):** Deterministic queue/rebalance math + static locale packs. Zero model training/tuning on organizer or sponsor data.
- **AI Disclosure (Official Rules §15.1):** Documented transparently in `docs/submission/NFL_2027_APPLICATION_KIT.md`.
