import unittest
from roamgate.replay import run_60k_replay
from roamgate.server import dispatch_request, resolve_static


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

        code, spec = dispatch_request("GET", "/v1/openapi.json")
        self.assertEqual(code, 200)
        self.assertIn("/v1/route", spec["paths"])

    def test_static_resolution(self):
        hit = resolve_static("/")
        self.assertIsNotNone(hit)
        self.assertTrue(hit[0].name == "index.html")

        hit = resolve_static("/demo/")
        self.assertIsNotNone(hit)
        self.assertTrue(str(hit[0]).endswith("demo/index.html"))

        hit = resolve_static("/assets/site.css")
        self.assertIsNotNone(hit)
        self.assertEqual(hit[1], "text/css; charset=utf-8")

        self.assertIsNone(resolve_static("/../src/roamgate/core.py"))
        self.assertIsNone(resolve_static("/demo/../../pyproject.toml"))
        self.assertIsNone(resolve_static("/does-not-exist.html"))

    def test_rebalance_endpoint(self):
        code, body = dispatch_request(
            "POST",
            "/v1/rebalance",
            {
                "spare_staff": 2,
                "gates": [
                    {"gate_id": "Gate-A", "zone": "North", "open_lanes": 2, "queue_length": 400},
                    {"gate_id": "Gate-B", "zone": "East", "open_lanes": 4, "queue_length": 40},
                ],
            },
        )
        self.assertEqual(code, 200)
        self.assertEqual(len(body["actions"]), 2)
        self.assertTrue(all(a["gate_id"] == "Gate-A" for a in body["actions"]))


if __name__ == "__main__":
    unittest.main()
