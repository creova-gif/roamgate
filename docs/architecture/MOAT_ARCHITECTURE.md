# RoamGate — Moat Architecture

```
[Ticketing / Companion App Webhooks] -> [RoamGate Edge Core (Deterministic)]
                                            |-- Gate Queue Estimator (Little's Law)
                                            |-- Spare-Staff Rebalance Planner
                                            |-- Offline QR Fallback Token Signer
                                            |-- Accessibility Filter
                                            |-- 6-Locale Pack Renderer (EN/ES/PT/FR/DE/JA)
                                            +-- Wait-Gated Commerce Trigger -> [POS / Sponsor Offers]
```

- **Why not cloud-only LLM agents?** Stadium ingress experiences acute cellular saturation 30–45 min pre-kickoff, and Official Rules §15.2 forbid training/tuning ML on organizer data. Deterministic edge-cacheable math solves both constraints simultaneously.
