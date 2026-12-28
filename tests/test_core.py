import unittest
from roamgate.core import (
    GateState,
    Offer,
    compute_rebalance_plan,
    recommend_gate,
    simulate_scenario,
)


class TestRoamGateCore(unittest.TestCase):
    def setUp(self):
        self.gates = [
            GateState("Gate-A", "North", open_lanes=2, queue_length=360),  # 10.0 min
            GateState("Gate-B", "East", open_lanes=4, queue_length=144),   # 2.0 min
            GateState("Gate-C", "South", open_lanes=3, queue_length=270, accessibility_lane=True),  # 5.0 min
        ]
        self.offers = [
            Offer(
                offer_id="off-1",
                category="fnb",
                zone="East",
                min_wait_trigger_min=1.0,
                max_wait_trigger_min=5.0,
                title_by_locale={"en": "10% off cold drinks at East Stand", "es": "10% desc. en bebidas (Zona Este)"},
                redemption_code="EAST10",
            )
        ]

    def test_reroutes_to_faster_gate_with_offer(self):
        rec = recommend_gate(
            venue_id="demo-bowl",
            fan_id="fan-1",
            current_gate_id="Gate-A",
            gates=self.gates,
            locale="es",
            offers=self.offers,
        )
        self.assertEqual(rec.recommended_gate_id, "Gate-B")
        self.assertGreater(rec.time_saved_min, 5.0)
        self.assertTrue(rec.fallback_offline_qr_token.startswith("RG-"))
        self.assertIsNotNone(rec.contextual_offer)
        self.assertEqual(rec.contextual_offer["redemption_code"], "EAST10")
        self.assertIn("Dirígete a Gate-B", rec.message)

    def test_respects_accessibility_and_offline_gates(self):
        gates = [
            GateState("Gate-A", "North", open_lanes=4, queue_length=10, accessibility_lane=True, online=False),
            GateState("Gate-B", "East", open_lanes=4, queue_length=20, accessibility_lane=False, online=True),
            GateState("Gate-C", "South", open_lanes=2, queue_length=72, accessibility_lane=True, online=True),
        ]
        rec = recommend_gate(
            venue_id="demo-bowl",
            fan_id="fan-2",
            current_gate_id="Gate-A",
            gates=gates,
            requires_accessibility=True,
        )
        self.assertEqual(rec.recommended_gate_id, "Gate-C")

    def test_rebalance_plan_targets_worst_gate(self):
        plan = compute_rebalance_plan(self.gates, spare_staff=2)
        self.assertEqual(len(plan), 2)
        self.assertEqual(plan[0]["gate_id"], "Gate-A")
        self.assertLess(plan[0]["wait_after_min"], plan[0]["wait_before_min"])

    def test_simulate_scenario(self):
        out = simulate_scenario(
            venue_id="demo-bowl",
            gates=self.gates,
            arrivals_by_gate={"Gate-A": 5, "Gate-B": 2},
            locale="en",
            offers=self.offers,
        )
        self.assertEqual(out["total_arrivals"], 7)
        self.assertEqual(out["fans_rerouted"], 5)
        self.assertGreater(out["total_minutes_saved"], 0)


if __name__ == "__main__":
    unittest.main()
