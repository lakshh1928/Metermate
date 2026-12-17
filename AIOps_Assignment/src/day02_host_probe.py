"""Day 02: Local Lab Host Telemetry Probe & Baseline Reporter."""
from __future__ import annotations

import json
import os
import platform
import shutil
import socket
from datetime import datetime, timezone
from pathlib import Path


def collect_local_lab_probe() -> dict:
    """Collect safe, read-only baseline metrics from the local workstation."""
    cwd = Path.cwd()
    disk = shutil.disk_usage(cwd)
    return {
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "hostname": socket.gethostname(),
        "os_system": platform.system(),
        "os_release": platform.release(),
        "architecture": platform.machine(),
        "python_version": platform.python_version(),
        "cpu_logical_cores": os.cpu_count(),
        "workspace_path": str(cwd),
        "disk_total_gb": round(disk.total / (1024**3), 2),
        "disk_used_gb": round(disk.used / (1024**3), 2),
        "disk_free_gb": round(disk.free / (1024**3), 2),
        "disk_used_pct": round((disk.used / disk.total) * 100.0, 2),
    }


def main() -> None:
    probe = collect_local_lab_probe()
    out_path = Path("AIOps_Assignment/outputs/day02_host_probe.json")
    out_path.write_text(json.dumps(probe, indent=2), encoding="utf-8")
    print("=== Day 02 Local Lab Probe ===")
    for k, v in probe.items():
        print(f"  {k:<20}: {v}")
    print(f"Saved JSON baseline to {out_path}")


if __name__ == "__main__":
    main()
