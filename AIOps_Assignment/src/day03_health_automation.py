"""Day 03: Python Operations Automation — Node Health CSV Checker & Reporter."""
from __future__ import annotations

import argparse
import csv
import logging
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Tuple

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("health_automation")


@dataclass
class NodeMetric:
    node_id: str
    role: str
    cpu_pct: float
    mem_pct: float
    disk_pct: float
    load_1m: float
    active_procs: int
    open_fds: int


def evaluate_node(node: NodeMetric) -> Tuple[str, List[str]]:
    """Evaluate a node against warning/critical operational thresholds."""
    reasons: List[str] = []
    severity = "OK"

    if node.cpu_pct >= 85.0:
        severity = "CRITICAL"
        reasons.append(f"CPU={node.cpu_pct:.1f}% (>=85%)")
    elif node.cpu_pct >= 70.0:
        severity = "WARNING"
        reasons.append(f"CPU={node.cpu_pct:.1f}% (>=70%)")

    if node.mem_pct >= 90.0:
        severity = "CRITICAL"
        reasons.append(f"MEM={node.mem_pct:.1f}% (>=90%)")
    elif node.mem_pct >= 80.0:
        if severity != "CRITICAL":
            severity = "WARNING"
        reasons.append(f"MEM={node.mem_pct:.1f}% (>=80%)")

    if node.disk_pct >= 85.0:
        severity = "CRITICAL"
        reasons.append(f"DISK={node.disk_pct:.1f}% (>=85%)")
    elif node.disk_pct >= 70.0:
        if severity != "CRITICAL":
            severity = "WARNING"
        reasons.append(f"DISK={node.disk_pct:.1f}% (>=70%)")

    return severity, reasons


def parse_csv_rows(csv_path: Path) -> Tuple[List[NodeMetric], List[str]]:
    """Load node telemetry CSV safely, isolating malformed records."""
    if not csv_path.exists():
        raise FileNotFoundError(f"Telemetry input not found: {csv_path}")

    nodes: List[NodeMetric] = []
    errors: List[str] = []
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for idx, row in enumerate(reader, start=2):
            try:
                nodes.append(
                    NodeMetric(
                        node_id=row["node_id"].strip(),
                        role=row["role"].strip(),
                        cpu_pct=float(row["cpu_pct"]),
                        mem_pct=float(row["mem_pct"]),
                        disk_pct=float(row["disk_pct"]),
                        load_1m=float(row["load_1m"]),
                        active_procs=int(row["active_procs"]),
                        open_fds=int(row["open_fds"]),
                    )
                )
            except (KeyError, ValueError) as exc:
                msg = f"Line {idx} skipped ({row.get('node_id', 'unknown')}): {exc}"
                logger.warning(msg)
                errors.append(msg)
    return nodes, errors


def build_report(nodes: List[NodeMetric], errors: List[str]) -> str:
    """Format a human-readable timestamped operations summary report."""
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    lines = [
        f"UNIPULSE FLEET HEALTH REPORT — Generated {now}",
        "=" * 74,
        f"{'NODE ID':<18} {'ROLE':<20} {'CPU%':>6} {'MEM%':>6} {'DISK%':>6} {'STATUS':<10} DETAILS",
        "-" * 74,
    ]
    counts = {"OK": 0, "WARNING": 0, "CRITICAL": 0}
    for n in nodes:
        sev, reasons = evaluate_node(n)
        counts[sev] += 1
        detail = "; ".join(reasons) if reasons else "Within baseline"
        lines.append(
            f"{n.node_id:<18} {n.role:<20} {n.cpu_pct:>6.1f} {n.mem_pct:>6.1f} "
            f"{n.disk_pct:>6.1f} {sev:<10} {detail}"
        )
    lines.extend(
        [
            "-" * 74,
            f"Summary: Total Valid={len(nodes)} | OK={counts['OK']} | WARNING={counts['WARNING']} | CRITICAL={counts['CRITICAL']} | Parse Errors={len(errors)}",
        ]
    )
    if errors:
        lines.append("Skipped Records:")
        lines.extend(f"  - {e}" for e in errors)
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="UniPulse Node Health Automation")
    parser.add_argument("--input", default="AIOps_Assignment/data/host_checks_input.csv")
    parser.add_argument("--output", default="AIOps_Assignment/outputs/day03_health_report.txt")
    args = parser.parse_args()

    nodes, errors = parse_csv_rows(Path(args.input))
    report = build_report(nodes, errors)
    out_file = Path(args.output)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(report, encoding="utf-8")
    print(report)
    logger.info("Report written to %s", out_file)


if __name__ == "__main__":
    main()
