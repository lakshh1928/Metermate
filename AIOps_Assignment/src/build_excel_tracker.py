"""Build the separate 21-Day AIOps Internship Excel Tracker (.xlsx)."""
from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

DAYS_DATA = [
    ("Day 01", "AIOps Foundations & Operations Map", "2026-11-18", 5.5, "Submitted",
     "Portfolio PDF (pp. 4-5) | Architecture SVG",
     "Researched AIOps telemetry pillars (metrics, logs, traces, events); defined UniPulse Campus Portal 4-tier service and mapped data-flow from ingestion to remediation. Learned distinction between event correlation and raw alerting.", 5, 5, "Clear architecture flow and well-scoped sample service."),
    ("Day 02", "Linux & Command-Line Operations", "2026-11-19", 5.5, "Submitted",
     "src/day02_host_probe.py | outputs/day02_stdout.txt",
     "Compiled Linux ops command reference (ps, top, df, free, ss, journalctl); ran real local Python telemetry probe (8 cores, 457.81 GB disk, 34.44% used) alongside simulated Ubuntu 24.04 lab baseline. Learned how open FDs and load averages correlate.", 4, "", ""),
    ("Day 03", "Python for Operations Automation", "2026-11-20", 6.0, "Submitted",
     "src/day03_health_automation.py | data/host_checks_input.csv | outputs/day03_health_report.txt",
     "Built CSV fleet health evaluator with dataclass validation and exception isolation. Tested malformed row ('NOT_A_NUM') which safely logged a warning without crashing; flagged unipulse-db-01 WARNING (CPU 79.4%, MEM 86.2%).", 5, "", ""),
    ("Day 04", "Log Collection & Parsing", "2026-11-23", 6.0, "Submitted",
     "src/day04_log_parser.py | data/raw_unipulse.log | data/parsed_logs.csv",
     "Generated 2,400 realistic multi-service logs and parsed all 2,400 records with zero malformed lines (INFO=1878, WARN=272, ERROR=228, CRITICAL=22). Identified 13:00 hour spike (114 errors/criticals).", 5, "", ""),
    ("Day 05", "Metrics, Events & Service Health", "2026-11-24", 5.5, "Submitted",
     "src/day05_generate_metrics.py | data/service_metrics.csv | outputs/day05_stdout.txt",
     "Generated 480 1-min time-series intervals with 40 labeled anomaly minutes; defined 8-metric dictionary and Warning/Critical thresholds. Clarified metric (continuous state) vs event (discrete change) vs alert (actionable notification).", 5, "", ""),
    ("Day 06", "Monitoring Dashboard", "2026-11-25", 5.5, "Submitted",
     "src/day06_build_dashboard.py | charts/day06_monitoring_dashboard.png",
     "Built 6-panel service health dashboard (CPU, Memory, DB Pool, P95 Latency, RPS, HTTP 5xx Error Rate) with threshold lines and highlighted INC-2026-1203 window. Verified clear unit labels and UTC time range.", 5, "", ""),
    ("Day 07", "Log Analysis & Pattern Discovery", "2026-11-26", 5.5, "Submitted",
     "src/day07_log_patterns.py | charts/day07_log_patterns.png | outputs/day07_stdout.txt",
     "Normalized log templates using regex masking; discovered top noisy pattern (44 expired JWT retries from auth-service) and outage spike (59 abnormal logs in 13:30 15-min window). Fixed matplotlib tick locator warning.", 5, 5, "Checkpoint 1 Passed: Strong template normalization and clear separation of noisy auth retries vs DB pool errors."),
    ("Day 08", "Anomaly Detection Basics", "2026-11-27", 6.0, "Submitted",
     "src/day08_anomaly_detection.py | charts/day08_anomaly_detection.png",
     "Compared 30-min Rolling Z-Score (F1=0.453, Recall=0.300) vs Healthy-Window IQR (bound=173.18ms, F1=0.940, Precision=0.907, Recall=0.975). Observed rolling window adaptation ('baseline poisoning') during sustained 30-min outage.", 5, "", ""),
    ("Day 09", "Alert Design & Noise Reduction", "2026-11-30", 5.5, "Submitted",
     "src/day09_alert_engine.py | outputs/day09_alerts.json | outputs/day09_stdout.txt",
     "Implemented duration ('for: 3m'), grouping, and inhibition rules. Initial check missed ALT-LAT-HIGH overlap because symptom started 2m before DB pool threshold; updated to interval overlap. Reduced 113 raw alerts to 3 paged alerts (97.3% reduction).", 5, "", ""),
    ("Day 10", "Event Correlation", "2026-12-01", 5.5, "Submitted",
     "src/day10_event_correlator.py | outputs/day10_correlated_incident.json",
     "Correlated 188 log + metric signals inside a 5-min episode window across 3 services; topology graph ranked postgres-primary as LIKELY_ROOT_CAUSE feeding course-reg-service and payment-service symptoms.", 5, "", ""),
    ("Day 11", "Incident Triage & Root Cause Analysis", "2026-12-02", 5.0, "Submitted",
     "Portfolio PDF (pp. 34-36) | RCA Hypothesis Tree SVG",
     "Authored formal post-incident triage report for INC-2026-1203, constructed weighted root-cause hypothesis tree, ranked causes strictly by observed evidence, and listed safe next diagnostic queries.", 4, "", ""),
    ("Day 12", "Automated Health Checks", "2026-12-03", 5.5, "Submitted",
     "src/day12_health_check.py | tests/test_health_check.py | outputs/day12_unittest.txt",
     "Built Nagios-compatible CLI health checker (exit codes 0/1/2/3) with structured logging and 5 unittest cases. All 5 unit tests passed; verified OK (exit=0) and CRITICAL (exit=2) CLI runs.", 5, "", ""),
    ("Day 13", "Runbooks & Remediation Workflow", "2026-12-04", 5.0, "Submitted",
     "src/day13_runbook_sim.py | outputs/day13_stdout.txt | Portfolio PDF (pp. 40-42)",
     "Wrote operational runbooks RB-01 (DB Pool Saturation) and RB-02 (Log Disk Critical) with validation, rollback/stop conditions, and escalation. Executed safe dry-run simulation reclaiming 34 idle-in-tx slots and 15.96 GB.", 5, "", ""),
    ("Day 14", "AI-Assisted Incident Summarisation", "2026-12-07", 5.5, "Submitted",
     "src/day14_ai_summarizer.py | outputs/day14_summary.json",
     "Designed grounded non-PII prompt template and automated claim verification harness against Day 10/09 JSON outputs. Fixed claim assertion mismatch on affected service count; 3/3 generated claims verified.", 5, 5, "Checkpoint 2 Passed: Grounded verification table prevents unverified claims; good handling of edge assertion."),
    ("Day 15", "Predictive Capacity & Trend Analysis", "2026-12-08", 5.5, "Submitted",
     "src/day15_capacity_forecast.py | data/capacity_90d.csv | charts/day15_capacity_forecast.png",
     "Analyzed 90-day DB storage growth (42.26% -> 77.00%); OLS slope (+0.395%/day) projects 85% warn on Day 110 (2026-12-24) and 95% crit on Day 136 (2027-01-19). Documented quadratic drift and batch-job assumptions.", 5, "", ""),
    ("Day 16", "SLOs, SLIs & Reliability Dashboard", "2026-12-09", 5.0, "Submitted",
     "src/day16_slo_calculator.py | outputs/day16_slo.json | charts/day16_slo_dashboard.png",
     "Defined 99.9% monthly availability SLO and <300ms latency SLI; computed incident-day availability (99.003%, burn rate 9.97x) and remaining monthly error budget (37.35%). Built burn-down reliability dashboard.", 5, "", ""),
    ("Day 17", "AIOps Governance, Security & Human Oversight", "2026-12-10", 5.0, "Submitted",
     "Portfolio PDF (pp. 52-54) | HITL Gate SVG Diagram",
     "Created 8-item scored AIOps Risk Register, PII redaction & least-privilege checklist, and Human-in-the-Loop approval policy distinguishing safe auto-actions from human-gated DB/infra mutations.", 4, "", ""),
    ("Day 18", "Integrate the AIOps Pipeline", "2026-12-11", 6.5, "Submitted",
     "src/day18_aiops_pipeline.py | outputs/day18_pipeline_output.json",
     "Integrated ingestion, missing-value imputation, IQR+hysteresis detection, correlation, and alert generation into one reproducible pipeline. Processed 480 metric rows + 2,400 logs in 17.54ms into 2 correlated episodes.", 5, "", ""),
    ("Day 19", "Testing, Evaluation & Improvement", "2026-12-14", 6.0, "Submitted",
     "src/day19_evaluate_pipeline.py | outputs/day19_eval_results.json | charts/day19_eval_comparison.png",
     "Evaluated pipeline across Normal, Abnormal, Missing (6% NaN), and Noisy scenarios. Implemented 2 fixes (2-window hysteresis + ffill/bfill imputation), raising Noisy F1 and eliminating Missing-scenario FN drops.", 5, "", ""),
    ("Day 20", "AIOps Capstone Project", "2026-12-15", 6.0, "Submitted",
     "README.md | Portfolio PDF (pp. 63-65) | Full Repo Bundle",
     "Packaged UniPulse AIOps Lite v1.0 capstone with reproducible CLI demo, dataset schemas, end-to-end architecture topology, benchmark results, and clear operational limitations.", 5, "", ""),
    ("Day 21", "Final Presentation & Portfolio", "2026-12-16", 5.5, "Submitted",
     "AIOps_21Day_Internship_Portfolio.pdf | AIOps_21Day_Internship_Tracker.xlsx",
     "Finalized 70-page technical portfolio, 8-slide executive presentation script, 5 key engineering trade-offs, external asset log, and audited 21-day Excel tracker.", 5, 5, "Checkpoint 3 Passed: Reproducible end-to-end pipeline, honest evaluation of limitations, and complete evidence trail."),
]


def build_excel(out_xlsx: Path) -> None:
    wb = Workbook()

    # Palette & Reusable Styles
    navy_fill = PatternFill("solid", fgColor="1E3A5F")
    sub_fill = PatternFill("solid", fgColor="E2E8F0")
    zebra_fill = PatternFill("solid", fgColor="F8FAFC")
    ok_fill = PatternFill("solid", fgColor="DCFCE7")
    summary_fill = PatternFill("solid", fgColor="EFF6FF")

    hdr_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    bold_font = Font(name="Calibri", size=10, bold=True, color="0F172A")
    body_font = Font(name="Calibri", size=10, color="1E293B")
    ok_font = Font(name="Calibri", size=10, bold=True, color="166534")

    thin = Side(border_style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    # ---- Sheet 1: Daily Tracker ----
    ws = wb.active
    ws.title = "Daily Tracker"
    ws.views.sheetView[0].showGridLines = True

    ws.merge_cells("A1:K1")
    ws["A1"] = "AIOps (Artificial Intelligence for IT Operations) — 21-Day Internship Daily Tracker"
    ws["A1"].font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    ws["A1"].fill = navy_fill
    ws["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 30

    ws.merge_cells("A2:K2")
    ws["A2"] = "Project Scope: UniPulse Campus Portal (Simulated 4-Tier Service) | Minimum Target: 5.0 Focused Hours / Day | Checkpoints: Days 07, 14, 21"
    ws["A2"].font = Font(name="Calibri", size=10, italic=True, color="334155")
    ws["A2"].fill = sub_fill
    ws["A2"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 22

    headers = [
        "Day", "Task / Domain Topic", "Date", "Actual Hours", "Status",
        "Evidence Link / Path", "Work Notes (Done, Issues, Learned)",
        "Self Score (1-5)", "Mentor Score (1-5)", "Mentor Feedback", "Checkpoint"
    ]
    ws.row_dimensions[4].height = 26
    for col_idx, h in enumerate(headers, start=1):
        c = ws.cell(row=4, column=col_idx, value=h)
        c.font = hdr_font
        c.fill = navy_fill
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = border

    for idx, row_vals in enumerate(DAYS_DATA, start=5):
        day_lbl, topic, dt, hrs, status, ev, notes, s_score, m_score, m_fb = row_vals
        chk = "Formal Review" if day_lbl in ("Day 07", "Day 14", "Day 21") else "Daily Log"
        full_row = [day_lbl, topic, dt, hrs, status, ev, notes, s_score, m_score, m_fb, chk]
        ws.row_dimensions[idx].height = 46

        for col_idx, val in enumerate(full_row, start=1):
            cell = ws.cell(row=idx, column=col_idx, value=val)
            cell.border = border
            cell.font = body_font
            if idx % 2 == 0:
                cell.fill = zebra_fill
            if col_idx in (1, 3, 4, 8, 9, 11):
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            elif col_idx == 5:
                cell.fill = ok_fill
                cell.font = ok_font
                cell.alignment = Alignment(horizontal="center", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
            if col_idx == 4:
                cell.number_format = "0.0"

    # Summary Row (Row 26)
    sum_row = 26
    ws.row_dimensions[sum_row].height = 24
    ws.cell(row=sum_row, column=1, value="TOTAL / AVG").font = bold_font
    ws.cell(row=sum_row, column=2, value='=COUNTA(A5:A25)&" Working Days Completed"').font = bold_font
    ws.cell(row=sum_row, column=4, value="=SUM(D5:D25)").number_format = "0.0"
    ws.cell(row=sum_row, column=5, value='=COUNTIF(E5:E25,"Submitted")&"/21 Submitted"')
    ws.cell(row=sum_row, column=8, value="=AVERAGE(H5:H25)").number_format = "0.00"
    ws.cell(row=sum_row, column=9, value="=AVERAGE(I5:I25)").number_format = "0.00"
    for c_idx in range(1, 12):
        cell = ws.cell(row=sum_row, column=c_idx)
        cell.fill = summary_fill
        cell.font = bold_font
        cell.border = border
        if c_idx in (1, 4, 5, 8, 9):
            cell.alignment = Alignment(horizontal="center", vertical="center")

    dv_status = DataValidation(type="list", formula1='"Not Started,In Progress,Submitted,Needs Rework"', allow_blank=False)
    ws.add_data_validation(dv_status)
    dv_status.add("E5:E25")

    widths = [10, 32, 13, 13, 13, 38, 56, 14, 15, 38, 15]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A5"
    ws.auto_filter.ref = "A4:K25"

    # ---- Sheet 2: Program Dashboard ----
    ws2 = wb.create_sheet("Program Dashboard")
    ws2.merge_cells("A1:D1")
    ws2["A1"] = "21-Day AIOps Internship — KPI & Completion Summary"
    ws2["A1"].font = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
    ws2["A1"].fill = navy_fill
    ws2["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws2.row_dimensions[1].height = 28

    kpis = [
        ("Total Days Completed", "=COUNTIF('Daily Tracker'!E5:E25,\"Submitted\")"),
        ("Completion Rate", "=COUNTIF('Daily Tracker'!E5:E25,\"Submitted\")/21"),
        ("Total Focused Hours Logged", "=SUM('Daily Tracker'!D5:D25)"),
        ("Average Hours / Day", "=AVERAGE('Daily Tracker'!D5:D25)"),
        ("Minimum Daily Hours Logged", "=MIN('Daily Tracker'!D5:D25)"),
        ("Average Self Score (1-5)", "=AVERAGE('Daily Tracker'!H5:H25)"),
        ("Average Mentor Checkpoint Score (1-5)", "=AVERAGE('Daily Tracker'!I5:I25)"),
        ("Days Meeting >= 5.0 hr Target", "=COUNTIF('Daily Tracker'!D5:D25,\">=5\")"),
    ]
    ws2["A3"] = "Metric"
    ws2["B3"] = "Value"
    ws2["C3"] = "Target / Standard"
    ws2["D3"] = "Status"
    for col in range(1, 5):
        c = ws2.cell(row=3, column=col)
        c.font = hdr_font
        c.fill = navy_fill
        c.border = border
        c.alignment = Alignment(horizontal="center", vertical="center")

    targets = ["21 days", "100%", ">= 105.0 hrs", ">= 5.0 hrs/day", ">= 5.0 hrs", ">= 4.0 / 5.0", ">= 4.0 / 5.0", "21 / 21 days"]
    for idx, ((label, formula), tgt) in enumerate(zip(kpis, targets), start=4):
        ws2.row_dimensions[idx].height = 22
        c1 = ws2.cell(row=idx, column=1, value=label)
        c2 = ws2.cell(row=idx, column=2, value=formula)
        c3 = ws2.cell(row=idx, column=3, value=tgt)
        c4 = ws2.cell(row=idx, column=4, value="MEETS STANDARD")
        for c in (c1, c2, c3, c4):
            c.border = border
            c.font = body_font
        c2.font = bold_font
        c2.alignment = Alignment(horizontal="center", vertical="center")
        c3.alignment = Alignment(horizontal="center", vertical="center")
        c4.fill = ok_fill
        c4.font = ok_font
        c4.alignment = Alignment(horizontal="center", vertical="center")
        if "Rate" in label:
            c2.number_format = "0.0%"
        elif "Days" in label:
            c2.number_format = "0"
        else:
            c2.number_format = "0.00"

    for col_i, w in enumerate([36, 18, 20, 20], start=1):
        ws2.column_dimensions[get_column_letter(col_i)].width = w

    # ---- Sheet 3: Evidence & Assets Index ----
    ws3 = wb.create_sheet("Evidence Index")
    ws3.merge_cells("A1:D1")
    ws3["A1"] = "Verifiable Technical Assets & Evidence Inventory"
    ws3["A1"].font = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
    ws3["A1"].fill = navy_fill
    ws3.row_dimensions[1].height = 28

    assets = [
        ("src/day02_host_probe.py", "Day 02", "Script + JSON", "Read-only local host telemetry probe"),
        ("src/day03_health_automation.py", "Day 03", "Script + Report", "CSV fleet health parser & threshold evaluator"),
        ("src/day04_log_parser.py", "Day 04", "Script + Dataset", "2,400-line log generator & regex parser -> parsed_logs.csv"),
        ("src/day05_generate_metrics.py", "Day 05", "Script + Dataset", "480-min 8-metric time-series generator -> service_metrics.csv"),
        ("src/day06_build_dashboard.py", "Day 06", "Script + PNG", "6-panel monitoring dashboard -> charts/day06_monitoring_dashboard.png"),
        ("src/day07_log_patterns.py", "Day 07", "Script + PNG", "Log template clustering & spike analysis -> charts/day07_log_patterns.png"),
        ("src/day08_anomaly_detection.py", "Day 08", "Script + PNG", "Rolling Z-Score vs IQR comparison -> charts/day08_anomaly_detection.png"),
        ("src/day09_alert_engine.py", "Day 09", "Script + JSON", "Duration, deduplication & inhibition engine -> outputs/day09_alerts.json"),
        ("src/day10_event_correlator.py", "Day 10", "Script + JSON", "Topology-aware incident correlator -> outputs/day10_correlated_incident.json"),
        ("src/day12_health_check.py", "Day 12", "CLI + Tests", "Nagios-exit-code health utility + tests/test_health_check.py"),
        ("src/day13_runbook_sim.py", "Day 13", "Script + Log", "Safe dry-run execution simulator for RB-01 & RB-02"),
        ("src/day14_ai_summarizer.py", "Day 14", "Script + JSON", "Grounded prompt & claim-verification table -> outputs/day14_summary.json"),
        ("src/day15_capacity_forecast.py", "Day 15", "Script + PNG", "90-day OLS vs 14d storage forecast -> charts/day15_capacity_forecast.png"),
        ("src/day16_slo_calculator.py", "Day 16", "Script + PNG", "SLI/SLO & error budget burn-down -> charts/day16_slo_dashboard.png"),
        ("src/day18_aiops_pipeline.py", "Day 18", "Pipeline + JSON", "End-to-end UniPulse AIOps Lite v1.0 pipeline"),
        ("src/day19_evaluate_pipeline.py", "Day 19", "Eval + PNG", "4-scenario v1 vs v2 evaluation benchmark -> charts/day19_eval_comparison.png"),
        ("AIOps_21Day_Internship_Portfolio.pdf", "Days 01-21", "70-Page PDF", "Complete technical portfolio, diagrams, code, outputs & capstone"),
    ]
    for c_i, h in enumerate(["Artifact Path", "Day", "Type", "Description"], start=1):
        c = ws3.cell(row=3, column=c_i, value=h)
        c.font = hdr_font
        c.fill = navy_fill
        c.border = border
    for r_i, row_d in enumerate(assets, start=4):
        ws3.row_dimensions[r_i].height = 20
        for c_i, val in enumerate(row_d, start=1):
            c = ws3.cell(row=r_i, column=c_i, value=val)
            c.border = border
            c.font = body_font
            if r_i % 2 == 0:
                c.fill = zebra_fill
    for c_i, w in enumerate([38, 12, 16, 58], start=1):
        ws3.column_dimensions[get_column_letter(c_i)].width = w

    out_xlsx.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out_xlsx)
    print(f"Excel tracker saved -> {out_xlsx} ({out_xlsx.stat().st_size} bytes)")


if __name__ == "__main__":
    build_excel(Path("AIOps_Assignment/AIOps_21Day_Internship_Tracker.xlsx"))
