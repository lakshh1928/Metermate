"""Day 12: Unit Tests for UniPulse Automated Health Check Utility."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import day12_health_check as hc


class TestHealthCheckUtility(unittest.TestCase):
    def test_disk_thresholds(self) -> None:
        self.assertEqual(hc.check_disk_usage(45.0)[0], hc.EXIT_OK)
        self.assertEqual(hc.check_disk_usage(78.5)[0], hc.EXIT_WARNING)
        self.assertEqual(hc.check_disk_usage(91.2)[0], hc.EXIT_CRITICAL)

    def test_process_check(self) -> None:
        healthy = {s: "running" for s in ("api-gateway", "auth-service", "course-reg-service", "payment-service", "postgres-primary")}
        self.assertEqual(hc.check_required_processes(healthy, tuple(healthy.keys()))[0], hc.EXIT_OK)
        degraded = dict(healthy)
        degraded["postgres-primary"] = "stopped"
        self.assertEqual(hc.check_required_processes(degraded, tuple(healthy.keys()))[0], hc.EXIT_CRITICAL)

    def test_endpoint_check(self) -> None:
        self.assertEqual(hc.check_endpoint_latency(120.0, 200)[0], hc.EXIT_OK)
        self.assertEqual(hc.check_endpoint_latency(420.0, 200)[0], hc.EXIT_WARNING)
        self.assertEqual(hc.check_endpoint_latency(95.0, 504)[0], hc.EXIT_CRITICAL)

    def test_missing_snapshot_returns_unknown(self) -> None:
        self.assertEqual(hc.run_all_checks(Path("nonexistent_snapshot.json")), hc.EXIT_UNKNOWN)

    def test_end_to_end_warning_snapshot(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            snap = Path(tmp) / "warn.json"
            snap.write_text(
                json.dumps(
                    {
                        "disk_used_pct": 78.0,
                        "services": {
                            "api-gateway": "running",
                            "auth-service": "running",
                            "course-reg-service": "running",
                            "payment-service": "running",
                            "postgres-primary": "running",
                        },
                        "endpoint_latency_ms": 140.0,
                        "endpoint_http_status": 200,
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(hc.run_all_checks(snap), hc.EXIT_WARNING)


if __name__ == "__main__":
    unittest.main(verbosity=2)
