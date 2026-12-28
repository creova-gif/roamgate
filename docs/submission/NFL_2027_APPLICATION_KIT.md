# NFL Innovation Hub Challenge 2027 — Submission Draft Kit

- **Live demo (judges, no login):** https://creova-gif.github.io/roamgate/demo/
- **Marketing site:** https://creova-gif.github.io/roamgate/
- **Repo:** https://github.com/creova-gif/roamgate · **API spec:** `/v1/openapi.json` on self-hosted (`python3 -m roamgate.server`)
- **Verified benchmark:** `GET /v1/replay-60k` — avg wait −48.5%, peak wait −77.0%, 8,151 fans rerouted, 9,369 offline tokens (60k seats, 30-min outage)
- **Note:** static demo runs an embedded deterministic JS engine identical to the Python core; API-connected mode activates automatically when self-hosted.

- **Program:** https://www.nfl.com/partners/innovation-hub/
- **Scouting Deadline:** March 1, 2027, 11:59 PM PT
- **Combine (Finalist Selection):** March 8–19, 2027
- **War Room (Virtual Qualifier):** March 22–26, 2027
- **Draft Day Recognition:** April 29–May 2, 2027 (Washington, DC)

## Draft 3-Sentence Solution Summary
RoamGate is an offline-resilient event operations and fan-flow routing engine that prevents stadium gate gridlock, keeps entry passes working during cellular dropouts, and routes fans in their native language to the fastest gate—while pairing wait-time capacity with contextual food, merch, and sponsor offers. Built to integrate alongside existing event-companion apps via lightweight webhooks, RoamGate turns disconnected venue, ticketing, and crowd data into real-time staffing and fan-journey decisions. It scales cleanly across domestic stadiums, international host cities, and global watch-party venues.

## Category Alignment
- **Primary:** Intelligent Operations & Decisioning (*real-time intelligence & response, predictive decision support, connected event operations*)
- **Secondary:** Personalized Fan Experience & Commerce (*contextual commerce & offers, frictionless experiences*) & Global Fan Growth & Local Relevance (*localized fan experiences across 6+ languages*)

## Compliance Checklist
- [ ] Zero NFL/club marks, logos, team names, or helmet designs in demo or deck (§14)
- [ ] Explicit AI Usage Disclosure submitted with application (§15.1)
- [ ] Confirmation that zero organizer/sponsor data is used for AI training/tuning (§15.2)
- [ ] Strict press embargo respected until official Organizer announcement (§13)
- [ ] Working live demo URL + validation metrics attached (no idea-only slideware) (§7)
