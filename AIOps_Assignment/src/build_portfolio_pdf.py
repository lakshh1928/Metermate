"""Compile all 70 HTML pages, render PDF via headless Edge, and verify exact 70-page integrity."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pypdf import PdfReader

from pdf_pages_part1 import build_pages_1_to_23
from pdf_pages_part2 import build_pages_24_to_45
from pdf_pages_part3 import build_pages_46_to_70
from pdf_styles import CSS


def build_html(out_html: Path) -> int:
    pages = build_pages_1_to_23(70) + build_pages_24_to_45(70) + build_pages_46_to_70(70)
    assert len(pages) == 70, f"Expected 70 HTML sections, got {len(pages)}"

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <title>AIOps 21-Day Internship Portfolio — UniPulse Campus Portal</title>
  <style>{CSS}</style>
</head>
<body>
{"".join(pages)}
</body>
</html>
"""
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(doc, encoding="utf-8")
    return len(pages)


def render_pdf(html_path: Path, pdf_path: Path) -> None:
    edge_exe = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
    if not edge_exe.exists():
        raise FileNotFoundError(f"Edge not found at {edge_exe}")

    local_app = Path("AIOps_Assignment/.localappdata").resolve()
    local_app.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["LOCALAPPDATA"] = str(local_app)

    html_url = "file:///" + str(html_path.resolve()).replace("\\", "/")
    cmd = [
        str(edge_exe),
        "--headless",
        "--disable-gpu",
        "--no-sandbox",
        f"--user-data-dir={local_app / 'edge'}",
        f"--print-to-pdf={pdf_path.resolve()}",
        "--no-pdf-header-footer",
        html_url,
    ]
    res = subprocess.run(cmd, env=env, capture_output=True, text=True, check=False)
    if res.returncode != 0 or not pdf_path.exists():
        raise RuntimeError(f"Edge PDF render failed (rc={res.returncode}): {res.stderr}")


def verify_pdf(pdf_path: Path, expected_pages: int = 70) -> None:
    reader = PdfReader(str(pdf_path))
    actual = len(reader.pages)
    print(f"PDF rendered -> {pdf_path} ({pdf_path.stat().st_size:,} bytes, {actual} pages)")
    if actual != expected_pages:
        raise AssertionError(f"Page count mismatch: expected {expected_pages}, got {actual}")

    mismatches = []
    for idx, page in enumerate(reader.pages, start=1):
        txt = page.extract_text() or ""
        marker = f"Page {idx} of {expected_pages}"
        if marker not in txt:
            mismatches.append((idx, txt[-120:].replace("\n", " ")))
    if mismatches:
        for idx, tail in mismatches[:10]:
            print(f"  [OVERFLOW/MISSING MARKER] PDF page {idx} tail: {tail}")
        raise AssertionError(f"{len(mismatches)} pages did not match expected footer marker!")
    print(f"SUCCESS: Verified exact {actual} pages with 100% footer alignment (0 overflows).")


def main() -> None:
    html_out = Path("AIOps_Assignment/report/portfolio_70p.html")
    pdf_out = Path("AIOps_Assignment/AIOps_21Day_Internship_Portfolio.pdf")
    count = build_html(html_out)
    print(f"Compiled {count} HTML pages -> {html_out}")
    render_pdf(html_out, pdf_out)
    verify_pdf(pdf_out, 70)


if __name__ == "__main__":
    main()
