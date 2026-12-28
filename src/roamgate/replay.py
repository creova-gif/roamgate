"""60,000-seat stadium ingress wave & 30-minute cellular outage replay simulator.

Pure deterministic simulation (NFL 2027 Rule 15.2 compliant — zero ML training
on organizer or sponsor data). Uses neutral venue identifiers (Rule 14).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from roamgate.core import GateState, Offer, compute_rebalance_plan, recommend_gate


@dataclass
class ReplayConfig:
    venue_id: str = "demo-bowl-60k"
    total_seats: int = 60_000
    duration_min: int = 90
    outage_gate_id: str = "Gate-B"
    outage_start_min: int = 35
    outage_end_min: int = 65
    spare_staff: int = 4
    reroute_compliance: float = 0.60


def _arrival_wave(total_seats: int, duration_min: int) -> List[int]:
    """Deterministic bell-shaped arrival wave peaking ~30 min before kickoff."""
    import math

    weights = [math.exp(-0.5 * ((t - duration_min * 0.55) / (duration_min * 0.18)) ** 2) for t in range(duration_min)]
    w_sum = sum(weights)
    arrivals = [int(round(total_seats * w / w_sum)) for w in weights]
    diff = total_seats - sum(arrivals)
    arrivals[len(arrivals) // 2] += diff
    return arrivals


def run_60k_replay(cfg: ReplayConfig | None = None) -> Dict[str, object]:
    cfg = cfg or ReplayConfig()
    arrivals = _arrival_wave(cfg.total_seats, cfg.duration_min)
    gate_shares = {"Gate-A": 0.34, "Gate-B": 0.24, "Gate-C": 0.22, "Gate-D": 0.20}

    offers = [
        Offer(
            offer_id="fnb-fastlane",
            category="fnb",
            zone="South",
            min_wait_trigger_min=0.0,
            max_wait_trigger_min=6.0,
            title_by_locale={"en": "10% off cold drinks — South Concourse", "es": "10% desc. en bebidas — Zona Sur"},
            redemption_code="SOUTH10",
        ),
        Offer(
            offer_id="merch-express",
            category="merch",
            zone="West",
            min_wait_trigger_min=0.0,
            max_wait_trigger_min=6.0,
            title_by_locale={"en": "Express pickup at West Kiosk", "es": "Recogida exprés en Quiosco Oeste"},
            redemption_code="WESTFAST",
        ),
    ]

    def make_gates() -> List[GateState]:
        return [
            GateState("Gate-A", "North", open_lanes=10, queue_length=0, service_rate_per_lane_per_min=22.0),
            GateState("Gate-B", "East", open_lanes=8, queue_length=0, service_rate_per_lane_per_min=22.0),
            GateState("Gate-C", "South", open_lanes=9, queue_length=0, service_rate_per_lane_per_min=22.0, accessibility_lane=True),
            GateState("Gate-D", "West", open_lanes=9, queue_length=0, service_rate_per_lane_per_min=22.0, accessibility_lane=True),
        ]

    def step(gates: List[GateState], minute: int, optimized: bool) -> Dict[str, float]:
        incoming = arrivals[minute]
        outage = cfg.outage_start_min <= minute < cfg.outage_end_min
        offline_tokens = 0
        offers_shown = 0
        rerouted = 0

        for g in gates:
            g.online = not (outage and g.gate_id == cfg.outage_gate_id)

        # Distribute arrivals
        by_id = {g.gate_id: g for g in gates}
        for gid, share in gate_shares.items():
            count = int(round(incoming * share))
            if not optimized:
                by_id[gid].queue_length += count
                continue

            if by_id[gid].online:
                sample_rec = recommend_gate(
                    venue_id=cfg.venue_id,
                    fan_id=f"m{minute}-{gid}",
                    current_gate_id=gid,
                    gates=gates,
                    locale="es" if minute % 2 == 0 else "en",
                    offers=offers,
                )
                if sample_rec.recommended_gate_id != gid and by_id[sample_rec.recommended_gate_id].estimated_wait_min + 1.5 < by_id[gid].estimated_wait_min:
                    shift = int(round(count * cfg.reroute_compliance))
                    by_id[sample_rec.recommended_gate_id].queue_length += shift
                    by_id[gid].queue_length += count - shift
                    rerouted += shift
                    if sample_rec.contextual_offer:
                        offers_shown += shift
                else:
                    by_id[gid].queue_length += count
            else:
                # Outage fallback: issue offline QR tokens locally and shift compliant fans to best online gate
                offline_tokens += count
                sample_rec = recommend_gate(
                    venue_id=cfg.venue_id,
                    fan_id=f"offline-m{minute}-{gid}",
                    current_gate_id=gid,
                    gates=gates,
                    locale="en",
                    offers=offers,
                )
                shift = int(round(count * cfg.reroute_compliance))
                by_id[sample_rec.recommended_gate_id].queue_length += shift
                by_id[gid].queue_length += count - shift
                rerouted += shift

        # Apply spare staff dynamically in optimized mode
        if optimized:
            rebalance = compute_rebalance_plan(gates, spare_staff=cfg.spare_staff)
            boost_counts: Dict[str, int] = {}
            for act in rebalance:
                gid = str(act["gate_id"])
                boost_counts[gid] = boost_counts.get(gid, 0) + 1
        else:
            boost_counts = {}

        # Process queues
        waits = []
        for g in gates:
            effective_lanes = g.open_lanes + boost_counts.get(g.gate_id, 0)
            if g.online:
                processed = int(round(effective_lanes * g.service_rate_per_lane_per_min))
                g.queue_length = max(0, g.queue_length - processed)
                waits.append(g.queue_length / (effective_lanes * g.service_rate_per_lane_per_min))
            else:
                # Degraded manual/offline QR scan rate (55% of normal online speed)
                processed = int(round(g.open_lanes * g.service_rate_per_lane_per_min * (0.55 if optimized else 0.15)))
                g.queue_length = max(0, g.queue_length - processed)
                waits.append(g.queue_length / max(1.0, g.open_lanes * g.service_rate_per_lane_per_min * 0.55))

        return {
            "avg_wait_min": sum(waits) / len(waits),
            "peak_wait_min": max(waits),
            "rerouted": rerouted,
            "offline_tokens": offline_tokens,
            "offers_shown": offers_shown,
        }

    base_gates = make_gates()
    opt_gates = make_gates()
    base_avg_sum = 0.0
    opt_avg_sum = 0.0
    base_peak = 0.0
    opt_peak = 0.0
    total_rerouted = 0
    total_offline_tokens = 0
    total_offers_shown = 0

    for m in range(cfg.duration_min):
        b = step(base_gates, m, optimized=False)
        o = step(opt_gates, m, optimized=True)
        base_avg_sum += b["avg_wait_min"]
        opt_avg_sum += o["avg_wait_min"]
        base_peak = max(base_peak, b["peak_wait_min"])
        opt_peak = max(opt_peak, o["peak_wait_min"])
        total_rerouted += int(o["rerouted"])
        total_offline_tokens += int(o["offline_tokens"])
        total_offers_shown += int(o["offers_shown"])

    base_avg = round(base_avg_sum / cfg.duration_min, 2)
    opt_avg = round(opt_avg_sum / cfg.duration_min, 2)
    reduction_pct = round(((base_avg - opt_avg) / base_avg) * 100.0, 1) if base_avg > 0 else 0.0
    peak_reduction_pct = round(((base_peak - opt_peak) / base_peak) * 100.0, 1) if base_peak > 0 else 0.0

    return {
        "venue_id": cfg.venue_id,
        "total_seats": cfg.total_seats,
        "duration_min": cfg.duration_min,
        "outage_window_min": [cfg.outage_start_min, cfg.outage_end_min],
        "outage_gate_id": cfg.outage_gate_id,
        "baseline_avg_wait_min": base_avg,
        "roamgate_avg_wait_min": opt_avg,
        "avg_wait_reduction_pct": reduction_pct,
        "baseline_peak_wait_min": round(base_peak, 2),
        "roamgate_peak_wait_min": round(opt_peak, 2),
        "peak_wait_reduction_pct": peak_reduction_pct,
        "fans_rerouted": total_rerouted,
        "offline_qr_tokens_issued": total_offline_tokens,
        "contextual_offers_triggered": total_offers_shown,
        "baseline_remaining_queue": sum(g.queue_length for g in base_gates),
        "roamgate_remaining_queue": sum(g.queue_length for g in opt_gates),
    }
