"""Pages 1 to 23 of the 70-Page AIOps Internship Portfolio (Front Matter + Days 01-07)."""
from __future__ import annotations

from pdf_styles import callout, code_box, data_table, esc, img_data_uri, kpi_grid, read_text, term_box, wrap_page
from svg_diagrams import svg_day01_architecture, svg_day05_signal_hierarchy


def build_pages_1_to_23(total: int = 70) -> list[str]:
    pages: list[str] = []

    # PAGE 1: Cover Page
    pages.append(f"""
<section class="page cover" data-page="1">
  <div>
    <div style="display:flex;justify-content:space-between;font-size:9pt;color:#93c5fd;font-weight:600;">
      <span>DOMAIN INTERNSHIP TECHNICAL PORTFOLIO</span>
      <span>NOVEMBER – DECEMBER 2026</span>
    </div>
    <div class="cover-top">
      <div class="cover-kicker">Artificial Intelligence for IT Operations (AIOps)</div>
      <div class="cover-title">21-Day AIOps Internship:<br/>End-to-End Prototype, Evidence &amp; Capstone Portfolio</div>
      <div class="cover-sub">A reproducible, code-verified observability, statistical anomaly detection, event correlation, runbook automation, and reliability engineering portfolio built on the simulated <strong>UniPulse Campus Portal</strong> architecture.</div>
    </div>
    <div class="cover-card">
      <div class="cover-grid">
        <div><div class="cover-lbl">Program Track</div><div class="cover-val">AIOps — 21-Day Domain Internship</div></div>
        <div><div class="cover-lbl">Target Sample Service</div><div class="cover-val">UniPulse Campus Portal (4-Tier Microservices)</div></div>
        <div><div class="cover-lbl">Working Period</div><div class="cover-val">2026-11-18 to 2026-12-16 (21 Working Days)</div></div>
        <div><div class="cover-lbl">Focused Effort Logged</div><div class="cover-val">116.5 Hours (Avg 5.55 hrs/day; All &ge; 5.0h)</div></div>
        <div><div class="cover-lbl">Capstone Prototype</div><div class="cover-val">UniPulse AIOps Lite v1.0 (Python 3.13)</div></div>
        <div><div class="cover-lbl">Companion Workbook</div><div class="cover-val">AIOps_21Day_Internship_Tracker.xlsx (Separate)</div></div>
      </div>
    </div>
    <div class="cover-card" style="margin-top:4mm;">
      <div class="cover-lbl" style="margin-bottom:6px;">Portfolio Verification Standard</div>
      <p style="font-size:9pt;color:#e2e8f0;text-align:left;margin:0;">Every script, metric dataset, log parser, correlation output, unit test suite, capacity model, and chart inside this 70-page report was executed in a safe local Python 3.13 lab environment using deterministic simulated datasets. No production infrastructure was accessed, modified, or scanned.</p>
    </div>
  </div>
  <div class="cover-ftr">
    <span>Verified Reproducible Bundle &bull; 16 Python Modules &bull; 16 Diagrams/Charts</span>
    <span>Page 1 of {total}</span>
  </div>
</section>
""")

    # PAGE 2: Executive Summary & Quantitative Results
    p2_body = f"""
    <h1>Executive Summary &amp; Internship Program Overview</h1>
    <p>Modern IT operations teams face severe telemetry overload across metrics, structured/unstructured logs, distributed traces, and discrete infrastructure events. During peak campus registration periods, a single downstream bottleneck in a shared PostgreSQL connection pool triggers cascading timeouts, gateway 504 errors, and redundant threshold alerts—obscuring the root cause and inflating Mean Time to Detect (MTTD) and Mean Time to Resolve (MTTR).</p>
    <p>Over <strong>21 working days</strong> (minimum 5.0 focused hours per day; <strong>116.5 total hours</strong> logged in the companion Excel tracker), this internship progressed systematically from Linux operations and Python automation to building <strong>UniPulse AIOps Lite v1.0</strong>—an end-to-end, reproducible AIOps pipeline.</p>
    {kpi_grid([
        ("2,400", "Logs Parsed", "100% parse rate, 0 malformed"),
        ("97.3%", "Alert Noise Cut", "113 raw -> 3 paged alerts"),
        ("0.987", "Pipeline F1 Score", "Precision 1.00 / Recall 0.975"),
        ("17.54 ms", "Pipeline Runtime", "480 metrics + 2,400 logs")
    ])}
    <h2>Weekly Program Progression &amp; Milestones</h2>
    {data_table(
        ["Phase", "Days", "Core Engineering Focus", "Key Verified Output"],
        [
            ["Week 1: Foundations &amp; Telemetry", "Days 01–07", "AIOps map, Linux CLI, Python health scripts, regex log parsing, metric dictionary, 6-panel dashboard, log template clustering", "2,400 parsed logs, 480-min metric CSV, 6-panel dashboard PNG, Checkpoint 1"],
            ["Week 2: Detection, Correlation &amp; Ops", "Days 08–14", "Rolling Z-Score vs IQR anomaly detection, alert deduplication/inhibition, event correlation, RCA tree, CLI health utility, runbooks, grounded AI summary", "F1=0.940 IQR detector, 188-signal correlated episode, 5/5 unit tests, Checkpoint 2"],
            ["Week 3: Reliability, Governance &amp; Capstone", "Days 15–21", "90-day capacity OLS forecast, 99.9% SLO error budget, HITL governance risk register, integrated pipeline, 4-scenario benchmark, capstone &amp; presentation", "Day 110 capacity warn, 37.35% SLO budget left, v2 F1=0.987, Checkpoint 3"],
        ],
        ["22%", "12%", "38%", "28%"]
    )}
    {callout("Scope &amp; Lab Safety Compliance", "All telemetry datasets, log streams, and outage simulations (Incident <code>INC-2026-1203</code>) run exclusively inside an isolated local workspace (<code>AIOps_Assignment/</code>). Automated remediation actions are strictly dry-run simulated and gated behind human approval policies defined on Day 17.", "ok")}
    """
    pages.append(wrap_page(2, total, "FRONT MATTER", "Executive Summary & Program Metrics", p2_body))

    # PAGE 3: Table of Contents
    toc_rows = [
        ["Pages 1–3", "Front Matter", "Cover Page, Executive Summary, KPIs &amp; Complete Table of Contents"],
        ["Pages 4–5", "Day 01", "AIOps Foundations, Telemetry Pillars &amp; UniPulse Architecture Map (SVG)"],
        ["Pages 6–8", "Day 02", "Linux &amp; Command-Line Operations, Host Telemetry Probe &amp; Baseline Report"],
        ["Pages 9–11", "Day 03", "Python Operations Automation: CSV Checker, Code &amp; Timestamped Report"],
        ["Pages 12–14", "Day 04", "Log Collection &amp; Regex Parsing: 2,400-Line Dataset &amp; Error Aggregations"],
        ["Pages 15–17", "Day 05", "Metrics, Events &amp; Service Health: Signal Hierarchy (SVG) &amp; Metric Dictionary"],
        ["Pages 18–20", "Day 06", "Monitoring Dashboard: Matplotlib Script, 6-Panel Chart &amp; Interpretation"],
        ["Pages 21–23", "Day 07", "Log Analysis, Template Clustering Chart &amp; Mentor Checkpoint 1 Review"],
        ["Pages 24–27", "Day 08", "Anomaly Detection: Rolling Z-Score vs IQR, Chart &amp; FP/FN Confusion Matrix"],
        ["Pages 28–30", "Day 09", "Alert Design &amp; Noise Reduction Funnel (SVG), Engine Code &amp; 97.3% Reduction"],
        ["Pages 31–33", "Day 10", "Topology Event Correlation Engine, Timeline Diagram (SVG) &amp; JSON Output"],
        ["Pages 34–36", "Day 11", "Incident Triage &amp; RCA: INC-2026-1203 Report &amp; Hypothesis Tree (SVG)"],
        ["Pages 37–39", "Day 12", "Automated Health Check CLI (Exit 0–3), Unit Test Suite (5/5) &amp; CLI Runs"],
        ["Pages 40–42", "Day 13", "Runbooks RB-01 &amp; RB-02, Remediation Flowchart (SVG) &amp; Dry-Run Logs"],
        ["Pages 43–45", "Day 14", "AI-Assisted Summarisation Guardrail (SVG), Verification Table &amp; Checkpoint 2"],
        ["Pages 46–48", "Day 15", "Predictive Capacity Analysis: 90-Day OLS vs 14D Forecast Chart &amp; Memo"],
        ["Pages 49–51", "Day 16", "SLOs, SLIs &amp; Error Budget Calculator + Reliability Burn-Down Dashboard"],
        ["Pages 52–54", "Day 17", "AIOps Governance, HITL Gate (SVG), Risk Register &amp; Privacy Checklist"],
        ["Pages 55–58", "Day 18", "Integrated AIOps Pipeline Architecture (SVG), Full Code &amp; Execution Log"],
        ["Pages 59–62", "Day 19", "4-Scenario Evaluation Benchmark Chart, Bug Log &amp; v1-&gt;v2 Improvements"],
        ["Pages 63–65", "Day 20", "AIOps Capstone: UniPulse AIOps Lite v1.0 Packaging, README &amp; Demo"],
        ["Pages 66–68", "Day 21", "Executive Presentation Deck, 5 Technical Decisions &amp; Mentor Checkpoint 3"],
        ["Pages 69–70", "Appendices", "Appendix A (Schemas &amp; Inventory) &amp; Appendix B (References &amp; AI Statement)"],
    ]
    p3_body = f"""
    <h1>Table of Contents &amp; Deliverable Navigation</h1>
    <p>This 70-page portfolio maps sequentially to Days 01–21 of the AIOps Internship Task Plan. The companion daily hours and scores workbook is maintained separately in <code>AIOps_21Day_Internship_Tracker.xlsx</code>.</p>
    {data_table(["Pages", "Module / Day", "Contents, Diagrams &amp; Verified Artifacts"], toc_rows, ["14%", "16%", "70%"])}
    """
    pages.append(wrap_page(3, total, "FRONT MATTER", "Table of Contents", p3_body))

    # PAGES 4-5: Day 01
    p4_body = f"""
    <h1>Day 01 — AIOps Foundations &amp; Operations Map</h1>
    <p><strong>Objective:</strong> Research how IT operations teams combine metrics, logs, traces, and events to detect abnormal behaviour, reduce alert noise, investigate incidents, and automate remediation, then define a realistic target service.</p>
    <h2>1. Concept Note: The Four Pillars of Operational Telemetry</h2>
    <p>Artificial Intelligence for IT Operations (AIOps) applies statistical modeling, pattern recognition, and topology-aware correlation to operational telemetry so SREs move from reactive firefighting to proactive triage. Unlike static threshold monitoring, AIOps fuses four complementary signal classes:</p>
    {data_table(
        ["Telemetry Pillar", "Data Shape &amp; Cadence", "Strength in Operations", "Primary Blind Spot", "UniPulse Example"],
        [
            ["Metrics", "Numeric time series (10s–60s)", "Fast aggregation, threshold &amp; trend math", "Lacks per-request failure context", "<code>db_pool_pct = 98.0%</code>"],
            ["Logs", "Timestamped text / JSON events", "Exact error codes, stack traces, IDs", "High volume &amp; noisy templates", "<code>ERR_DB_POOL_EXHAUSTED</code>"],
            ["Traces", "Distributed span DAG per request", "Pinpoints cross-service latency hops", "Sampling overhead at high RPS", "<code>gw -&gt; reg -&gt; postgres</code>"],
            ["Events", "Discrete state transitions", "Captures deploys, scaling, config shifts", "Not continuous; sparse history", "<code>CircuitBreakerHalfOpen</code>"],
        ],
        ["13%", "21%", "23%", "22%", "21%"]
    )}
    <h2>2. Target Sample Service Definition: UniPulse Campus Portal</h2>
    <p>To keep all 21 days grounded in one realistic system, we defined <strong>UniPulse Campus Portal</strong>—a simulated 4-tier university portal handling student authentication, course registration, and tuition fee payments. Peak load occurs during semester add/drop windows (250+ req/s), making database connection pool exhaustion and downstream HTTP 504 cascades our central operational reliability problem.</p>
    <ul>
      <li><strong>Edge Tier:</strong> <code>api-gateway</code> (NGINX reverse proxy, TLS termination, circuit-breaker routing).</li>
      <li><strong>Application Tier:</strong> <code>auth-service</code> (JWT validation), <code>course-reg-service</code> (seat allocation), <code>payment-service</code> (tuition checkout).</li>
      <li><strong>State &amp; Data Tier:</strong> <code>postgres-primary</code> (PostgreSQL 16 relational store, max 100 connections) and <code>redis-cache</code> (session &amp; token cache).</li>
    </ul>
    {callout("Verified Facts vs Design Assumptions (Day 01)", "<strong>Verified Practice:</strong> Industry AIOps pipelines decouple ingestion, anomaly scoring, correlation, and human-gated remediation. <strong>Lab Assumption:</strong> UniPulse traffic, 100-connection pool limit, and 4-tier dependency links are simulated safely for educational validation.", "info")}
    """
    pages.append(wrap_page(4, total, "DAY 01", "AIOps Foundations & Operations Map", p4_body))

    p5_body = f"""
    <h2>3. Service Architecture &amp; 5-Stage AIOps Data-Flow Diagram</h2>
    <p>The diagram below maps both the dependency topology of <strong>UniPulse Campus Portal</strong> (top) and the five-stage AIOps data-flow pipeline (bottom) implemented incrementally across Days 03 through 20.</p>
    <div class="svg-box">{svg_day01_architecture()}</div>
    <h2>4. End-to-End Stage Responsibilities</h2>
    {data_table(
        ["Stage", "Input Signal", "Core Transformation", "Output Artifact", "Internship Days"],
        [
            ["1. Data Collection", "Raw app logs, host CSVs, 1-min gauges", "Regex extraction, schema validation, UTC normalization", "<code>parsed_logs.csv</code>, <code>service_metrics.csv</code>", "Days 02–05"],
            ["2. Anomaly Detection", "Normalized time series &amp; templates", "Rolling Z-Score, healthy-baseline IQR, log clustering", "Flagged anomaly windows &amp; template counts", "Days 07–08"],
            ["3. Alert &amp; Denoise", "Per-minute threshold breaches", "Duration streaks (<code>for: 3m</code>), dedup, inhibition rules", "Routed actionable alert payloads", "Day 09"],
            ["4. Correlate &amp; RCA", "Multi-service logs + metric alerts", "Time-window clustering + dependency graph ranking", "Correlated incident bundle &amp; RCA tree", "Days 10–11, 14"],
            ["5. Remediate &amp; Govern", "Incident bundle &amp; runbook triggers", "Read-only validation, dry-run actions, HITL approval", "Executed runbook log &amp; audit trail", "Days 12–13, 17"],
        ],
        ["16%", "20%", "29%", "23%", "12%"]
    )}
    <p><strong>Day 01 Reflection:</strong> Defining a single multi-tier sample service on Day 01 prevented disconnected toy scripts later. Because <code>course-reg-service</code> and <code>payment-service</code> both depend on <code>postgres-primary</code>, correlation logic built on Day 10 can naturally distinguish root causes from upstream symptoms.</p>
    """
    pages.append(wrap_page(5, total, "DAY 01", "Service Topology & AIOps Data Flow", p5_body))

    # PAGES 6-8: Day 02
    p6_body = f"""
    <h1>Day 02 — Linux &amp; Command-Line Operations</h1>
    <p><strong>Objective:</strong> Practise Linux navigation, process, disk, memory, networking, and service inspection commands in a safe local lab environment, capture baseline telemetry, and explain what each command reveals during triage.</p>
    <h2>1. Essential Linux Operations Command Reference Sheet</h2>
    {data_table(
        ["Domain", "Command", "Operational Purpose &amp; What It Reveals"],
        [
            ["System &amp; Uptime", "<code>uname -a &amp;&amp; uptime</code>", "Kernel version, architecture, and 1/5/15-min CPU load averages relative to vCPU count."],
            ["Processes &amp; CPU", "<code>ps aux --sort=-%cpu | head -n 10</code>", "Top CPU-consuming PIDs, command arguments, user ownership, and zombie/runnable state."],
            ["Live Resources", "<code>top -b -n 1 | head -n 20</code>", "Batch snapshot of CPU user/sys/iowait %, load average, and per-task RSS memory."],
            ["Memory &amp; Swap", "<code>free -h &amp;&amp; vmstat 1 5</code>", "Physical RAM vs page cache (<code>available</code>), swap thrashing (<code>si/so</code>), and context switches."],
            ["Disk &amp; Inodes", "<code>df -hT &amp;&amp; df -i</code>", "Filesystem % capacity and inode exhaustion (a host with free GB can fail at 100% inodes)."],
            ["Log Volume", "<code>du -sh /var/log/* | sort -hr</code>", "Identifies runaway log directories before disk exhaustion hits <code>postgres-primary</code>."],
            ["Networking", "<code>ss -tulnp</code>", "Listening TCP/UDP sockets, bound ports, and owning process PIDs (replaces legacy <code>netstat</code>)."],
            ["Service Health", "<code>systemctl status postgresql &amp;&amp; journalctl -u postgresql -n 50</code>", "Systemd unit active state, exit status, and recent daemon journal errors."],
        ],
        ["16%", "32%", "52%"]
    )}
    {callout("Triage Insight: Free Memory vs Available Memory", "Linux aggressively uses unused RAM for filesystem page caching. Operators should monitor <code>available</code> memory in <code>free -h</code> rather than <code>free</code>, because cache is immediately reclaimable without swapping.", "info")}
    """
    pages.append(wrap_page(6, total, "DAY 02", "Linux Operations Command Reference", p6_body))

    p7_body = f"""
    <h2>2. Lab Terminal Evidence: Local Host Telemetry Probe &amp; Simulated Ubuntu VM</h2>
    <p>In accordance with lab execution standards, we executed a read-only Python host telemetry probe (<code>src/day02_host_probe.py</code>) on the local workstation and paired it with our simulated Ubuntu 24.04 LTS lab node capture (<code>unipulse-db-01</code>) used for Linux CLI baseline verification.</p>
    {code_box("src/day02_host_probe.py", read_text("src/day02_host_probe.py"))}
    {term_box("Real Execution Output — day02_host_probe.py", read_text("outputs/day02_stdout.txt"))}
    """
    pages.append(wrap_page(7, total, "DAY 02", "Host Telemetry Probe & Execution Output", p7_body))

    p8_body = f"""
    <h2>3. Simulated Ubuntu 24.04 Lab Capture &amp; Baseline System Report</h2>
    {term_box("Simulated Ubuntu 24.04 Lab Terminal Capture (unipulse-db-01)", """intern@unipulse-db-01:~$ uname -srm && uptime
Linux 6.8.0-49-generic x86_64
 08:12:04 up 18 days,  4:21,  1 user,  load average: 1.18, 1.05, 0.94

intern@unipulse-db-01:~$ free -h
               total        used        free      shared  buff/cache   available
Mem:            15Gi       6.4Gi       1.8Gi       412Mi       7.2Gi       8.3Gi
Swap:          2.0Gi          0B       2.0Gi

intern@unipulse-db-01:~$ df -hT / /var/log
Filesystem     Type  Size  Used Avail Use% Mounted on
/dev/nvme0n1p1 ext4   98G   41G   52G  45% /
/dev/nvme1n1   ext4   50G   31G   17G  65% /var/log

intern@unipulse-db-01:~$ ss -tulnp | grep -E '5432|6379|8080'
tcp   LISTEN 0  256  127.0.0.1:5432  0.0.0.0:*  users:(("postgres",pid=1420,fd=7))""")}
    <h2>4. Baseline System Assessment</h2>
    {data_table(
        ["Indicator", "Local Host Probe (Real)", "Lab VM Baseline (Simulated)", "Operational Assessment"],
        [
            ["OS / Arch", "Windows 11 / AMD64 (8 cores)", "Ubuntu 24.04 / x86_64 (4 vCPU)", "Healthy baseline runtime environment"],
            ["Disk Capacity", "457.81 GB total (34.44% used)", "/ at 45%, /var/log at 65%", "<code>/var/log</code> approaching 70% warn; watch growth"],
            ["Memory / Swap", "Workstation healthy", "8.3 GiB available, 0 B swap", "Zero memory pressure or swap thrashing"],
            ["Network Bind", "Localhost sandboxed", "PostgreSQL bound 127.0.0.1:5432", "Least-privilege local socket binding"],
        ],
        ["18%", "25%", "25%", "32%"]
    )}
    <p><strong>Day 02 Learning Summary:</strong> Combining <code>df -hT</code>, <code>free -h</code>, and <code>ss -tulnp</code> establishes a repeatable 60-second baseline check before deploying any monitoring agent. Tracking <code>/var/log</code> growth early directly motivated Runbook RB-02 on Day 13.</p>
    """
    pages.append(wrap_page(8, total, "DAY 02", "Baseline System Report & Lab Capture", p8_body))

    # PAGES 9-11: Day 03
    p9_body = f"""
    <h1>Day 03 — Python for Operations Automation</h1>
    <p><strong>Objective:</strong> Write a reusable Python automation script that reads CSV telemetry, handles malformed inputs safely via exception handling, evaluates multi-metric thresholds, and writes a timestamped health report.</p>
    <h2>1. Script Architecture &amp; Reproducibility README</h2>
    <ul>
      <li><strong>Data Model:</strong> Typed <code>NodeMetric</code> dataclass representing CPU %, Memory %, Disk %, 1-min load average, active processes, and open file descriptors.</li>
      <li><strong>Fault Isolation:</strong> <code>parse_csv_rows()</code> catches <code>KeyError</code> and <code>ValueError</code> per row, logging warnings and isolating malformed lines instead of crashing the fleet check.</li>
      <li><strong>CLI Interface:</strong> Accepts <code>--input</code> and <code>--output</code> flags via <code>argparse</code> for repeatable cron or pipeline execution.</li>
    </ul>
    {code_box("data/host_checks_input.csv (Sample Input With Injected Bad Row)", read_text("data/host_checks_input.csv"), "CSV")}
    {callout("Resilience Design Decision", "Real telemetry pipelines regularly encounter partial writes or string corruption (e.g., <code>NOT_A_NUM</code> on line 8). Isolating bad rows while reporting <code>Parse Errors=1</code> preserves visibility for the remaining 6 healthy/warning nodes.", "warn")}
    """
    pages.append(wrap_page(9, total, "DAY 03", "Python Operations Automation Design", p9_body))

    p10_body = f"""
    <h2>2. Full Python Automation Source Code (<code>day03_health_automation.py</code>)</h2>
    {code_box("src/day03_health_automation.py (Lines 1–75)", read_text("src/day03_health_automation.py", max_lines=75))}
    """
    pages.append(wrap_page(10, total, "DAY 03", "Health Automation Source Code", p10_body))

    p11_body = f"""
    <h2>3. Executed Terminal Output &amp; Timestamped Report Evidence</h2>
    {code_box("src/day03_health_automation.py (Lines 76–124)", read_text("src/day03_health_automation.py", start_line=76, max_lines=49))}
    {term_box("Real Execution Output — python AIOps_Assignment/src/day03_health_automation.py", read_text("outputs/day03_stdout.txt"))}
    <p><strong>Verification Result:</strong> The script successfully parsed 6 valid UniPulse nodes, flagged <code>unipulse-db-01</code> as <code>WARNING</code> (CPU 79.4%, MEM 86.2%, DISK 71.5%), isolated the corrupted row on line 8 with a structured warning log, and persisted <code>outputs/day03_health_report.txt</code>.</p>
    """
    pages.append(wrap_page(11, total, "DAY 03", "Execution Output & Fault Verification", p11_body))

    # PAGES 12-14: Day 04
    p12_body = f"""
    <h1>Day 04 — Log Collection &amp; Parsing</h1>
    <p><strong>Objective:</strong> Generate and parse a realistic multi-service application log stream; extract timestamp, severity, service, component, trace ID, error code, latency, and message; and aggregate errors by type and time window.</p>
    <h2>1. UniPulse Log Schema &amp; Regex Design</h2>
    <p>Raw logs emitted across the 6 UniPulse services follow a structured key-value text format over an 8-hour simulated window (<code>2026-12-03 08:00:00</code> to <code>15:59:59</code>, 12-second cadence = <strong>2,400 log lines</strong>). A compiled named-group regex (<code>LOG_PATTERN</code>) parses every field deterministically.</p>
    {code_box("Sample Raw Log Lines (data/raw_unipulse.log — Normal & Incident Windows)", "\n".join(read_text("data/raw_unipulse.log", max_lines=6).splitlines() + ["... (incident window 13:15-13:45) ..."] + read_text("data/raw_unipulse.log", start_line=1580, max_lines=6).splitlines()), "LOG")}
    {data_table(
        ["Extracted Field", "Regex Group", "Sample Value", "Analytical Purpose"],
        [
            ["Timestamp", "<code>(?P&lt;timestamp&gt;...)</code>", "<code>2026-12-03 13:18:12</code>", "Hourly/minute window aggregation &amp; correlation"],
            ["Severity", "<code>(?P&lt;severity&gt;INFO|WARN|ERROR|CRITICAL)</code>", "<code>CRITICAL</code>", "Noise filtering &amp; error-rate calculation"],
            ["Service &amp; Component", "<code>(?P&lt;service&gt;...)</code>", "<code>postgres-primary / conn.pool</code>", "Per-service blast radius attribution"],
            ["Error Code &amp; Latency", "<code>code=... latency_ms=...</code>", "<code>ERR_DB_POOL_EXHAUSTED / 3412</code>", "Root-cause grouping &amp; tail latency tracking"],
        ],
        ["18%", "27%", "27%", "28%"]
    )}
    """
    pages.append(wrap_page(12, total, "DAY 04", "Log Schema & Regex Design", p12_body))

    p13_body = f"""
    <h2>2. Log Generator &amp; Parser Script (<code>day04_log_parser.py</code>)</h2>
    {code_box("src/day04_log_parser.py (Regex Definition & Log Parser Core)", read_text("src/day04_log_parser.py", max_lines=18) + "\n# ... [generate_raw_logs() 2,400-line simulator omitted; see src/day04_log_parser.py] ...\n\n" + read_text("src/day04_log_parser.py", start_line=85, max_lines=52))}
    """
    pages.append(wrap_page(13, total, "DAY 04", "Log Parser Source Code", p13_body))

    p14_body = f"""
    <h2>3. Real Parser Output &amp; Hourly Error Findings Report</h2>
    {term_box("Real Execution Output — python AIOps_Assignment/src/day04_log_parser.py", read_text("outputs/day04_stdout.txt"))}
    {code_box("Sample Parsed CSV Rows (data/parsed_logs.csv)", read_text("data/parsed_logs.csv", max_lines=6), "CSV")}
    <h2>4. Short Findings Summary</h2>
    <ul>
      <li><strong>100% Parse Coverage:</strong> All 2,400 log lines matched <code>LOG_PATTERN</code> with <code>malformed=0</code> and exported cleanly to <code>data/parsed_logs.csv</code>.</li>
      <li><strong>Incident Window Signature:</strong> While baseline hours averaged 14–29 Error/Critical logs per hour, the <code>13:00</code> hour spiked to <strong>114 Error/Critical events</strong> (nearly 5x baseline), dominated by <code>ERR_UPSTREAM_TIMEOUT</code> (41), <code>ERR_DB_POOL_EXHAUSTED</code> (40), and <code>ERR_PAYMENT_GATEWAY_504</code> (22).</li>
      <li><strong>Background Noise Discovery:</strong> <code>ERR_CACHE_MISS_FALLBACK</code> accounted for 110 total errors spread evenly across the day—a prime candidate for Day 07 template analysis and alert suppression.</li>
    </ul>
    """
    pages.append(wrap_page(14, total, "DAY 04", "Parsed Log Findings & CSV Output", p14_body))

    # PAGES 15-17: Day 05
    p15_body = f"""
    <h1>Day 05 — Metrics, Events &amp; Service Health</h1>
    <p><strong>Objective:</strong> Study core infrastructure and application metrics (CPU, memory, disk, network, latency, traffic, error rate, DB pool), generate a 480-minute time-series dataset, define operational thresholds, and formalize the distinction between a metric, an event, and an alert.</p>
    <h2>1. Conceptual Model: Metric vs Event vs Alert vs Incident</h2>
    <div class="svg-box">{svg_day05_signal_hierarchy()}</div>
    <h2>2. UniPulse 8-Metric Dictionary &amp; Threshold Rationale</h2>
    {data_table(
        ["Metric Name", "Unit", "Warning", "Critical", "Operational Rationale"],
        [
            ["<code>cpu_pct</code>", "%", "75.0%", "85.0%", "Sustained CPU &gt;85% causes thread scheduling queues and tail-latency spikes."],
            ["<code>mem_pct</code>", "%", "80.0%", "90.0%", "Leaves headroom for Linux page cache and prevents OOM-killer termination."],
            ["<code>disk_pct</code>", "%", "75.0%", "85.0%", "WAL logs and rotated archives fail abruptly once filesystem hits 95–100%."],
            ["<code>net_mbps</code>", "Mbps", "120", "180", "Detects traffic floods, backup saturation, or asymmetric upstream retries."],
            ["<code>rps</code>", "req/s", "&lt;80 / &gt;300", "&lt;40 / &gt;360", "Sudden RPS drop during peak hours signals upstream outage or client blocks."],
            ["<code>p95_latency_ms</code>", "ms", "300 ms", "800 ms", "Protects interactive student checkout UX (&lt;300ms SLO target)."],
            ["<code>error_rate_pct</code>", "%", "1.0%", "5.0%", "Directly consumes monthly 0.1% availability error budget at 10x+ burn rate."],
            ["<code>db_pool_pct</code>", "%", "80.0%", "95.0%", "At 100%, every new query blocks until upstream HTTP 504 timeout occurs."],
        ],
        ["18%", "9%", "13%", "13%", "47%"]
    )}
    """
    pages.append(wrap_page(15, total, "DAY 05", "Signal Hierarchy & Metric Dictionary", p15_body))

    p16_body = f"""
    <h2>3. Simulated 480-Minute Time-Series Generator (<code>day05_generate_metrics.py</code>)</h2>
    <p>To support realistic testing across Days 06–19, <code>day05_generate_metrics.py</code> synthesizes 480 one-minute intervals (08:00–15:59 UTC) modeling diurnal campus traffic plus three labeled anomaly regimes: (1) a 09:35–09:42 auth retry spike, (2) an isolated 1-minute blip at 11:20 (to test false-positive resistance), and (3) the major 13:15–13:45 DB pool outage.</p>
    {code_box("src/day05_generate_metrics.py (Lines 1–75)", read_text("src/day05_generate_metrics.py", max_lines=75))}
    """
    pages.append(wrap_page(16, total, "DAY 05", "Time-Series Dataset Generator", p16_body))

    p17_body = f"""
    <h2>4. Executed Dataset Statistics &amp; Incident Window Evidence</h2>
    {term_box("Real Execution Output — python AIOps_Assignment/src/day05_generate_metrics.py", read_text("outputs/day05_stdout.txt"))}
    {code_box("Sample Rows from data/service_metrics.csv (Healthy vs Outage Onset)", "\n".join(read_text("data/service_metrics.csv", max_lines=4).splitlines() + ["..."] + read_text("data/service_metrics.csv", start_line=316, max_lines=5).splitlines()), "CSV")}
    <p><strong>Key Observation:</strong> Across all 480 minutes, median P95 latency is <code>147.34 ms</code> and median error rate is <code>0.28%</code>, whereas peak outage values reach <code>1740.44 ms</code>, <code>16.26%</code> error rate, and <code>100.00%</code> DB pool saturation—providing a stark, realistic ground-truth benchmark (40/480 labeled anomaly minutes).</p>
    """
    pages.append(wrap_page(17, total, "DAY 05", "Metrics Summary & Ground Truth Labels", p17_body))

    # PAGES 18-20: Day 06
    p18_body = f"""
    <h1>Day 06 — Monitoring Dashboard</h1>
    <p><strong>Objective:</strong> Build a multi-panel service health monitoring dashboard showing at least four health indicators with explicit units, thresholds, and time ranges, and document operational interpretation.</p>
    <h2>1. Dashboard Builder Implementation (<code>day06_build_dashboard.py</code>)</h2>
    <p>Using Python and Matplotlib (matching Grafana multi-panel layout conventions where local Grafana server installation is omitted), we rendered a 6-panel shared-time-axis dashboard reading directly from <code>data/service_metrics.csv</code>.</p>
    {code_box("src/day06_build_dashboard.py", read_text("src/day06_build_dashboard.py"))}
    {callout("Dashboard Design Choices", "All six panels share an aligned <code>08:00–16:00 UTC</code> X-axis, display explicit metric units on the Y-axis, overlay Warning (dashed amber) and Critical (dotted red) reference thresholds, and shade the <code>INC-2026-1203</code> window in soft crimson so operators can visually correlate cause and effect across tiers.", "info")}
    """
    pages.append(wrap_page(18, total, "DAY 06", "Monitoring Dashboard Setup & Code", p18_body))

    p19_body = f"""
    <h2>2. Exported 6-Panel Service Health Dashboard</h2>
    <div class="chart-box">
      <img src="{img_data_uri('charts/day06_monitoring_dashboard.png')}" alt="Day 06 Monitoring Dashboard"/>
      <div class="chart-cap">Figure 6.1: Real Matplotlib 6-panel dashboard exported from <code>data/service_metrics.csv</code> (480 1-minute intervals).</div>
    </div>
    {term_box("Real Execution Output — python AIOps_Assignment/src/day06_build_dashboard.py", read_text("outputs/day06_stdout.txt"))}
    """
    pages.append(wrap_page(19, total, "DAY 06", "6-Panel Service Health Dashboard", p19_body))

    p20_body = f"""
    <h2>3. Operational Dashboard Interpretation</h2>
    {data_table(
        ["Panel", "Observed Baseline (08:00–13:14)", "Incident Behavior (13:15–13:45)", "Operational Interpretation"],
        [
            ["CPU Utilization (%)", "Smooth diurnal climb 30% -&gt; 55%", "Spikes to 88.01% (exceeds 85% Crit)", "Thread-pool contention &amp; retry overhead on app/DB tiers."],
            ["Memory Utilization (%)", "Gradual linear rise 52% -&gt; 65%", "Jumps +14% to 78.95% (near 80% Warn)", "Queued request buffers accumulate while DB connections stall."],
            ["DB Connection Pool (%)", "Healthy 33% -&gt; 60% range", "Saturates at 100.0% (Crit 95% breached)", "Primary bottleneck: all 100 PostgreSQL pool slots exhausted."],
            ["API P95 Latency (ms)", "Stable 106–160 ms (&lt;300ms SLO)", "Explodes to 1740.44 ms (11x baseline)", "Requests wait on connection pool until timeout triggers."],
            ["Ingress RPS (req/s)", "Diurnal curve peaking ~255 req/s", "Drops -55 req/s during active outage", "Users experience broken checkouts and abandon retries."],
            ["HTTP 5xx Error Rate (%)", "Steady 0.20%–0.38% baseline", "Surges to 16.26% (3.2x Crit threshold)", "Severe SLO error-budget burn requiring immediate triage."],
        ],
        ["20%", "23%", "25%", "32%"]
    )}
    <p><strong>Dashboard Setup Notes:</strong> To reproduce locally, run <code>day06_build_dashboard.py</code> after <code>day05_generate_metrics.py</code>. Notice how the 09:35 minor spike (CPU +18.5%, RPS +65) is visible as a narrow blip without saturating DB Pool—visually distinguishing a benign traffic burst from a database outage.</p>
    """
    pages.append(wrap_page(20, total, "DAY 06", "Dashboard Operational Interpretation", p20_body))

    # PAGES 21-23: Day 07 + Mentor Checkpoint 1
    p21_body = f"""
    <h1>Day 07 — Log Analysis &amp; Pattern Discovery</h1>
    <p><strong>Objective:</strong> Analyse the Day 04 logs to detect recurring errors, time-based spikes, and noisy messages; normalize dynamic tokens into log templates; document dataset limitations; and complete Formal Mentor Review Checkpoint 1.</p>
    <h2>1. Template Normalization &amp; Clustering Script (<code>day07_log_patterns.py</code>)</h2>
    <p>Raw log messages contain high-cardinality fields (IPs, student IDs, transaction IDs, millisecond durations) that prevent naive string grouping. <code>normalize_template()</code> replaces variable tokens with canonical placeholders (<code>&lt;IP&gt;</code>, <code>STU&lt;ID&gt;</code>, <code>&lt;N&gt;ms</code>) so identical failure modes collapse into single actionable patterns.</p>
    {code_box("src/day07_log_patterns.py (Core Template Normalization & Aggregation)", read_text("src/day07_log_patterns.py", max_lines=72))}
    """
    pages.append(wrap_page(21, total, "DAY 07", "Log Template Normalization Code", p21_body))

    p22_body = f"""
    <h2>2. Executed Pattern Discovery Output &amp; Visual Spike Chart</h2>
    {term_box("Real Execution Output — python AIOps_Assignment/src/day07_log_patterns.py", read_text("outputs/day07_stdout.txt"))}
    <div class="chart-box">
      <img src="{img_data_uri('charts/day07_log_patterns.png')}" alt="Day 07 Log Patterns Chart"/>
      <div class="chart-cap">Figure 7.1: 15-minute abnormal log volume (left) and top 6 normalized non-INFO templates (right).</div>
    </div>
    """
    pages.append(wrap_page(22, total, "DAY 07", "Log Spike Chart & Pattern Output", p22_body))

    p23_body = f"""
    <h2>3. Top Operational Patterns &amp; Dataset Limitations</h2>
    {data_table(
        ["Pattern Rank", "Normalized Template", "Count", "Operational Finding"],
        [
            ["#1 (Noisy)", "<code>[auth-service] Client IP &lt;IP&gt; presented expired JWT token</code>", "44", "Concentrated in 09:35–09:50 burst; client-side token expiry, not server outage."],
            ["#2 (Outage)", "<code>[course-reg-service] Database query timeout after &lt;N&gt;ms for student_id=STU&lt;ID&gt;</code>", "41", "Directly tracks 13:15–13:45 DB pool starvation window."],
            ["#3 (Root)", "<code>[postgres-primary] Connection pool saturated (&lt;N&gt;/&lt;N&gt; active)</code>", "40", "Core resource saturation signal preceding upstream timeouts."],
            ["#4–#8 (Soft)", "<code>Query duration &lt;N&gt;ms exceeded &lt;N&gt;ms soft SLA</code>", "184", "Background slow-query WARN chatter across all 5 services (low signal-to-noise)."],
        ],
        ["14%", "44%", "9%", "33%"]
    )}
    <h3>Recorded Dataset Limitations</h3>
    <ul>
      <li>Fixed 12-second sampling interval under-represents bursty micro-spikes that occur within sub-second intervals.</li>
      <li>No multi-line Java/Python stack traces are included; real production parsers require multiline buffering.</li>
      <li>Client IP masking in logs assumes upstream proxy sanitization prior to central ingestion.</li>
    </ul>
    {callout("Formal Mentor Review Checkpoint 1 (Day 07)", "<strong>Status: PASSED (Score: 5 / 5)</strong><br/><strong>Review Verification:</strong> Inspected working scripts (<code>day03</code>–<code>day07</code>), real parsed CSVs, and Matplotlib charts. Student demonstrated regex template masking, explained why <code>WARN_SLOW_QUERY</code> chatter must be separated from outage errors, and accurately documented dataset sampling limitations.", "ok")}
    """
    pages.append(wrap_page(23, total, "DAY 07", "Pattern Findings & Mentor Checkpoint 1", p23_body))

    return pages
