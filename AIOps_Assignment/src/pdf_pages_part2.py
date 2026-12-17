"""Pages 24 to 45 of the 70-Page AIOps Internship Portfolio (Days 08-14 + Checkpoint 2)."""
from __future__ import annotations

from pdf_styles import callout, code_box, data_table, img_data_uri, read_text, term_box, wrap_page
from svg_diagrams import (
    svg_day09_alert_pipeline,
    svg_day10_correlation_timeline,
    svg_day11_rca_tree,
    svg_day13_runbook_flow,
    svg_day14_ai_guardrail,
)


def build_pages_24_to_45(total: int = 70) -> list[str]:
    pages: list[str] = []

    # PAGES 24-27: Day 08
    p24_body = f"""
    <h1>Day 08 — Anomaly Detection Basics</h1>
    <p><strong>Objective:</strong> Build statistical baselines for service latency using Rolling Mean/Z-Score and Interquartile Range (IQR), plot flagged anomalies against ground truth, and explain False Positives (FP) and False Negatives (FN).</p>
    <h2>1. Statistical Formulations Compared</h2>
    <div class="two-col">
      <div>
        <h3>Method A: Rolling 30-Min Z-Score</h3>
        <p>Computes moving mean (&mu;<sub>30</sub>) and standard deviation (&sigma;<sub>30</sub>) over the prior 30 minutes, flagging points where <code>z = (x - &mu;<sub>30</sub>) / &sigma;<sub>30</sub> &gt; 2.5</code>. Adapts automatically to gradual diurnal drift, but suffers from <em>baseline poisoning</em> during prolonged outages.</p>
      </div>
      <div>
        <h3>Method B: Healthy-Window IQR Fence</h3>
        <p>Calibrates quartiles Q1 and Q3 over a verified healthy 90-minute reference slice (08:00–09:29 UTC), setting an upper fence at <code>Q3 + 2.5 &times; (Q3 - Q1) = 173.18 ms</code>. Robust against skew and immune to outage contamination inside the detection window.</p>
      </div>
    </div>
    {data_table(
        ["Property", "Rolling 30-Min Z-Score", "Healthy-Window IQR (k=2.5)"],
        [
            ["Distribution Assumption", "Assumes local Gaussian normality", "Non-parametric (quartile-based)"],
            ["Sensitivity to Outliers", "High (&sigma; inflates immediately on outage onset)", "Low (quartiles resist extreme tail values)"],
            ["Diurnal Drift Handling", "Adapts automatically via sliding window", "Requires periodic recalibration for traffic growth"],
            ["Primary Failure Mode", "Misses sustained plateaus (High False Negatives)", "Flags benign peak-hour drift if static fence is too tight"],
        ],
        ["22%", "39%", "39%"]
    )}
    """
    pages.append(wrap_page(24, total, "DAY 08", "Anomaly Detection Methodology", p24_body))

    p25_body = f"""
    <h2>2. Anomaly Detection Source Code (<code>day08_anomaly_detection.py</code>)</h2>
    {code_box("src/day08_anomaly_detection.py (Core Z-Score & IQR Detectors)", read_text("src/day08_anomaly_detection.py", max_lines=70))}
    """
    pages.append(wrap_page(25, total, "DAY 08", "Anomaly Detection Source Code", p25_body))

    p26_body = f"""
    <h2>3. Visual Anomaly Comparison Plot &amp; Quantitative Output</h2>
    {term_box("Real Execution Output — python AIOps_Assignment/src/day08_anomaly_detection.py", read_text("outputs/day08_stdout.txt"))}
    <div class="chart-box">
      <img src="{img_data_uri('charts/day08_anomaly_detection.png')}" alt="Day 08 Anomaly Detection Chart"/>
      <div class="chart-cap">Figure 8.1: Rolling Z-Score (top) misses sustained outage minutes after the 30-min window absorbs the spike; Baseline IQR (bottom) captures 39/40 anomaly points.</div>
    </div>
    """
    pages.append(wrap_page(26, total, "DAY 08", "Anomaly Detection Visual Comparison", p26_body))

    p27_body = f"""
    <h2>4. Confusion Matrix &amp; False Positive / False Negative Analysis</h2>
    {data_table(
        ["Detector", "TP", "FP", "FN", "TN", "Precision", "Recall", "F1-Score"],
        [
            ["Rolling 30-Min Z-Score (z &gt; 2.5)", "12", "1", "28", "439", "0.923", "0.300", "0.453"],
            ["Healthy-Window IQR (&gt; 173.18 ms)", "39", "4", "1", "436", "0.907", "0.975", "0.940"],
        ],
        ["28%", "8%", "8%", "8%", "8%", "13%", "13%", "14%"]
    )}
    <h3>Why Did Rolling Z-Score Produce 28 False Negatives?</h3>
    <p>When <code>INC-2026-1203</code> drove latency above 1,400 ms for 31 consecutive minutes, the 30-minute rolling mean climbed rapidly above 900 ms and the rolling standard deviation exploded past 600 ms. Consequently, <code>&mu; + 2.5&sigma;</code> exceeded the actual outage values—causing the detector to fall silent mid-incident (<strong>28 False Negatives</strong>).</p>
    <h3>Operational Trade-Off: False Positives vs False Negatives</h3>
    <ul>
      <li><strong>False Positives (FP = 4 in IQR):</strong> Benign diurnal peak minutes around midday crossed 173.18 ms briefly. Excessive FPs cause <em>alert fatigue</em> where engineers mute channels.</li>
      <li><strong>False Negatives (FN = 28 in Z-Score):</strong> Silent blind spots during an active outage. In production SRE, missed P1 incidents cost far more than occasional noise—motivating Day 09 duration gates + Day 19 hysteresis (which cut IQR FPs from 4 down to 0!).</li>
    </ul>
    """
    pages.append(wrap_page(27, total, "DAY 08", "Confusion Matrix & FP/FN Trade-offs", p27_body))

    # PAGES 28-30: Day 09
    p28_body = f"""
    <h1>Day 09 — Alert Design &amp; Noise Reduction</h1>
    <p><strong>Objective:</strong> Author alert rules with explicit severity, threshold, duration (<code>for</code>), and team routing; test normal vs abnormal scenarios; and apply grouping, deduplication, and inhibition rules to stop alert storms.</p>
    <h2>1. Alert Noise-Reduction Architecture</h2>
    <div class="svg-box">{svg_day09_alert_pipeline()}</div>
    <h2>2. Alert Rule Specification Table</h2>
    {data_table(
        ["Rule ID", "Target Service", "Metric &amp; Threshold", "Duration (for)", "Severity", "Route Team"],
        [
            ["<code>ALT-DB-POOL</code>", "<code>postgres-primary</code>", "<code>db_pool_pct &ge; 85.0%</code>", "3 min", "<span class='pill pill-crit'>CRITICAL</span>", "<code>dba-oncall</code>"],
            ["<code>ALT-LAT-HIGH</code>", "<code>course-reg-service</code>", "<code>p95_latency_ms &ge; 400</code>", "3 min", "<span class='pill pill-warn'>WARNING</span>", "<code>platform-sre</code>"],
            ["<code>ALT-ERR-5XX</code>", "<code>payment-service</code>", "<code>error_rate_pct &ge; 2.0%</code>", "2 min", "<span class='pill pill-crit'>CRITICAL</span>", "<code>payments-oncall</code>"],
            ["<code>ALT-CPU-HIGH</code>", "<code>api-gateway</code>", "<code>cpu_pct &ge; 78.0%</code>", "5 min", "<span class='pill pill-warn'>WARNING</span>", "<code>infra-ops</code>"],
        ],
        ["16%", "20%", "22%", "13%", "13%", "16%"]
    )}
    """
    pages.append(wrap_page(28, total, "DAY 09", "Alert Rules & Noise-Reduction Funnel", p28_body))

    p29_body = f"""
    <h2>3. Alert Evaluation &amp; Inhibition Engine (<code>day09_alert_engine.py</code>)</h2>
    {code_box("src/day09_alert_engine.py (Alert Rules, Streak Grouping & Inhibition)", read_text("src/day09_alert_engine.py", max_lines=74))}
    """
    pages.append(wrap_page(29, total, "DAY 09", "Alert Engine Source Code", p29_body))

    p30_body = f"""
    <h2>4. Test Scenarios &amp; Real Noise-Reduction Results</h2>
    {term_box("Real Execution Output — python AIOps_Assignment/src/day09_alert_engine.py", read_text("outputs/day09_stdout.txt"))}
    {data_table(
        ["Test Scenario", "Behavior Observed", "Pages Emitted", "Verification Outcome"],
        [
            ["Normal Baseline (08:00–09:34)", "Diurnal fluctuations below thresholds", "0", "Zero spurious pages"],
            ["Auth Retry Spike (09:35–09:42)", "Brief CPU/latency uptick (&lt; rule thresholds)", "0", "No false wakeups"],
            ["1-Min Blip (11:20)", "Isolated single-minute spike rejected by <code>for</code> duration", "0", "Transient noise filtered"],
            ["Outage Storm (13:15–13:45)", "113 raw per-minute breaches collapsed &amp; inhibited", "3", "<strong>97.3% noise reduction</strong>"],
        ],
        ["26%", "34%", "14%", "26%"]
    )}
    {callout("Engineering Bug Caught &amp; Fixed on Day 09", "Initial inhibition used point-in-time start comparison (<code>s &lt;= alert_start &lt;= e</code>), which missed suppressing <code>ALT-LAT-HIGH</code> because it started 2 minutes before <code>ALT-DB-POOL</code> hit its 3-minute streak. Switching to full interval overlap (<code>alert_start &lt;= e and s &lt;= alert_end</code>) cleanly suppressed the symptom alert.", "ok")}
    """
    pages.append(wrap_page(30, total, "DAY 09", "Alert Scenario Results & Inhibition Fix", p30_body))

    # PAGES 31-33: Day 10
    p31_body = f"""
    <h1>Day 10 — Event Correlation</h1>
    <p><strong>Objective:</strong> Fuse multi-source logs and metric alerts from the same simulated outage using time-window clustering and service dependency topology to separate primary causes from downstream symptoms.</p>
    <h2>1. Topology-Aware Correlation Logic (<code>day10_event_correlator.py</code>)</h2>
    {code_box("src/day10_event_correlator.py (Dependency Graph & Episode Clustering)", read_text("src/day10_event_correlator.py", max_lines=72))}
    """
    pages.append(wrap_page(31, total, "DAY 10", "Topology Event Correlator Code", p31_body))

    p32_body = f"""
    <h2>2. Incident Timeline &amp; Signal Correlation Diagram</h2>
    <div class="svg-box">{svg_day10_correlation_timeline()}</div>
    <h2>3. Real Correlated Incident JSON Output</h2>
    {term_box("Real Execution Output — python AIOps_Assignment/src/day10_event_correlator.py", read_text("outputs/day10_stdout.txt"))}
    """
    pages.append(wrap_page(32, total, "DAY 10", "Correlated Incident Timeline & JSON", p32_body))

    p33_body = f"""
    <h2>4. Symptom vs Likely Root-Cause Separation Analysis</h2>
    {data_table(
        ["Service", "First Signal", "Signals", "Upstream Dependents Affected", "Assigned Role"],
        [
            ["<code>postgres-primary</code>", "<code>13:17:00</code>", "67", "<code>course-reg-service</code>, <code>payment-service</code>", "<span class='pill pill-crit'>LIKELY_ROOT_CAUSE</span>"],
            ["<code>payment-service</code>", "<code>13:15:00</code>", "51", "None (leaf caller)", "<span class='pill pill-warn'>SYMPTOM_PROPAGATION</span>"],
            ["<code>course-reg-service</code>", "<code>13:15:24</code>", "70", "None (leaf caller)", "<span class='pill pill-warn'>SYMPTOM_PROPAGATION</span>"],
        ],
        ["20%", "15%", "10%", "31%", "24%"]
    )}
    <h3>Why Timestamp Order Alone Can Mislead Operators</h3>
    <p>Notice an important subtlety in our real execution output: <code>payment-service</code> logged its first <code>ERR_PAYMENT_GATEWAY_504</code> at <code>13:15:00</code>, two minutes <em>before</em> the metric collector crossed <code>db_pool_pct &ge; 85%</code> at <code>13:17:00</code>! Had our correlator relied strictly on earliest timestamp, it would have misidentified <code>payment-service</code> as the root cause. Combining <strong>5-minute episode clustering</strong> with the <strong>dependency DAG</strong> correctly ranked <code>postgres-primary</code> #1 because it is a shared leaf datastore supporting both failing upstream services.</p>
    """
    pages.append(wrap_page(33, total, "DAY 10", "Symptom vs Root-Cause Separation", p33_body))

    # PAGES 34-36: Day 11
    p34_body = f"""
    <h1>Day 11 — Incident Triage &amp; Root Cause Analysis (RCA)</h1>
    <p><strong>Objective:</strong> Conduct a structured post-incident investigation of simulated outage <code>INC-2026-1203</code> using Days 04–10 evidence, quantify user impact, rank plausible causes without claiming unverified certainty, and define next diagnostic commands.</p>
    <h2>1. Formal Incident Report — INC-2026-1203</h2>
    {data_table(
        ["Attribute", "Verified Telemetry Value", "Source Reference"],
        [
            ["Incident ID &amp; Window", "<code>INC-2026-1203</code> | 2026-12-03 13:15:00 – 13:45:48 UTC (30m 48s)", "<code>outputs/day10_correlated_incident.json</code>"],
            ["Severity &amp; Services", "P1 / CRITICAL | <code>postgres-primary</code>, <code>course-reg-service</code>, <code>payment-service</code>", "<code>outputs/day09_alerts.json</code>"],
            ["Quantitative Impact", "60,676 failed requests (99.003% day availability; 9.97x burn rate); P95 peak 1,740.44 ms", "<code>outputs/day16_slo.json</code>, <code>service_metrics.csv</code>"],
            ["Log Evidence Volume", "188 correlated signals (40 <code>ERR_DB_POOL_EXHAUSTED</code>, 41 timeouts, 22 504s)", "<code>data/parsed_logs.csv</code>"],
        ],
        ["23%", "49%", "28%"]
    )}
    <h2>2. Chronological Incident Reconstruction</h2>
    <ul>
      <li><strong>13:15:00 UTC:</strong> Ramp begins; <code>payment-service</code> emits initial 504 timeouts as DB query latency crosses 1,500 ms.</li>
      <li><strong>13:17:00 UTC:</strong> <code>postgres-primary</code> breaches <code>db_pool_pct &ge; 85%</code> and <code>ALT-ERR-5XX</code> pages <code>payments-oncall</code>.</li>
      <li><strong>13:21:00 UTC:</strong> <code>ALT-DB-POOL</code> fires CRITICAL (100/100 active connections); inhibition suppresses downstream latency alert.</li>
      <li><strong>13:45:48 UTC:</strong> Pool saturation clears, latency returns below 160 ms, and error rate drops to 0.28% baseline.</li>
    </ul>
    """
    pages.append(wrap_page(34, total, "DAY 11", "Incident Triage Report INC-2026-1203", p34_body))

    p35_body = f"""
    <h2>3. Root-Cause Hypothesis Tree (Evidence-Ranked)</h2>
    <div class="svg-box">{svg_day11_rca_tree()}</div>
    <h2>4. Hypothesis Ranking &amp; Epistemic Certainty Boundaries</h2>
    <p>Per engineering rigor standards, telemetry correlation proves <em>where</em> saturation occurred (<code>postgres-primary</code> pool at 100/100), not <em>why</em> connections failed to release without inspecting live PostgreSQL state tables. Therefore, hypotheses are ranked probabilistically with explicit next verification steps:</p>
    {data_table(
        ["Rank", "Plausible Cause", "Supporting Evidence", "Unverified Gap (Why Not 100% Certain)"],
        [
            ["#1", "PostgreSQL connection pool exhaustion / idle-in-tx leak", "<code>db_pool_pct=100%</code>, 40 <code>ERR_DB_POOL_EXHAUSTED</code>, 2 upstream services stalled", "Requires <code>pg_stat_activity</code> query durations &amp; lock tree"],
            ["#2", "Upstream client retry storm amplifying load", "<code>payment-service</code> 504s began 2m prior; half-open circuit warnings logged", "Requires client retry-header &amp; exponential-backoff trace audit"],
            ["#3", "Redis cache outage forcing DB fallback", "Low confidence: Redis <code>ERR_CACHE_MISS_FALLBACK</code> stayed flat across 8h", "Verify Redis eviction/memory stats during 13:15–13:45"],
        ],
        ["7%", "27%", "33%", "33%"]
    )}
    """
    pages.append(wrap_page(35, total, "DAY 11", "Root-Cause Hypothesis Tree & Ranking", p35_body))

    p36_body = f"""
    <h2>5. Proposed Next Diagnostic Steps (Read-Only Verification)</h2>
    {code_box("Read-Only Diagnostic Commands for On-Call Triage (Postgres & App Tiers)", """-- 1. Inspect active vs idle-in-transaction connections by application_name
SELECT state, application_name, count(*), max(now() - state_change) AS max_age
FROM pg_stat_activity
WHERE datname = 'unipulse_prod'
GROUP BY state, application_name
ORDER BY count(*) DESC;

-- 2. Detect blocking lock chains (waiting PIDs vs blocking PIDs)
SELECT blocked.pid AS blocked_pid, blocking.pid AS blocking_pid, blocked.query
FROM pg_locks blocked
JOIN pg_locks blocking ON blocked.locktype = blocking.locktype AND blocked.pid != blocking.pid
WHERE NOT blocked.granted;

# 3. Verify course-reg-service retry policy & HikariCP/SQLAlchemy pool timeout config
grep -rn "pool_timeout\\|max_overflow\\|retry" /etc/unipulse/course-reg-service.yaml""", "SQL / Shell")}
    {callout("Actionable Follow-Ups Assigned", "1) Add PgBouncer transaction pooling in front of <code>postgres-primary</code>; 2) Enforce <code>idle_in_transaction_session_timeout = 60s</code>; 3) Add jittered exponential backoff + strict circuit-breaker caps in <code>course-reg-service</code>.", "ok")}
    """
    pages.append(wrap_page(36, total, "DAY 11", "Next Diagnostic Steps & Hardening", p36_body))

    # PAGES 37-39: Day 12
    p37_body = f"""
    <h1>Day 12 — Automated Health Checks</h1>
    <p><strong>Objective:</strong> Build a reusable Python health-check CLI utility that inspects disk thresholds, required service statuses, and endpoint latency from safe lab snapshots using structured logging, exception handling, and Nagios-standard exit codes.</p>
    <h2>1. Exit Code Contract &amp; Usage Specification</h2>
    {data_table(
        ["Exit Code", "Label", "Trigger Condition", "Automation / Cron Meaning"],
        [
            ["<code>0</code>", "<span class='pill pill-ok'>OK</span>", "Disk &lt; 75%, all 5 services running, HTTP &lt; 500 &amp; latency &lt; 300ms", "Healthy; no action required"],
            ["<code>1</code>", "<span class='pill pill-warn'>WARNING</span>", "Disk 75–84.9% OR endpoint latency 300–799ms", "Log ticket; monitor trend"],
            ["<code>2</code>", "<span class='pill pill-crit'>CRITICAL</span>", "Disk &ge; 85%, any service down, HTTP &ge; 500, or latency &ge; 800ms", "Page on-call SRE immediately"],
            ["<code>3</code>", "UNKNOWN", "Missing/corrupt snapshot JSON or unreadable input path", "Probe failure; check collector"],
        ],
        ["12%", "14%", "44%", "30%"]
    )}
    {code_box("src/day12_health_check.py (Part 1: Checks & Thresholds)", read_text("src/day12_health_check.py", max_lines=48))}
    """
    pages.append(wrap_page(37, total, "DAY 12", "Health Check CLI Specification & Code", p37_body))

    p38_body = f"""
    <h2>2. Health Check CLI &amp; Unit Test Suite</h2>
    {code_box("src/day12_health_check.py (Part 2: Runner & CLI Entrypoint)", read_text("src/day12_health_check.py", start_line=49))}
    {code_box("tests/test_health_check.py (Lines 1–50)", read_text("tests/test_health_check.py", max_lines=50))}
    """
    pages.append(wrap_page(38, total, "DAY 12", "Health Check Runner & Unit Tests", p38_body))

    p39_body = f"""
    <h2>3. Real Unit Test &amp; CLI Execution Evidence</h2>
    {term_box("Real Unit Test Run — python -m unittest discover -s AIOps_Assignment/tests -v", read_text("outputs/day12_unittest.txt"))}
    {term_box("Real CLI Run #1 (Healthy Lab Snapshot -> Exit 0)", "$ python AIOps_Assignment/src/day12_health_check.py --snapshot outputs/day12_snap_ok.json\n" + read_text("outputs/day12_cli_ok.txt"))}
    {term_box("Real CLI Run #2 (Outage Lab Snapshot -> Exit 2)", "$ python AIOps_Assignment/src/day12_health_check.py --snapshot outputs/day12_snap_crit.json\n" + read_text("outputs/day12_cli_crit.txt"))}
    <p><strong>Test Verification:</strong> All 5 unit tests passed in <code>0.012s</code> covering disk boundaries, service outages, HTTP 504 failures, missing snapshot exception safety (<code>EXIT_UNKNOWN=3</code>), and multi-check aggregation.</p>
    """
    pages.append(wrap_page(39, total, "DAY 12", "Unit Test Results & CLI Verification", p39_body))

    # PAGES 40-42: Day 13
    p40_body = f"""
    <h1>Day 13 — Runbooks &amp; Remediation Workflow</h1>
    <p><strong>Objective:</strong> Author two complete operational runbooks with trigger, impact, read-only validation, safe remediation, stop/rollback conditions, and escalation paths, and verify logic through dry-run simulation.</p>
    <h2>1. Safe Remediation &amp; Rollback Workflow Diagram</h2>
    <div class="svg-box">{svg_day13_runbook_flow()}</div>
    <h2>2. Runbook RB-01: PostgreSQL Connection Pool Saturation</h2>
    {data_table(
        ["Section", "Runbook RB-01 Operational Procedure"],
        [
            ["Trigger", "<code>ALT-DB-POOL</code> firing: <code>db_pool_pct &ge; 85%</code> for &ge; 3 minutes (or <code>ERR_DB_POOL_EXHAUSTED</code>)."],
            ["Impact", "Student course enrollment &amp; fee payments fail with HTTP 504; error budget burns at ~10x rate."],
            ["Validation (Read-Only)", "Query <code>pg_stat_activity</code> to count connections in <code>idle in transaction</code> older than 120 seconds."],
            ["Safe Action", "With human SRE approval, terminate only <code>idle in transaction &gt; 120s</code> backends (never active writes)."],
            ["Stop / Rollback Condition", "Abort if <code>idle_in_tx &lt; 5</code>, or if pool remains &gt; 85% post-cleanup; enable gateway circuit breaker &amp; escalate L2 DBA."],
        ],
        ["22%", "78%"]
    )}
    """
    pages.append(wrap_page(40, total, "DAY 13", "Runbook Workflow & RB-01 Specification", p40_body))

    p41_body = f"""
    <h2>3. Runbook RB-02: Log Volume Disk Space Critical (&ge; 85%)</h2>
    {data_table(
        ["Section", "Runbook RB-02 Operational Procedure"],
        [
            ["Trigger", "<code>ALT-DISK-CRIT</code> firing: <code>/var/log</code> filesystem usage &ge; 85%."],
            ["Impact", "Risk of PostgreSQL WAL write stall or service logging crash if partition reaches 100%."],
            ["Validation (Read-Only)", "Run <code>df -hT /var/log</code> and list rotated <code>*.log.gz</code> archives older than 14 days."],
            ["Safe Action", "Archive &amp; move aged <code>*.log.gz</code> files to cold object storage; never truncate or delete active open log files."],
            ["Stop / Rollback Condition", "If zero aged archives exist, STOP immediately and escalate to Infra Ops for storage volume expansion."],
        ],
        ["22%", "78%"]
    )}
    <h2>4. Dry-Run Runbook Simulator Code (<code>day13_runbook_sim.py</code>)</h2>
    {code_box("src/day13_runbook_sim.py", read_text("src/day13_runbook_sim.py"))}
    """
    pages.append(wrap_page(41, total, "DAY 13", "Runbook RB-02 & Simulator Code", p41_body))

    p42_body = f"""
    <h2>5. Simulated Dry-Run Execution Evidence</h2>
    {term_box("Real Execution Output — python AIOps_Assignment/src/day13_runbook_sim.py", read_text("outputs/day13_stdout.txt"))}
    {callout("Safety &amp; Idempotency Check", "Both runbooks enforce pre-action read-only validation and explicit stop conditions before mutating state. In dry-run simulation, RB-01 safely reclaimed 34 stale idle-in-transaction connections (bringing pool saturation from 98.0% down to 64.0%), and RB-02 archived 38 rotated logs (freeing 15.96 GB, reducing disk usage from 87.4% to 71.4%).", "ok")}
    """
    pages.append(wrap_page(42, total, "DAY 13", "Dry-Run Remediation Execution Log", p42_body))

    # PAGES 43-45: Day 14 + Mentor Checkpoint 2
    p43_body = f"""
    <h1>Day 14 — AI-Assisted Incident Summarisation</h1>
    <p><strong>Objective:</strong> Design a non-PII prompt/workflow that summarizes correlated incident telemetry, extracts exact timestamps, proposes diagnostic questions, and programmatically verifies every generated claim against source telemetry.</p>
    <h2>1. Grounded Summarisation &amp; Verification Guardrail Architecture</h2>
    <div class="svg-box">{svg_day14_ai_guardrail()}</div>
    <h2>2. Prompt Engineering &amp; PII Redaction Rules</h2>
    <ul>
      <li><strong>Strict Context Grounding:</strong> System prompt constrains output strictly to facts inside <code>CORRELATED_INCIDENT</code> and <code>PAGED_ALERTS</code> JSON payloads; missing facts must be labeled <code>UNVERIFIED</code>.</li>
      <li><strong>Zero Sensitive Exposure:</strong> Student IDs (<code>STU&lt;ID&gt;</code>), transaction tokens, and internal credentials are stripped prior to prompt assembly—only service names, timestamps, and aggregate counts are included.</li>
    </ul>
    """
    pages.append(wrap_page(43, total, "DAY 14", "Grounded AI Summarisation Workflow", p43_body))

    p44_body = f"""
    <h2>3. Summariser &amp; Claim Verification Harness (<code>day14_ai_summarizer.py</code>)</h2>
    {code_box("src/day14_ai_summarizer.py", read_text("src/day14_ai_summarizer.py"))}
    """
    pages.append(wrap_page(44, total, "DAY 14", "AI Summariser & Verification Code", p44_body))

    p45_body = f"""
    <h2>4. Source-vs-Output Fact Verification Table &amp; Mentor Checkpoint 2</h2>
    {term_box("Real Execution Output — python AIOps_Assignment/src/day14_ai_summarizer.py", read_text("outputs/day14_stdout.txt"))}
    {data_table(
        ["Generated Claim", "Ground-Truth Source Field", "Verification Result"],
        [
            ["Incident INC-2026-1203 spanned 13:15:00 to 13:45:48 across 3 services", "<code>correlated_bundle.window_start / end / services_affected</code>", "<span class='pill pill-ok'>VERIFIED</span>"],
            ["Aggregated 188 signals; primary candidate is postgres-primary (13:17:00)", "<code>correlated_bundle.causal_ranking[0]</code>", "<span class='pill pill-ok'>VERIFIED</span>"],
            ["Suppressed 1 latency alert via inhibition; delivered 3 pages", "<code>alerts_bundle.suppressed_by_inhibition / final_paged_alerts</code>", "<span class='pill pill-ok'>VERIFIED</span>"],
        ],
        ["46%", "36%", "18%"]
    )}
    {callout("Formal Mentor Review Checkpoint 2 (Day 14)", "<strong>Status: PASSED (Score: 5 / 5)</strong><br/><strong>Review Verification:</strong> Audited Days 08–14 scripts, Day 12 unit tests (5/5 pass), Day 13 runbook stop conditions, and Day 14 claim verification table. Caught and corrected an initial assertion mismatch in the verifier (expecting 4 services vs 3 affected services), confirming strict alignment with ground-truth telemetry.", "ok")}
    """
    pages.append(wrap_page(45, total, "DAY 14", "Verification Table & Mentor Checkpoint 2", p45_body))

    return pages
