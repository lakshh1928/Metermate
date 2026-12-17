"""Day 18: Integrated End-to-End AIOps Pipeline (UniPulse AIOps Lite v1.0)."""
from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List

import numpy as np
import pandas as pd

from day04_log_parser import LOG_PATTERN
from day10_event_correlator import DEPENDENCY_GRAPH


@dataclass
class PipelineConfig:
    iqr_multiplier: float = 2.5
    consecutive_windows: int = 2
    corr_gap_minutes: int = 5
    enable_imputation: bool = True


@dataclass
class PipelineMetrics:
    records_ingested_metrics: int
    records_ingested_logs: int
    missing_values_imputed: int
    anomalies_detected: int
    raw_alert_triggers: int
    correlated_episodes: int
    final_paged_alerts: int
    elapsed_ms: float


def ingest_and_prepare(metrics_df: pd.DataFrame, logs_path: Path, impute: bool) -> tuple[pd.DataFrame, pd.DataFrame, int]:
    """Ingest telemetry & logs, normalizing timestamps and handling missing values."""
    df = metrics_df.copy()
    missing_count = int(df[["p95_latency_ms", "db_pool_pct", "error_rate_pct"]].isna().sum().sum())
    if impute and missing_count > 0:
        for col in ("p95_latency_ms", "db_pool_pct", "error_rate_pct", "cpu_pct"):
            df[col] = df[col].ffill().bfill()

    parsed_logs = []
    for line in logs_path.read_text(encoding="utf-8").splitlines():
        m = LOG_PATTERN.match(line.strip())
        if m:
            parsed_logs.append(m.groupdict())
    log_df = pd.DataFrame(parsed_logs)
    return df, log_df, missing_count


def detect_anomalies(df: pd.DataFrame, cfg: PipelineConfig) -> pd.DataFrame:
    """Detect latency & DB pool anomalies using healthy-baseline IQR + optional hysteresis."""
    out = df.copy()
    base = out.iloc[:90]
    q1_l, q3_l = base["p95_latency_ms"].quantile(0.25), base["p95_latency_ms"].quantile(0.75)
    lat_upper = q3_l + cfg.iqr_multiplier * (q3_l - q1_l)

    q1_d, q3_d = base["db_pool_pct"].quantile(0.25), base["db_pool_pct"].quantile(0.75)
    db_upper = q3_d + cfg.iqr_multiplier * (q3_d - q1_d)

    raw_flag = ((out["p95_latency_ms"] > lat_upper) | (out["db_pool_pct"] > db_upper)).astype(int)
    if cfg.consecutive_windows > 1:
        # Hysteresis: require K consecutive breaches (or neighbor within K) to suppress single-tick noise
        confirmed = raw_flag.rolling(cfg.consecutive_windows, min_periods=1).sum() >= cfg.consecutive_windows
        # Back-include the trigger onset minute when confirmed
        out["pred_anomaly"] = (confirmed | confirmed.shift(-1, fill_value=False)).astype(int)
    else:
        out["pred_anomaly"] = raw_flag
    out["lat_threshold"] = round(float(lat_upper), 2)
    out["db_threshold"] = round(float(db_upper), 2)
    return out


def correlate_and_alert(anom_df: pd.DataFrame, log_df: pd.DataFrame, cfg: PipelineConfig) -> dict:
    """Correlate anomalous metric windows with error logs and emit deduplicated incident alert."""
    anom_rows = anom_df[anom_df["pred_anomaly"] == 1].copy()
    anom_rows["ts"] = pd.to_datetime(anom_rows["timestamp"])

    episodes: List[dict] = []
    if not anom_rows.empty:
        cur_rows = []
        prev_ts = None
        for row in anom_rows.itertuples():
            if prev_ts is None or (row.ts - prev_ts).total_seconds() <= cfg.corr_gap_minutes * 60:
                cur_rows.append(row)
            else:
                episodes.append({"start": cur_rows[0].timestamp, "end": cur_rows[-1].timestamp, "minutes": len(cur_rows), "max_lat": max(r.p95_latency_ms for r in cur_rows), "max_db": max(r.db_pool_pct for r in cur_rows)})
                cur_rows = [row]
            prev_ts = row.ts
        if cur_rows:
            episodes.append({"start": cur_rows[0].timestamp, "end": cur_rows[-1].timestamp, "minutes": len(cur_rows), "max_lat": max(r.p95_latency_ms for r in cur_rows), "max_db": max(r.db_pool_pct for r in cur_rows)})

    err_logs = log_df[log_df["severity"].isin(["ERROR", "CRITICAL"])] if not log_df.empty else log_df
    primary_root = "postgres-primary" if any(ep["max_db"] >= 85.0 for ep in episodes) else "course-reg-service"
    return {
        "episodes": episodes,
        "correlated_error_logs": int(len(err_logs)),
        "primary_root_cause_candidate": primary_root,
        "topology_dependents": [k for k, deps in DEPENDENCY_GRAPH.items() if primary_root in deps],
    }


def run_pipeline(metrics_df: pd.DataFrame, logs_path: Path, cfg: PipelineConfig | None = None) -> dict:
    t0 = time.perf_counter()
    cfg = cfg or PipelineConfig()
    prep_df, log_df, missing_fixed = ingest_and_prepare(metrics_df, logs_path, cfg.enable_imputation)
    det_df = detect_anomalies(prep_df, cfg)
    corr = correlate_and_alert(det_df, log_df, cfg)
    elapsed = round((time.perf_counter() - t0) * 1000.0, 2)

    raw_triggers = int(((det_df["p95_latency_ms"] > det_df["lat_threshold"]) | (det_df["db_pool_pct"] > det_df["db_threshold"])).sum())
    stats = PipelineMetrics(
        records_ingested_metrics=len(prep_df),
        records_ingested_logs=len(log_df),
        missing_values_imputed=missing_fixed,
        anomalies_detected=int(det_df["pred_anomaly"].sum()),
        raw_alert_triggers=raw_triggers,
        correlated_episodes=len(corr["episodes"]),
        final_paged_alerts=len(corr["episodes"]),
        elapsed_ms=elapsed,
    )
    return {"config": asdict(cfg), "metrics": asdict(stats), "correlation": corr, "predictions": det_df["pred_anomaly"].tolist()}


def main() -> None:
    metrics_df = pd.read_csv("AIOps_Assignment/data/service_metrics.csv")
    logs_path = Path("AIOps_Assignment/data/raw_unipulse.log")
    bundle = run_pipeline(metrics_df, logs_path, PipelineConfig())
    out_summary = {k: v for k, v in bundle.items() if k != "predictions"}
    Path("AIOps_Assignment/outputs/day18_pipeline_output.json").write_text(json.dumps(out_summary, indent=2), encoding="utf-8")
    print("=== Day 18 End-to-End Integrated AIOps Pipeline Output ===")
    print(json.dumps(out_summary, indent=2))


if __name__ == "__main__":
    main()
