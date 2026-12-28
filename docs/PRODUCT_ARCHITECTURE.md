# RoamGate — Product Architecture

## System overview

```
                 ┌─────────────────────────────────────────────┐
                 │            Clients (browser)                 │
                 │  site/ marketing · demo/ ops · fan · live-ops│
                 └──────────────┬──────────────────────────────┘
                                │ static files (GitHub Pages)
                                │ or same-origin /v1/* (Docker)
                 ┌──────────────▼──────────────────────────────┐
                 │   roamgate.server  (stdlib http.server)      │
                 │   GET  /v1/health · /v1/openapi.json         │
                 │   GET  /v1/replay-60k                        │
                 │   POST /v1/route · /v1/rebalance · /v1/simulate│
                 └──────────────┬──────────────────────────────┘
                                │
              ┌─────────────────▼──────────────────┐
              │        roamgate.core (pure)         │
              │  GateState · recommend_gate()       │
              │  compute_rebalance_plan()           │
              │  simulate_scenario()                │
              │  _offline_token() (RG- passes)      │
              │  LOCALES (en es pt fr de ja)        │
              └─────────────────┬──────────────────┘
                                │
              ┌─────────────────▼──────────────────┐
              │      roamgate.replay                │
              │  run_60k_replay() — verified        │
              │  benchmark harness                  │
              └─────────────────────────────────────┘
```

`demo/engine.js` is a line-for-line JS port of `core.py` + `replay.py`, shared by all three demo pages. Parity is anchored by the 60k benchmark: both implementations produce identical metrics (48.5% avg / 77.0% peak wait reduction).

## Design decisions (see `docs/adr/`)

- **ADR-001 — deterministic offline core.** No ML, no external services in the routing path. Solves stadium cellular saturation and §15.2 (no training on organizer/sponsor data) simultaneously. See `docs/adr/001-deterministic-offline-core.md`.
- **Stateless API.** Venue/gate state is request-scoped; nothing persisted. Appropriate for a demo/decision-support product; multi-venue federation is the paid `ee/` tier boundary.
- **Dual-mode frontend.** Pages call `/v1/*` when served by `roamgate.server`; otherwise run `engine.js` locally. This is the product's own offline-resilience claim demonstrated in the demo itself.
- **Zero-dependency Python.** `http.server` + `json` only — deployable anywhere Python runs, including the verified Docker image.

## Data model

In-memory value objects only: `GateState` (id, capacity, queue, status, accessibility), `FanContext` (fan id, needs, locale, offers), `Offer`. No database — by design (§15.2, statelessness). Benchmark artifacts persist as JSON in `benchmarks/`.

## API contract

OpenAPI 3 document served at `GET /v1/openapi.json`. Endpoints are versioned under `/v1/`; breaking changes would ship as `/v2/` alongside.

## Non-functional

- **Latency:** all compute is O(gates) or O(gates × staff); 60k replay completes in seconds.
- **Availability:** static Pages site has no API dependency; demo degrades gracefully by design.
- **Security:** path-traversal guard on static resolution, POST body size limits, no secrets, no PII (fan ids are opaque strings).
- **Compliance:** §14 (no marks) and §15.2 (no training) are architectural properties, documented in `docs/submission/NFL_2027_APPLICATION_KIT.md`.

## Scaling path (documented, not built)

If pilot requirements demand it: venue-state ingestion via webhook → edge compute per concourse → fan clients via companion app/QR. The `ee/` directory holds the license boundary for federation/ticketing adapters.
