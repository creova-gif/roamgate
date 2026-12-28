"""Zero-dependency stdlib HTTP JSON API for RoamGate.

Endpoints:
  GET  /v1/health
  GET  /v1/replay-60k
  POST /v1/route
  POST /v1/rebalance
  POST /v1/simulate
"""
from __future__ import annotations

import json
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any, Dict, List

from roamgate.core import GateState, Offer, compute_rebalance_plan, recommend_gate, simulate_scenario
from roamgate.replay import run_60k_replay


def _parse_gates(raw: List[Dict[str, Any]]) -> List[GateState]:
    return [
        GateState(
            gate_id=g["gate_id"],
            zone=g.get("zone", "General"),
            open_lanes=int(g["open_lanes"]),
            queue_length=int(g["queue_length"]),
            service_rate_per_lane_per_min=float(g.get("service_rate_per_lane_per_min", 18.0)),
            accessibility_lane=bool(g.get("accessibility_lane", False)),
            online=bool(g.get("online", True)),
        )
        for g in raw
    ]


def _parse_offers(raw: List[Dict[str, Any]] | None) -> List[Offer] | None:
    if not raw:
        return None
    return [
        Offer(
            offer_id=o["offer_id"],
            category=o.get("category", "fnb"),
            zone=o["zone"],
            min_wait_trigger_min=float(o.get("min_wait_trigger_min", 0.0)),
            max_wait_trigger_min=float(o.get("max_wait_trigger_min", 10.0)),
            title_by_locale=o.get("title_by_locale", {}),
            redemption_code=o["redemption_code"],
        )
        for o in raw
    ]


def dispatch_request(method: str, path: str, payload: Dict[str, Any] | None = None) -> tuple[int, Dict[str, Any]]:
    payload = payload or {}
    if method == "GET" and path == "/v1/health":
        return 200, {"status": "ok", "service": "roamgate", "rule_15_2_compliant": True}
    if method == "GET" and path == "/v1/replay-60k":
        return 200, run_60k_replay()
    if method == "POST" and path == "/v1/route":
        rec = recommend_gate(
            venue_id=payload.get("venue_id", "demo-bowl"),
            fan_id=payload.get("fan_id", "fan-0"),
            current_gate_id=payload["current_gate_id"],
            gates=_parse_gates(payload["gates"]),
            locale=payload.get("locale", "en"),
            requires_accessibility=bool(payload.get("requires_accessibility", False)),
            offers=_parse_offers(payload.get("offers")),
        )
        return 200, asdict(rec)
    if method == "POST" and path == "/v1/rebalance":
        actions = compute_rebalance_plan(
            _parse_gates(payload["gates"]),
            spare_staff=int(payload.get("spare_staff", 2)),
        )
        return 200, {"actions": actions}
    if method == "POST" and path == "/v1/simulate":
        out = simulate_scenario(
            venue_id=payload.get("venue_id", "demo-bowl"),
            gates=_parse_gates(payload["gates"]),
            arrivals_by_gate={k: int(v) for k, v in payload.get("arrivals_by_gate", {}).items()},
            locale=payload.get("locale", "en"),
            offers=_parse_offers(payload.get("offers")),
        )
        return 200, out
    return 404, {"error": f"Unknown route: {method} {path}"}


class RoamGateHandler(BaseHTTPRequestHandler):
    def _send_json(self, code: int, body: Dict[str, Any]) -> None:
        raw = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        code, body = dispatch_request("GET", self.path)
        self._send_json(code, body)

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
        try:
            payload = json.loads(raw)
            code, body = dispatch_request("POST", self.path, payload)
        except (KeyError, ValueError, json.JSONDecodeError) as exc:
            code, body = 400, {"error": str(exc)}
        self._send_json(code, body)


def serve(host: str = "127.0.0.1", port: int = 8080) -> None:
    server = HTTPServer((host, port), RoamGateHandler)
    print(f"RoamGate API listening on http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    serve()
