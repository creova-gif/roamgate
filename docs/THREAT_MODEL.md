# RoamGate — Threat Model

1. **Offline Pass Replay / Forgery:** Current prototype uses deterministic SHA-256 checksum tokens for simulation only. Production `/ee` replaces this with rotating device-bound HMAC-TOTP offline tokens signed by venue keys.
2. **Denial-of-Service / Fake Queue Spikes:** Rate-limit and sign gate-sensor telemetry payloads before ingestion into `compute_rebalance_plan`.
3. **Stale State Oscillation:** Apply `walk_penalty_min` hysteresis (default `1.5 min`) to prevent ping-pong rerouting between similarly loaded gates.
4. **PII Exposure:** Core routing accepts opaque `fan_id` hashes only — zero names, emails, or payment cards stored.
