"""Day 04: Log Generator & Regex Parser for UniPulse Campus Portal."""
from __future__ import annotations

import csv
import random
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

LOG_PATTERN = re.compile(
    r"^(?P<timestamp>\d{4}-\d{2}-\d{2}\s\d{2}:\d{2}:\d{2})\s+"
    r"(?P<severity>INFO|WARN|ERROR|CRITICAL)\s+"
    r"\[(?P<service>[a-z0-9\-]+)\]\s+"
    r"(?P<component>[a-zA-Z0-9_\.]+)\s+"
    r"trace=(?P<trace_id>[a-f0-9]+)\s+"
    r"code=(?P<error_code>[A-Z0-9_]+)\s+"
    r"latency_ms=(?P<latency_ms>\d+)\s+"
    r"msg=\"(?P<message>[^\"]+)\"$"
)


def generate_raw_logs(out_path: Path, seed: int = 42) -> int:
    """Create 2,400 deterministic simulated UniPulse log entries across 8 hours."""
    rng = random.Random(seed)
    start = datetime(2026, 12, 3, 8, 0, 0)
    services = [
        ("api-gateway", "nginx.proxy"),
        ("auth-service", "jwt.validator"),
        ("course-reg-service", "enrollment.handler"),
        ("payment-service", "checkout.processor"),
        ("postgres-primary", "conn.pool"),
        ("redis-cache", "session.store"),
    ]
    lines = []
    for i in range(2400):
        ts = start + timedelta(seconds=i * 12)
        minute_of_day = (ts.hour - 8) * 60 + ts.minute
        in_spike_1 = 95 <= minute_of_day <= 110      # 09:35-09:50 noisy auth retry burst
        in_incident = 315 <= minute_of_day <= 345     # 13:15-13:45 DB pool outage (INC-2026-1203)

        svc, comp = rng.choice(services)
        trace = f"{rng.getrandbits(48):012x}"

        if in_incident and rng.random() < 0.72:
            roll = rng.random()
            if roll < 0.35:
                svc, comp = "postgres-primary", "conn.pool"
                sev, code, lat = "ERROR", "ERR_DB_POOL_EXHAUSTED", rng.randint(1800, 4200)
                msg = f"Connection pool saturated (100/100 active) waiting client slot={rng.randint(10, 45)}"
            elif roll < 0.68:
                svc, comp = "course-reg-service", "enrollment.handler"
                sev, code, lat = "ERROR", "ERR_UPSTREAM_TIMEOUT", rng.randint(3000, 5200)
                msg = f"Database query timeout after {lat}ms for student_id=STU{rng.randint(1000, 9999)}"
            elif roll < 0.88:
                svc, comp = "payment-service", "checkout.processor"
                sev, code, lat = "CRITICAL", "ERR_PAYMENT_GATEWAY_504", rng.randint(4500, 6100)
                msg = f"Upstream 504 gateway timeout txn=TXN{rng.randint(50000, 99999)}"
            else:
                svc, comp = "api-gateway", "nginx.proxy"
                sev, code, lat = "WARN", "WARN_CIRCUIT_HALF_OPEN", rng.randint(900, 1900)
                msg = "Upstream circuit breaker tripped for course-reg-service"
        elif in_spike_1 and rng.random() < 0.55:
            svc, comp = "auth-service", "jwt.validator"
            sev, code, lat = "WARN", "WARN_TOKEN_EXPIRED_RETRY", rng.randint(85, 240)
            msg = f"Client IP 10.24.{rng.randint(1,9)}.{rng.randint(10,200)} presented expired JWT token"
        else:
            r = rng.random()
            if r < 0.84:
                sev, code, lat = "INFO", "HTTP_200_OK", rng.randint(18, 135)
                msg = f"Processed request successfully on {comp}"
            elif r < 0.94:
                sev, code, lat = "WARN", "WARN_SLOW_QUERY", rng.randint(280, 620)
                msg = f"Query duration {lat}ms exceeded 250ms soft SLA"
            elif r < 0.985:
                sev, code, lat = "ERROR", "ERR_CACHE_MISS_FALLBACK", rng.randint(190, 410)
                msg = f"Redis key miss session_{rng.randint(100,999)}; fallback to primary DB"
            else:
                sev, code, lat = "ERROR", "ERR_VALIDATION_422", rng.randint(22, 65)
                msg = "Invalid course code payload rejected"

        lines.append(
            f"{ts.strftime('%Y-%m-%d %H:%M:%S')} {sev:<8} [{svc}] {comp} "
            f"trace={trace} code={code} latency_ms={lat} msg=\"{msg}\""
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(lines)


def parse_logs(raw_path: Path, csv_out: Path) -> dict:
    """Parse raw logs into structured CSV and compute hourly/type aggregations."""
    records = []
    malformed = 0
    sev_counts: Counter = Counter()
    svc_errors: Counter = Counter()
    err_code_counts: Counter = Counter()
    hourly_errors: defaultdict = defaultdict(int)

    with raw_path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            m = LOG_PATTERN.match(line)
            if not m:
                malformed += 1
                continue
            rec = m.groupdict()
            records.append(rec)
            sev = rec["severity"]
            sev_counts[sev] += 1
            if sev in ("ERROR", "CRITICAL"):
                svc_errors[rec["service"]] += 1
                err_code_counts[rec["error_code"]] += 1
                hour_bucket = rec["timestamp"][:13] + ":00"
                hourly_errors[hour_bucket] += 1

    csv_out.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["timestamp", "severity", "service", "component", "trace_id", "error_code", "latency_ms", "message"]
    with csv_out.open("w", encoding="utf-8", newline="") as out_fh:
        writer = csv.DictWriter(out_fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    return {
        "total_parsed": len(records),
        "malformed": malformed,
        "severity_counts": dict(sev_counts),
        "errors_by_service": dict(svc_errors.most_common()),
        "errors_by_code": dict(err_code_counts.most_common()),
        "hourly_errors": dict(sorted(hourly_errors.items())),
    }


def main() -> None:
    raw_path = Path("AIOps_Assignment/data/raw_unipulse.log")
    csv_path = Path("AIOps_Assignment/data/parsed_logs.csv")
    generated = generate_raw_logs(raw_path)
    stats = parse_logs(raw_path, csv_path)

    print(f"Generated {generated} log lines -> {raw_path}")
    print(f"Parsed {stats['total_parsed']} records (malformed={stats['malformed']}) -> {csv_path}")
    print("\nSeverity Distribution:")
    for k, v in stats["severity_counts"].items():
        print(f"  {k:<10}: {v}")
    print("\nErrors & Criticals by Error Code:")
    for k, v in stats["errors_by_code"].items():
        print(f"  {k:<26}: {v}")
    print("\nHourly Error/Critical Window:")
    for k, v in stats["hourly_errors"].items():
        print(f"  {k} -> {v} events")


if __name__ == "__main__":
    main()
