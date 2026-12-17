"""Day 10: Topology-Aware Time-Window Event Correlation Engine."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

import pandas as pd

DEPENDENCY_GRAPH: Dict[str, List[str]] = {
    "api-gateway": ["auth-service", "course-reg-service", "payment-service"],
    "course-reg-service": ["postgres-primary", "redis-cache"],
    "payment-service": ["postgres-primary"],
    "auth-service": ["redis-cache", "postgres-primary"],
    "postgres-primary": [],
    "redis-cache": [],
}


def correlate_incident(logs_csv: Path, metrics_csv: Path, window_minutes: int = 5) -> dict:
    logs = pd.read_csv(logs_csv)
    metrics = pd.read_csv(metrics_csv)

    logs["ts"] = pd.to_datetime(logs["timestamp"])
    metrics["ts"] = pd.to_datetime(metrics["timestamp"])

    # Extract significant events from metrics & logs
    events = []
    for row in metrics.itertuples():
        if row.db_pool_pct >= 85.0:
            events.append({"ts": row.ts, "source": "metric", "service": "postgres-primary", "signal": f"db_pool_pct={row.db_pool_pct}%"})
        if row.p95_latency_ms >= 500.0:
            events.append({"ts": row.ts, "source": "metric", "service": "course-reg-service", "signal": f"p95_latency_ms={row.p95_latency_ms}"})
        if row.error_rate_pct >= 3.0:
            events.append({"ts": row.ts, "source": "metric", "service": "payment-service", "signal": f"error_rate_pct={row.error_rate_pct}%"})

    err_logs = logs[logs["severity"].isin(["ERROR", "CRITICAL"])]
    for row in err_logs.itertuples():
        if row.error_code in ("ERR_DB_POOL_EXHAUSTED", "ERR_UPSTREAM_TIMEOUT", "ERR_PAYMENT_GATEWAY_504"):
            events.append({"ts": row.ts, "source": "log", "service": row.service, "signal": row.error_code})

    ev_df = pd.DataFrame(events).sort_values("ts").reset_index(drop=True)
    # Cluster into incident episodes using time-gap <= window_minutes
    clusters = []
    current = []
    last_ts = None
    for rec in ev_df.to_dict("records"):
        if last_ts is None or (rec["ts"] - last_ts).total_seconds() <= window_minutes * 60:
            current.append(rec)
        else:
            clusters.append(current)
            current = [rec]
        last_ts = rec["ts"]
    if current:
        clusters.append(current)

    # Identify primary root cluster (largest multi-service cluster)
    main_cluster = max(clusters, key=len)
    services_involved = sorted({e["service"] for e in main_cluster})
    first_seen = {svc: min(e["ts"] for e in main_cluster if e["service"] == svc) for svc in services_involved}

    # Score candidate root causes: downstream leaves with earliest timestamp & upstream dependents
    candidates = []
    for svc in services_involved:
        dependents = [s for s, deps in DEPENDENCY_GRAPH.items() if svc in deps and s in services_involved]
        count = sum(1 for e in main_cluster if e["service"] == svc)
        candidates.append(
            {
                "service": svc,
                "first_seen": first_seen[svc].strftime("%Y-%m-%d %H:%M:%S"),
                "signal_count": count,
                "affected_upstream_dependents": dependents,
                "role": "LIKELY_ROOT_CAUSE" if len(DEPENDENCY_GRAPH[svc]) == 0 and len(dependents) >= 2 else "SYMPTOM_PROPAGATION",
            }
        )
    candidates.sort(key=lambda c: (0 if c["role"] == "LIKELY_ROOT_CAUSE" else 1, c["first_seen"]))

    return {
        "incident_id": "INC-2026-1203",
        "window_start": main_cluster[0]["ts"].strftime("%Y-%m-%d %H:%M:%S"),
        "window_end": main_cluster[-1]["ts"].strftime("%Y-%m-%d %H:%M:%S"),
        "total_correlated_signals": len(main_cluster),
        "services_affected": services_involved,
        "causal_ranking": candidates,
    }


def main() -> None:
    bundle = correlate_incident(
        Path("AIOps_Assignment/data/parsed_logs.csv"),
        Path("AIOps_Assignment/data/service_metrics.csv"),
    )
    out = Path("AIOps_Assignment/outputs/day10_correlated_incident.json")
    out.write_text(json.dumps(bundle, indent=2), encoding="utf-8")
    print("=== Day 10 Correlated Incident Summary ===")
    print(json.dumps(bundle, indent=2))


if __name__ == "__main__":
    main()
