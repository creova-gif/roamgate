# RoamGate — Evaluation Methodology

## Primary Benchmark (`benchmarks/ingress_60k.py`)
- **Venue:** 60,000-seat neutral bowl (`demo-bowl-60k`), 90-minute ingress wave.
- **Fault Injection:** Complete network drop on `Gate-B` from minute 35 to minute 65 (30 minutes).
- **Verified Run Results (`benchmarks/latest_60k_result.json`):**
  - Baseline avg wait: **12.55 min** → RoamGate avg wait: **6.46 min** (**-48.5%**)
  - Baseline peak wait: **89.97 min** → RoamGate peak wait: **20.66 min** (**-77.0%**)
  - Fans dynamically rerouted: **8,151**
  - Offline QR tokens issued during outage: **9,369**
  - Wait-gated contextual offers triggered: **0**
  - Remaining unserved queue at T+90 min: **11,776** (baseline) vs. **3,414** (RoamGate)
