# RoamGate — 2-Minute Product Walkthrough Script

Recording guide for the submission pitch video. Target runtime: ~2:00. Film the live demo at <https://creova-gif.github.io/roamgate/demo/> (or self-hosted `python3 -m roamgate.server` for API-connected mode).

---

**[0:00–0:15] Hook — the problem**

> "Sixty thousand fans, four gates, and one cellular dead zone. Static gate assignments turn a surge into a 90-minute wait — while the gate next door sits empty. And when the network drops, ticket wallets and routing apps go dark at exactly the wrong moment."

Show: slide or the demo gate grid in baseline state.

**[0:15–0:40] Solution overview**

> "RoamGate is an offline-resilient venue operations engine. It predicts per-gate wait times with deterministic queue math, routes each fan to the lowest-total-time gate in their own language, and issues a verifiable offline QR token — so entry keeps working even with zero connectivity."

Show: site homepage `index.html` hero + "How RoamGate works" steps.

**[0:40–1:10] Live demo — congestion + outage**

> "Here's the ops console. Watch what happens when Gate A spikes and Gate B loses its network."

Actions on camera:
1. Click **Simulate Gate-A congestion spike** — point out wait estimates diverge across gates.
2. Click **Toggle Gate-B cellular outage** — Gate B flips to OFFLINE FALLBACK badge.
3. Change **Fan locale** to Español or 日本語.
4. Click **Route fan →** — show localized recommendation, time saved, and the `RG-…` offline token.
5. Click **Compute staff rebalance plan** — show the greedy lane-opening actions with before/after waits.

**[1:10–1:35] Verified benchmark**

> "And the numbers are reproducible, not claimed. Our 60,000-seat ingress replay — including a 30-minute cellular outage — shows average wait down 48.5 percent and peak wait down 77 percent, with over nine thousand offline tokens issued at the dark gate. Same inputs, same outputs, every run — zero models trained on organizer data."

Show: click **Run 60k-seat benchmark** in the demo, or the `/benchmark.html` page.

**[1:35–2:00] Compliance + ask**

> "RoamGate is architecturally compliant with the challenge rules: no league marks anywhere, and the core is deterministic math — it's structurally impossible to train on sponsor data. We're looking for venue and event-tech partners for a scoped pilot at a real gate. The demo is live, no login required."

Show: closing frame with URLs — demo, repo, benchmark page.

---

### Filming checklist

- [ ] 1080p screen recording, cursor highlights on clicks
- [ ] Mention rule compliance verbally (judges look for it)
- [ ] Keep runtime ≤ 2:15
- [ ] Export as MP4 ≤ 100 MB for Pitch platform upload
