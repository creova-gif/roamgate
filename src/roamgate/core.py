"""Core deterministic queueing, dynamic fan routing, and localization engine.

Compliance note (NFL Innovation Hub Challenge 2027 Rule 15.2):
This engine uses deterministic Little's Law / M/M/c-inspired queue math and
static locale dictionaries. It never trains, tests, tunes, or refines any
ML/LLM model on organizer, venue, or sponsor data.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass
class GateState:
    gate_id: str
    zone: str
    open_lanes: int
    queue_length: int
    service_rate_per_lane_per_min: float = 18.0
    accessibility_lane: bool = False
    online: bool = True

    @property
    def capacity_per_min(self) -> float:
        if not self.online or self.open_lanes <= 0:
            return 0.0
        return self.open_lanes * self.service_rate_per_lane_per_min

    @property
    def estimated_wait_min(self) -> float:
        cap = self.capacity_per_min
        if cap <= 0:
            return float("inf")
        return round(self.queue_length / cap, 2)


@dataclass
class Offer:
    offer_id: str
    category: str  # "fnb" | "merch" | "transit" | "activation"
    zone: str
    max_wait_trigger_min: float
    min_wait_trigger_min: float
    title_by_locale: Dict[str, str]
    redemption_code: str


@dataclass
class RouteRecommendation:
    fan_id: str
    locale: str
    recommended_gate_id: str
    estimated_wait_min: float
    time_saved_min: float
    fallback_offline_qr_token: str
    message: str
    contextual_offer: Optional[Dict[str, str]] = None


LOCALES: Dict[str, Dict[str, str]] = {
    "en": {
        "route_msg": "Head to {gate} ({zone}). Est. wait {wait:.1f} min (saves {saved:.1f} min).",
        "offline_note": "Offline pass cached.",
    },
    "es": {
        "route_msg": "Dirígete a {gate} ({zone}). Espera est. {wait:.1f} min (ahorras {saved:.1f} min).",
        "offline_note": "Pase sin conexión guardado.",
    },
    "pt": {
        "route_msg": "Vá para {gate} ({zone}). Espera est. {wait:.1f} min (economiza {saved:.1f} min).",
        "offline_note": "Passe offline salvo.",
    },
    "fr": {
        "route_msg": "Allez à {gate} ({zone}). Attente est. {wait:.1f} min (gain de {saved:.1f} min).",
        "offline_note": "Pass hors ligne enregistré.",
    },
    "de": {
        "route_msg": "Gehe zu {gate} ({zone}). Gesch. Wartezeit {wait:.1f} Min. ({saved:.1f} Min. gespart).",
        "offline_note": "Offline-Pass gespeichert.",
    },
    "ja": {
        "route_msg": "{gate} ({zone}) へお進みください。待ち時間 約{wait:.1f}分（{saved:.1f}分短縮）。",
        "offline_note": "オフラインパス保存済み。",
    },
}


def _offline_token(fan_id: str, gate_id: str, venue_id: str) -> str:
    """Deterministic compact checksum token for offline gate fallback.

    FNV-1a pair — mirrors demo/engine.js `hashToken` byte-for-byte so a token
    issued by the static demo validates identically against the API engine.
    Unkeyed by design (rotating HMAC is the Phase-4 upgrade path).
    """
    h1 = h2 = 0x811C9DC5
    for i, ch in enumerate(f"{venue_id}:{fan_id}:{gate_id}"):
        c = ord(ch)
        h1 = ((h1 ^ c) * 0x01000193) & 0xFFFFFFFF
        h2 = ((h2 ^ (c + i)) * 0x01000193) & 0xFFFFFFFF
    return f"RG-{h1:08X}{h2:08X}"[:13]


def recommend_gate(
    *,
    venue_id: str,
    fan_id: str,
    current_gate_id: str,
    gates: List[GateState],
    locale: str = "en",
    requires_accessibility: bool = False,
    offers: Optional[List[Offer]] = None,
    walk_penalty_min: float = 1.5,
) -> RouteRecommendation:
    """Pick the lowest-total-time gate and attach a contextual offer if warranted."""
    if not gates:
        raise ValueError("At least one gate must be provided.")

    lang = locale if locale in LOCALES else "en"
    gate_map = {g.gate_id: g for g in gates}
    current = gate_map.get(current_gate_id)
    baseline_wait = current.estimated_wait_min if current else float("inf")

    candidates = [
        g for g in gates
        if g.online and g.open_lanes > 0 and (not requires_accessibility or g.accessibility_lane)
    ]
    if not candidates:
        raise ValueError("No eligible online gates available.")

    def effective_time(g: GateState) -> float:
        penalty = 0.0 if g.gate_id == current_gate_id else walk_penalty_min
        return round(g.estimated_wait_min + penalty, 2)

    best = min(candidates, key=effective_time)
    best_total = effective_time(best)
    if baseline_wait == float("inf"):
        saved = 0.0
    else:
        saved = max(0.0, round(baseline_wait - best_total, 2))

    msg = LOCALES[lang]["route_msg"].format(
        gate=best.gate_id,
        zone=best.zone,
        wait=best.estimated_wait_min,
        saved=saved,
    )
    msg = f"{msg} {LOCALES[lang]['offline_note']}"

    selected_offer = None
    if offers:
        for offer in offers:
            if (
                offer.zone == best.zone
                and offer.min_wait_trigger_min <= best.estimated_wait_min <= offer.max_wait_trigger_min
            ):
                title = offer.title_by_locale.get(lang) or offer.title_by_locale.get("en", offer.offer_id)
                selected_offer = {
                    "offer_id": offer.offer_id,
                    "category": offer.category,
                    "title": title,
                    "redemption_code": offer.redemption_code,
                }
                break

    return RouteRecommendation(
        fan_id=fan_id,
        locale=lang,
        recommended_gate_id=best.gate_id,
        estimated_wait_min=best.estimated_wait_min,
        time_saved_min=saved,
        fallback_offline_qr_token=_offline_token(fan_id, best.gate_id, venue_id),
        message=msg,
        contextual_offer=selected_offer,
    )


def compute_rebalance_plan(gates: List[GateState], spare_staff: int = 2) -> List[Dict[str, object]]:
    """Greedily allocate spare lane staff to the highest-wait online gate."""
    working = [
        GateState(
            gate_id=g.gate_id,
            zone=g.zone,
            open_lanes=g.open_lanes,
            queue_length=g.queue_length,
            service_rate_per_lane_per_min=g.service_rate_per_lane_per_min,
            accessibility_lane=g.accessibility_lane,
            online=g.online,
        )
        for g in gates
        if g.online
    ]
    actions: List[Dict[str, object]] = []
    for _ in range(max(0, spare_staff)):
        if not working:
            break
        worst = max(working, key=lambda g: g.estimated_wait_min)
        before = worst.estimated_wait_min
        worst.open_lanes += 1
        after = worst.estimated_wait_min
        actions.append(
            {
                "gate_id": worst.gate_id,
                "action": "open_lane",
                "new_open_lanes": worst.open_lanes,
                "wait_before_min": before,
                "wait_after_min": after,
            }
        )
    return actions


def simulate_scenario(
    venue_id: str,
    gates: List[GateState],
    arrivals_by_gate: Dict[str, int],
    locale: str = "en",
    offers: Optional[List[Offer]] = None,
) -> Dict[str, object]:
    """Run a deterministic single-venue congestion snapshot for demo & eval."""
    routed = 0
    total_saved = 0.0
    for gate_id, count in arrivals_by_gate.items():
        for i in range(count):
            rec = recommend_gate(
                venue_id=venue_id,
                fan_id=f"{gate_id}-fan-{i}",
                current_gate_id=gate_id,
                gates=gates,
                locale=locale,
                offers=offers,
            )
            if rec.recommended_gate_id != gate_id:
                routed += 1
                total_saved += rec.time_saved_min
    return {
        "venue_id": venue_id,
        "total_arrivals": sum(arrivals_by_gate.values()),
        "fans_rerouted": routed,
        "total_minutes_saved": round(total_saved, 2),
        "rebalance_plan": compute_rebalance_plan(gates, spare_staff=2),
    }
