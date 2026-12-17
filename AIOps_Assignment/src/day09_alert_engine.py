"""Day 09: Alert Rule Evaluation, Deduplication, Grouping & Inhibition Engine."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

import pandas as pd


@dataclass(frozen=True)
class AlertRule:
    rule_id: str
    service: str
    metric: str
    threshold: float
    min_duration_min: int
    severity: str
    route_team: str


RULES: List[AlertRule] = [
    AlertRule("ALT-DB-POOL", "postgres-primary", "db_pool_pct", 85.0, 3, "CRITICAL", "dba-oncall"),
    AlertRule("ALT-LAT-HIGH", "course-reg-service", "p95_latency_ms", 400.0, 3, "WARNING", "platform-sre"),
    AlertRule("ALT-ERR-5XX", "payment-service", "error_rate_pct", 2.0, 2, "CRITICAL", "payments-oncall"),
    AlertRule("ALT-CPU-HIGH", "api-gateway", "cpu_pct", 78.0, 5, "WARNING", "infra-ops"),
]


def evaluate_alerts(df: pd.DataFrame) -> Dict[str, object]:
    """Compare naive per-minute alerting against duration + deduplication + inhibition."""
    raw_alerts: List[dict] = []
    grouped_alerts: List[dict] = []
    active_streaks: Dict[str, int] = {r.rule_id: 0 for r in RULES}
    open_incidents: Dict[str, dict] = {}

    for row in df.itertuples():
        for rule in RULES:
            val = float(getattr(row, rule.metric))
            if val >= rule.threshold:
                raw_alerts.append({"ts": row.timestamp, "rule": rule.rule_id, "service": rule.service, "val": val})
                active_streaks[rule.rule_id] += 1
                if active_streaks[rule.rule_id] >= rule.min_duration_min and rule.rule_id not in open_incidents:
                    inc = {
                        "alert_id": f"{rule.rule_id}@{row.timestamp}",
                        "rule": rule.rule_id,
                        "service": rule.service,
                        "severity": rule.severity,
                        "route": rule.route_team,
                        "started_at": row.timestamp,
                        "peak_val": val,
                        "inhibited_by": None,
                    }
                    open_incidents[rule.rule_id] = inc
                elif rule.rule_id in open_incidents:
                    open_incidents[rule.rule_id]["peak_val"] = max(open_incidents[rule.rule_id]["peak_val"], val)
            else:
                if rule.rule_id in open_incidents:
                    closed = open_incidents.pop(rule.rule_id)
                    closed["resolved_at"] = row.timestamp
                    grouped_alerts.append(closed)
                active_streaks[rule.rule_id] = 0

    for rem in open_incidents.values():
        rem["resolved_at"] = df.iloc[-1]["timestamp"]
        grouped_alerts.append(rem)

    # Inhibition rule: if ALT-DB-POOL (root CRITICAL) overlaps with symptom ALT-LAT-HIGH, suppress ALT-LAT-HIGH
    db_windows = [(a["started_at"], a["resolved_at"]) for a in grouped_alerts if a["rule"] == "ALT-DB-POOL"]
    delivered = []
    suppressed = 0
    for alert in grouped_alerts:
        if alert["rule"] == "ALT-LAT-HIGH":
            if any(alert["started_at"] <= e and s <= alert["resolved_at"] for s, e in db_windows):
                alert["inhibited_by"] = "ALT-DB-POOL"
                suppressed += 1
                continue
        delivered.append(alert)

    return {
        "naive_raw_alerts": len(raw_alerts),
        "after_duration_and_dedup": len(grouped_alerts),
        "suppressed_by_inhibition": suppressed,
        "final_paged_alerts": len(delivered),
        "noise_reduction_pct": round((1 - len(delivered) / max(1, len(raw_alerts))) * 100, 1),
        "delivered_alerts": delivered,
    }


def main() -> None:
    df = pd.read_csv("AIOps_Assignment/data/service_metrics.csv")
    result = evaluate_alerts(df)
    Path("AIOps_Assignment/outputs/day09_alerts.json").write_text(json.dumps(result, indent=2), encoding="utf-8")

    print("=== Day 09 Alert Noise Reduction Results ===")
    print(f"Naive Per-Minute Alerts      : {result['naive_raw_alerts']}")
    print(f"After Duration + Dedup       : {result['after_duration_and_dedup']}")
    print(f"Suppressed by Inhibition     : {result['suppressed_by_inhibition']}")
    print(f"Final Actionable Pages Sent  : {result['final_paged_alerts']}")
    print(f"Total Noise Reduction        : {result['noise_reduction_pct']}%")
    print("\nDelivered Alert Payloads:")
    for a in result["delivered_alerts"]:
        print(f"  - [{a['severity']}] {a['rule']} ({a['service']} -> {a['route']}) {a['started_at']}..{a['resolved_at']} peak={a['peak_val']:.2f}")


if __name__ == "__main__":
    main()
