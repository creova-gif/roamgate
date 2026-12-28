# ADR-001: Deterministic Offline-First Routing Core

- **Status:** Accepted
- **Context:** Stadium gates frequently experience cellular saturation right before kickoff. Moreover, NFL Innovation Hub Challenge 2027 Official Rules §15.2 prohibit training, testing, or tuning ML/LLM models on organizer or sponsor data.
- **Decision:** Implement the routing, accessibility filtering, staff-rebalance planner, and locale formatter deterministically with zero external ML dependencies and local fallback QR checksum tokens.
- **Consequences:** Guarantees sub-millisecond decisions, graceful offline degradation, full auditability, and strict compliance with §15.2.
