"""Zero-dependency stdlib HTTP server for RoamGate.

Endpoints:
  GET  /v1/health
  GET  /v1/openapi.json
  GET  /v1/replay-60k
  POST /v1/route
  POST /v1/rebalance
  POST /v1/simulate

Static assets:
  /demo/*  -> demo/   (interactive ops console)
  /*       -> site/   (marketing site; / serves index.html)
"""
from __future__ import annotations

import argparse
import json
import mimetypes
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import unquote, urlparse

from roamgate.core import GateState, Offer, compute_rebalance_plan, recommend_gate, simulate_scenario
from roamgate.replay import run_60k_replay

REPO_ROOT = Path(__file__).resolve().parents[2]
DEMO_DIR = REPO_ROOT / "demo"
SITE_DIR = REPO_ROOT / "site"

_OPENAPI: Dict[str, Any] = {
    "openapi": "3.0.3",
    "info": {
        "title": "RoamGate API",
        "version": "0.1.0",
        "description": (
            "Offline-resilient venue operations and fan-flow routing engine. "
            "Deterministic queue math; zero model training on organizer or sponsor data (NFL 2027 Rule 15.2)."
        ),
    },
    "paths": {
        "/v1/health": {"get": {"summary": "Service health + compliance flag"}},
        "/v1/replay-60k": {"get": {"summary": "Run the verified 60k-seat ingress + 30-min outage benchmark"}},
        "/v1/route": {"post": {"summary": "Recommend the lowest-total-time gate for a fan"}},
        "/v1/rebalance": {"post": {"summary": "Greedy spare-staff lane allocation plan"}},
        "/v1/simulate": {"post": {"summary": "Deterministic single-venue congestion snapshot"}},
    },
}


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
    if method == "GET" and path == "/v1/openapi.json":
        return 200, _OPENAPI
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


_CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".mjs": "text/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
    ".ico": "image/x-icon",
    ".txt": "text/plain; charset=utf-8",
    ".md": "text/markdown; charset=utf-8",
    ".woff2": "font/woff2",
}


def resolve_static(path: str) -> Optional[Tuple[Path, str]]:
    """Map a URL path to a file under demo/ or site/. Returns (path, content_type) or None.

    Path traversal outside the two roots is rejected.
    """
    parsed = urlparse(path)
    rel = unquote(parsed.path).lstrip("/")
    if rel.startswith("demo/") or rel == "demo":
        root = DEMO_DIR
        rel = rel[5:] if rel.startswith("demo/") else ""
    else:
        root = SITE_DIR
    rel = rel.split("?", 1)[0].split("#", 1)[0]
    if not rel or rel.endswith("/"):
        rel = rel + "index.html"
    candidate = (root / rel).resolve()
    try:
        candidate.relative_to(root.resolve())
    except ValueError:
        return None
    if not candidate.is_file():
        return None
    ctype = _CONTENT_TYPES.get(candidate.suffix.lower()) or mimetypes.guess_type(str(candidate))[0] or "application/octet-stream"
    return candidate, ctype


class RoamGateHandler(BaseHTTPRequestHandler):
    server_version = "RoamGate/0.1"

    def _send_json(self, code: int, body: Dict[str, Any]) -> None:
        raw = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(raw)

    def _send_file(self, file_path: Path, ctype: str) -> None:
        raw = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        parsed_path = urlparse(self.path).path
        if parsed_path.startswith("/v1/") or parsed_path == "/v1":
            code, body = dispatch_request("GET", parsed_path)
            self._send_json(code, body)
            return
        resolved = resolve_static(self.path)
        if resolved is None:
            self._send_json(404, {"error": "Not found"})
            return
        file_path, ctype = resolved
        self._send_file(file_path, ctype)

    def do_POST(self) -> None:
        parsed_path = urlparse(self.path).path
        if not parsed_path.startswith("/v1/"):
            self._send_json(404, {"error": f"Unknown route: POST {parsed_path}"})
            return
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
        try:
            payload = json.loads(raw)
            code, body = dispatch_request("POST", parsed_path, payload)
        except (KeyError, ValueError, json.JSONDecodeError) as exc:
            code, body = 400, {"error": str(exc)}
        self._send_json(code, body)

    def log_message(self, fmt: str, *args: Any) -> None:
        pass


def serve(host: str = "127.0.0.1", port: int = 8080) -> None:
    server = HTTPServer((host, port), RoamGateHandler)
    print(f"RoamGate listening on http://{host}:{port}  (API /v1/*, demo /demo/, site /)")
    server.serve_forever()


def main() -> None:
    parser = argparse.ArgumentParser(description="RoamGate API + static server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    serve(host=args.host, port=args.port)


if __name__ == "__main__":
    main()
