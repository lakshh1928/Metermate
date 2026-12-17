"""Day 12: Reusable Automated Health Check CLI Utility (Nagios-compatible exit codes)."""
from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Dict, Tuple

EXIT_OK = 0
EXIT_WARNING = 1
EXIT_CRITICAL = 2
EXIT_UNKNOWN = 3

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("unipulse_health_check")


def check_disk_usage(used_pct: float, warn: float = 75.0, crit: float = 85.0) -> Tuple[int, str]:
    if used_pct >= crit:
        return EXIT_CRITICAL, f"CRITICAL: Disk usage {used_pct:.1f}% >= {crit:.1f}%"
    if used_pct >= warn:
        return EXIT_WARNING, f"WARNING: Disk usage {used_pct:.1f}% >= {warn:.1f}%"
    return EXIT_OK, f"OK: Disk usage {used_pct:.1f}% within limits"


def check_required_processes(active_procs: Dict[str, str], required: Tuple[str, ...]) -> Tuple[int, str]:
    down = [svc for svc in required if active_procs.get(svc) != "running"]
    if down:
        return EXIT_CRITICAL, f"CRITICAL: Services not running: {', '.join(down)}"
    return EXIT_OK, f"OK: All {len(required)} required services running"


def check_endpoint_latency(latency_ms: float, http_status: int, warn_ms: float = 300.0, crit_ms: float = 800.0) -> Tuple[int, str]:
    if http_status >= 500 or http_status == 0:
        return EXIT_CRITICAL, f"CRITICAL: Health endpoint returned HTTP {http_status}"
    if latency_ms >= crit_ms:
        return EXIT_CRITICAL, f"CRITICAL: Endpoint latency {latency_ms:.0f}ms >= {crit_ms:.0f}ms"
    if latency_ms >= warn_ms:
        return EXIT_WARNING, f"WARNING: Endpoint latency {latency_ms:.0f}ms >= {warn_ms:.0f}ms"
    return EXIT_OK, f"OK: Endpoint HTTP {http_status} in {latency_ms:.0f}ms"


def run_all_checks(snapshot_path: Path) -> int:
    try:
        payload = json.loads(snapshot_path.read_text(encoding="utf-8"))
    except Exception as exc:
        logger.error("UNKNOWN: Failed to load snapshot %s: %s", snapshot_path, exc)
        return EXIT_UNKNOWN

    results = [
        check_disk_usage(float(payload["disk_used_pct"])),
        check_required_processes(
            payload["services"],
            ("api-gateway", "auth-service", "course-reg-service", "payment-service", "postgres-primary"),
        ),
        check_endpoint_latency(float(payload["endpoint_latency_ms"]), int(payload["endpoint_http_status"])),
    ]
    overall = max(code for code, _ in results)
    for code, msg in results:
        print(f"[code={code}] {msg}")
    label = {0: "OK", 1: "WARNING", 2: "CRITICAL", 3: "UNKNOWN"}[overall]
    print(f"OVERALL HEALTH STATUS: {label} (exit={overall})")
    return overall


def main() -> int:
    parser = argparse.ArgumentParser(description="UniPulse Lab Health Check CLI")
    parser.add_argument("--snapshot", required=True, help="Path to JSON lab telemetry snapshot")
    args = parser.parse_args()
    return run_all_checks(Path(args.snapshot))


if __name__ == "__main__":
    sys.exit(main())
