# RoamGate — Product Completion Tracker

_Updated 2026-12-28. Statuses: Not started → Investigating → In progress → Implemented → Testing → PR open → Approved → Merged → Deployed → Verified._

## Features

| Feature | State | Outcome | Tests | PR | Deploy |
|---|---|---|---|---|---|
| Deterministic core engine | Verified | recommend/rebalance/simulate/offline-token, 6 locales | 8/8 unit | — (pre-existing) | n/a (library) |
| 60k ingress benchmark | Verified | −48.5% avg / −77.0% peak wait; 8,151 rerouted; 9,369 tokens | replay tests + snapshot | — | JSON artifact |
| HTTP API `/v1/*` | Verified | health, openapi, replay-60k, route, rebalance, simulate | server tests | — | Docker verified |
| Ops console demo | Verified | live gates, spike, outage toggle, locale, a11y, rebalance, benchmark | manual + engine parity | `a216d3b`, `31e1dea` | Pages live |
| Fan mobile app demo | Verified | Paper 11: wait card, route card, offers, gate list, 6 locales | engine parity | `31e1dea` | Pages live |
| Live Ops command demo | Verified | Paper 12: KPIs, gate grid, rebalance table, decision log | engine parity | `31e1dea` | Pages live |
| Marketing site (7 pages) | Verified | home/product/benchmark/about/contact/privacy/terms | manual, all 200 | `a216d3b` | Pages live |
| Pitch deck PDF + script | Verified | 9-slide deck, shot-by-shot script | visual review | `a216d3b` | repo artifact |
| Brand kit (Paper) | Verified | 14 boards, ~48 tokens, 3 pages | structure verified | n/a (Paper) | app.paper.design |
| Brand reskin (site+demo+deck) | Verified | tokens mapped to CSS | visual | `b34c55f` | Pages live |
| Governance docs | Verified | audit, architecture, design audit, release readiness, tracker, PR template | docs only | PR #1 (merged `31520a8`) | n/a |
| Site SEO/OG + 404 | Verified | meta descriptions, OG/Twitter cards, og-image.png, favicon, JSON-LD, robots, sitemap, branded 404 | 8/8 tests | PR #2 (merged `532f552`), PR #3 (merged `855e4e7`) | Pages live, verified 200/404 |

## Blocked on humans / externals

| Item | Needed | Status |
|---|---|---|
| Pitch video | Screen recording per WALKTHROUGH_SCRIPT.md | Not started — human task |
| Real validation data | Venue walkthrough / beta users / partner LOI | Not started — human task |
| Hosted API | Any Python host for `roamgate.server` (Docker ready) | Blocked — no hosting account with capacity |
| OG image PNG | Export Paper board 17, add meta tag | Not started — optional |

## Release gates

See `docs/RELEASE_READINESS.md` — Gates 1–7 pass; Gate 8 partial pending the human-blocked items above.
