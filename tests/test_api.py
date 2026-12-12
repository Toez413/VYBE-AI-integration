import json
import os
import socket
import threading
import time
import unittest
from http.client import HTTPConnection
from pathlib import Path
from unittest.mock import patch

import uvicorn

from app.provider import get_provider


class ServiceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.dict(os.environ, VYBE_AI_PROVIDER="demo",
                        VYBE_CORS_ORIGINS="http://localhost:4321"):
            from app.main import app

        sock = socket.socket()
        cls.addClassCleanup(sock.close)
        sock.bind(("127.0.0.1", 8001))
        server = uvicorn.Server(uvicorn.Config(app, log_level="error"))
        thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        cls.addClassCleanup(thread.join, 5)
        cls.addClassCleanup(setattr, server, "should_exit", True)
        for _ in range(250):
            if server.started:
                return
            time.sleep(0.02)
        raise RuntimeError("Server failed to start")

    def request(self, method, path, body=None, headers=None, status=200):
        client = HTTPConnection("127.0.0.1", 8001, timeout=5)
        try:
            client.request(method, path, body, headers or {})
            response = client.getresponse()
            raw = response.read()
            self.assertEqual(response.status, status, raw)
            return response.headers if method == "OPTIONS" else json.loads(raw)
        finally:
            client.close()

    def post(self, name, status=200, **changes):
        path = Path(__file__).resolve().parents[1] / "examples" / f"{name}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        result = self.request("POST", "/api/ai/" + name, json.dumps(data | changes),
                              {"Content-Type": "application/json"}, status)
        if status == 200:
            self.assertEqual(result["provider"], "demo")
            self.assertIs(result["demo"], True)
        return result

    def test_existing_routes(self):
        self.assertEqual(self.request("GET", "/"), {"service": "VYBE AI", "status": "running"})
        self.assertEqual(self.request("GET", "/health"), {"status": "ok"})

    def test_campaign(self):
        campaign = self.post("campaign")
        self.assertEqual(campaign, self.post("campaign"))
        self.assertIn("Midnight Tram", campaign["caption"])
        self.assertIn("$20", campaign["budget_plan"])
        self.assertIn("organic", self.post("campaign", budget_usd=0)["budget_plan"])

    def test_trend(self):
        self.assertEqual(self.post("explain-trend")["percent_change"], 25)
        down = self.post("explain-trend", current=400)
        self.assertEqual((down["direction"], down["percent_change"]), ("down", -50))
        self.assertIsNone(self.post("explain-trend", previous=0)["percent_change"])
        self.assertEqual(self.post("explain-trend", current=800)["direction"], "flat")

    def test_strategy(self):
        plan = self.post("strategy")
        self.assertEqual(len(plan["milestones"]), 4)
        self.assertNotEqual(plan["milestones"], self.post("strategy", stage="new")["milestones"])

    def test_invalid_inputs(self):
        for name, changes in [
            ("campaign", {"artist": "  "}), ("campaign", {"budget_usd": -1}),
            ("strategy", {"stage": "unknown"}), ("strategy", {"extra": True}),
            ("explain-trend", {"current": "5"}), ("explain-trend", {"previous": -1}),
        ]:
            with self.subTest(name=name, changes=changes):
                self.assertIn("detail", self.post(name, 422, **changes))

    def test_cors(self):
        for origin, status in [("http://localhost:4321", 200), ("https://example.org", 400)]:
            headers = self.request("OPTIONS", "/api/ai/campaign", headers={
                "Origin": origin, "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type",
            }, status=status)
            self.assertEqual(headers.get("Access-Control-Allow-Origin"),
                             origin if status == 200 else None)

    def test_unknown_provider(self):
        with self.assertRaises(ValueError):
            get_provider("missing")
