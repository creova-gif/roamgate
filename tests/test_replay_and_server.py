import unittest
from roamgate.replay import run_60k_replay
from roamgate.server import dispatch_request


class TestReplayAndServer(unittest.TestCase):
    def test_60k_replay_improves_waits_and_issues_offline_tokens(self):
        res = run_60k_replay()
        self.assertEqual(res["total_seats"], 60_000)
        self.assertLess(res["roamgate_avg_wait_min"], res["baseline_avg_wait_min"])
        self.assertLess(res["roamgate_peak_wait_min"], res["baseline_peak_wait_min"])
        self.assertGreater(res["offline_qr_tokens_issued"], 0)
        self.assertGreater(res["fans_rerouted"], 0)

    def test_server_dispatch_routes(self):
        code, body = dispatch_request("GET", "/v1/health")
        self.assertEqual(code, 200)
        self.assertTrue(body["rule_15_2_compliant"])

        code, rbody = dispatch_request(
            "POST",
            "/v1/route",
            {
                "venue_id": "demo-bowl",
                "fan_id": "f-10",
                "current_gate_id": "Gate-A",
                "locale": "pt",
                "gates": [
                    {"gate_id": "Gate-A", "zone": "North", "open_lanes": 2, "queue_length": 360},
                    {"gate_id": "Gate-B", "zone": "East", "open_lanes": 4, "queue_length": 72},
                ],
            },
        )
        self.assertEqual(code, 200)
        self.assertEqual(rbody["recommended_gate_id"], "Gate-B")
        self.assertIn("Vá para Gate-B", rbody["message"])

        code, _ = dispatch_request("GET", "/v1/missing")
        self.assertEqual(code, 404)


if __name__ == "__main__":
    unittest.main()
