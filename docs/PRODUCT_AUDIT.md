# RoamGate — Product Audit

_Audit date: 2026-12-28 · Branch audited: `main` @ `31e1dea`_

## Product

Offline-resilient venue gate operations for the NFL Innovation Hub Challenge 2027:
deterministic queue estimation, staff rebalancing, accessibility-aware fan routing,
localized fan messaging (6 locales), and offline `RG-` passes. Primary track:
Intelligent Operations & Decisioning.

## Confirmed working (verified by execution)

| Area | Evidence |
|---|---|
| Core engine (`src/roamgate/core.py`) | 235 lines, zero deps; `recommend_gate`, `compute_rebalance_plan`, `simulate_scenario`, offline tokens, 6-locale packs. 8/8 unit tests pass. |
| 60k replay benchmark (`src/roamgate/replay.py`) | `benchmarks/latest_60k_result.json` verified snapshot: 12.55→6.46 avg wait min (−48.5%), 89.97→20.66 peak, 8,151 rerouted, 9,369 offline tokens. JS port reproduces identical numbers. |
| HTTP API (`src/roamgate/server.py`) | stdlib-only `http.server`: `GET /v1/health`, `GET /v1/openapi.json`, `GET /v1/replay-60k`, `POST /v1/route|rebalance|simulate`, plus static `site/` + `demo/` with path-traversal guard. CORS enabled for the demo. |
| Ops console (`demo/index.html` + `demo/engine.js`) | Live gate grid, congestion spike, cellular-outage toggle, locale switcher, accessibility routing, rebalance planner, benchmark runner. Auto-detects API, falls back to embedded engine. |
| Fan app (`demo/fan.html`) | Paper board 11 implementation: phone frame, wait card, faster-route card with offline token, wait-gated offers, gate list, localized chrome in 6 locales. |
| Live Ops (`demo/ops.html`) | Paper board 12 implementation: sidebar, KPI strip fed by `/v1/replay-60k`, gate grid with per-gate controls, rebalance table, decision log. |
| Marketing site (`site/`) | 7 pages: home, product, benchmark (live replay w/ snapshot fallback), about, contact, privacy, terms. All relative paths for Pages subpath hosting. |
| Deployment | GitHub Pages live at https://creova-gif.github.io/roamgate/ — all routes verified 200. Dockerfile builds and serves API+static in one container (verified locally). |
| CI | `.github/workflows/ci.yml` runs tests; `deploy-pages.yml` auto-deploys `site/`, `demo/` on push to main. |

## Incomplete / gaps

| Gap | Severity | Notes |
|---|---|---|
| Pitch video | High (submission) | `docs/submission/WALKTHROUGH_SCRIPT.md` is shot-ready; recording needs a human. |
| Real-world validation data | High (submission) | Hub requires "proof of validation (users, pilots, metrics)". Current metrics are simulation-verified only. |
| Hosted Python API | Medium | Vercel suspended, Netlify out of credits, Railway trial expired. Docker image + `python3 -m roamgate.server` work on any shell host. Static demo unaffected. |
| No auth/accounts | Low (by design) | Single-venue demo scope; multi-venue federation lives behind `ee/` license check, intentionally unimplemented. |
| No persistent state | Low (by design) | Stateless API is a feature for §15.2 compliance; venue config is request-scoped. |

## Broken / placeholder findings

- None found in production paths. `rg` sweep for TODO/FIXME/MOCK/PLACEHOLDER/HARDCODED across `*.{py,js,html,css}` returned only legitimate locale strings (`DEMO` banner copy in `demo/fan.html`).
- `demo/` pages are explicitly labeled demos — this is the product's demo surface, not fake functionality.

## Architectural weaknesses

- `server.py` is a single-file stdlib server — appropriate for scope; would need a real framework only if multi-tenant persistence is added.
- `engine.js` is a hand-ported mirror of `core.py`; parity is test-verified against the benchmark but there is no automated JS↔Python drift check beyond the benchmark numbers.
- Static Pages hosting means no server-side API in production; the demo's offline fallback is the designed answer, but evaluators hitting `/v1/*` on Pages get 404.

## Priorities

1. Human-blocked: record pitch video; run any real venue/campus walkthrough for validation evidence.
2. Optional: host `roamgate.server` (Docker) on any cheap Python host to make `/v1/*` live.
3. Done this cycle: governance docs, PR template, design-system audit, release-readiness matrix.
