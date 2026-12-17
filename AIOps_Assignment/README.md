# UniPulse AIOps Lite v1.0 — 21-Day AIOps Internship Capstone

Reproducible lab portfolio implementing telemetry ingestion, regex log parsing, statistical anomaly detection, alert noise reduction, topology-aware event correlation, automated health checks, runbook simulation, grounded incident summarization, predictive capacity forecasting, and SLO error-budget tracking for a simulated 4-tier service (`UniPulse Campus Portal`).

## Repository Structure
- `data/` — Simulated raw & parsed logs, 480-min metrics time series, and 90-day capacity dataset.
- `src/` — Runnable Python modules for Days 02–19 and portfolio/tracker builders.
- `tests/` — Unit test suite (`tests/test_health_check.py`).
- `charts/` — High-DPI matplotlib dashboards and evaluation charts.
- `outputs/` — Captured stdout logs, JSON payloads, and CLI reports.
- `AIOps_21Day_Internship_Tracker.xlsx` — Separate 21-day Excel activity tracker.
- `AIOps_21Day_Internship_Portfolio.pdf` — Complete 70-page internship portfolio & capstone report.

## Quick Reproduce
```bash
python -m venv .venv
.venv/Scripts/python -m pip install openpyxl matplotlib numpy pandas pypdf
.venv/Scripts/python AIOps_Assignment/src/day04_log_parser.py
.venv/Scripts/python AIOps_Assignment/src/day05_generate_metrics.py
.venv/Scripts/python -m unittest discover -s AIOps_Assignment/tests -v
PYTHONPATH=AIOps_Assignment/src .venv/Scripts/python AIOps_Assignment/src/day18_aiops_pipeline.py
PYTHONPATH=AIOps_Assignment/src .venv/Scripts/python AIOps_Assignment/src/day19_evaluate_pipeline.py
```
