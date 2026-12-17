"""HTML/CSS styling and reusable layout helpers for the 70-page AIOps PDF."""
from __future__ import annotations

import base64
import html
from pathlib import Path
from typing import Iterable, Sequence

ROOT = Path("AIOps_Assignment")


def read_text(rel_path: str, max_lines: int | None = None, start_line: int = 1) -> str:
    p = ROOT / rel_path
    raw = p.read_bytes()
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        text = raw.decode("utf-16")
    else:
        text = raw.decode("utf-8-sig")
    lines = text.splitlines()
    if start_line > 1:
        lines = lines[start_line - 1 :]
    if max_lines is not None:
        lines = lines[:max_lines]
    return "\n".join(lines)


def img_data_uri(rel_path: str) -> str:
    data = (ROOT / rel_path).read_bytes()
    b64 = base64.b64encode(data).decode("ascii")
    return f"data:image/png;base64,{b64}"


def esc(text: str) -> str:
    return html.escape(text, quote=False)


def code_box(title: str, code: str, lang: str = "Python") -> str:
    return (
        f'<div class="code-wrap">'
        f'<div class="code-hdr"><span>{esc(title)}</span><span class="lang-tag">{esc(lang)}</span></div>'
        f'<pre class="code-body">{esc(code)}</pre>'
        f"</div>"
    )


def term_box(title: str, output: str) -> str:
    return (
        f'<div class="term-wrap">'
        f'<div class="term-hdr"><span>&#9654; {esc(title)}</span><span class="lang-tag">CAPTURED OUTPUT</span></div>'
        f'<pre class="term-body">{esc(output)}</pre>'
        f"</div>"
    )


def callout(title: str, body_html: str, kind: str = "info") -> str:
    return f'<div class="callout callout-{kind}"><div class="callout-title">{esc(title)}</div><div>{body_html}</div></div>'


def data_table(headers: Sequence[str], rows: Iterable[Sequence[str]], col_widths: Sequence[str] | None = None) -> str:
    ths = []
    for i, h in enumerate(headers):
        w = f' style="width:{col_widths[i]}"' if col_widths and i < len(col_widths) else ""
        ths.append(f"<th{w}>{esc(h)}</th>")
    trs = []
    for r in rows:
        tds = "".join(f"<td>{cell}</td>" for cell in r)
        trs.append(f"<tr>{tds}</tr>")
    return f'<table><thead><tr>{"".join(ths)}</tr></thead><tbody>{"".join(trs)}</tbody></table>'


def kpi_grid(items: Sequence[tuple[str, str, str]]) -> str:
    cards = []
    for val, lbl, sub in items:
        cards.append(
            f'<div class="kpi-card"><div class="kpi-val">{esc(val)}</div>'
            f'<div class="kpi-lbl">{esc(lbl)}</div><div class="kpi-sub">{esc(sub)}</div></div>'
        )
    return f'<div class="kpi-grid">{"".join(cards)}</div>'


def wrap_page(page_num: int, total_pages: int, section: str, title: str, body_html: str) -> str:
    return f"""
<section class="page" data-page="{page_num}">
  <header class="pg-hdr">
    <div class="hdr-left"><span class="badge">{esc(section)}</span> <span class="hdr-title">{esc(title)}</span></div>
    <div class="hdr-right">AIOps 21-Day Internship Portfolio</div>
  </header>
  <main class="pg-body">
    {body_html}
  </main>
  <footer class="pg-ftr">
    <span>UniPulse Campus Portal &bull; Simulated AIOps Lab Environment</span>
    <span>Page {page_num} of {total_pages}</span>
  </footer>
</section>
"""


CSS = """
@page { size: A4 portrait; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; font-family: 'Segoe UI', Arial, sans-serif; color: #1e293b; font-size: 9.6pt; line-height: 1.42; background: #ffffff; }
.page {
  width: 210mm;
  height: 296.5mm;
  padding: 11mm 13mm 10mm 13mm;
  page-break-after: always;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  background: #ffffff;
}
.page:last-child { page-break-after: auto; }
.pg-hdr {
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 2px solid #1e3a5f;
  padding-bottom: 5px;
  margin-bottom: 8px;
}
.hdr-left { display: flex; align-items: center; gap: 8px; }
.badge {
  background: #1e3a5f;
  color: #ffffff;
  font-size: 8pt;
  font-weight: 700;
  padding: 2px 7px;
  border-radius: 3px;
  letter-spacing: 0.4px;
}
.hdr-title { font-size: 10pt; font-weight: 700; color: #0f2942; }
.hdr-right { font-size: 8pt; color: #64748b; font-weight: 600; }
.pg-body { flex: 1; }
.pg-ftr {
  display: flex;
  justify-content: space-between;
  border-top: 1px solid #cbd5e1;
  padding-top: 5px;
  margin-top: 6px;
  font-size: 8pt;
  color: #64748b;
}
h1 { font-size: 16pt; color: #0f2942; margin: 0 0 6px 0; }
h2 { font-size: 12pt; color: #1e3a5f; margin: 8px 0 4px 0; border-left: 3.5px solid #2563eb; padding-left: 7px; }
h3 { font-size: 10.2pt; color: #1e293b; margin: 7px 0 3px 0; }
p { margin: 0 0 6px 0; text-align: justify; }
ul, ol { margin: 3px 0 6px 0; padding-left: 18px; }
li { margin-bottom: 2.5px; }
.two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.kpi-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin: 6px 0 8px 0; }
.kpi-card { background: #f8fafc; border: 1px solid #cbd5e1; border-top: 3px solid #2563eb; border-radius: 5px; padding: 6px 8px; }
.kpi-val { font-size: 13.5pt; font-weight: 700; color: #0f2942; }
.kpi-lbl { font-size: 8pt; font-weight: 700; color: #334155; }
.kpi-sub { font-size: 7.3pt; color: #64748b; }
table { width: 100%; border-collapse: collapse; margin: 5px 0 7px 0; font-size: 8.3pt; }
th { background: #1e3a5f; color: #ffffff; text-align: left; padding: 4.5px 6px; font-weight: 600; border: 1px solid #1e3a5f; }
td { padding: 4px 6px; border: 1px solid #cbd5e1; vertical-align: top; }
tr:nth-child(even) td { background: #f8fafc; }
.code-wrap, .term-wrap { border-radius: 5px; overflow: hidden; margin: 5px 0 7px 0; border: 1px solid #cbd5e1; }
.code-hdr { background: #e2e8f0; color: #0f172a; font-size: 8pt; font-weight: 700; padding: 3.5px 8px; display: flex; justify-content: space-between; }
.term-hdr { background: #1e293b; color: #e2e8f0; font-size: 8pt; font-weight: 700; padding: 3.5px 8px; display: flex; justify-content: space-between; }
.lang-tag { font-size: 7pt; opacity: 0.8; letter-spacing: 0.5px; }
.code-body { margin: 0; padding: 4.5px 7px; background: #f8fafc; color: #0f172a; font-family: Consolas, 'Courier New', monospace; font-size: 6.8pt; line-height: 1.22; white-space: pre-wrap; word-break: break-word; }
.term-body { margin: 0; padding: 4.5px 7px; background: #0f172a; color: #e2e8f0; font-family: Consolas, 'Courier New', monospace; font-size: 6.8pt; line-height: 1.22; white-space: pre-wrap; word-break: break-word; }
.callout { border-radius: 5px; padding: 6px 9px; margin: 5px 0 7px 0; font-size: 8.8pt; border-left: 4px solid #2563eb; background: #eff6ff; }
.callout-warn { border-left-color: #d97706; background: #fffbeb; }
.callout-ok { border-left-color: #059669; background: #ecfdf5; }
.callout-crit { border-left-color: #dc2626; background: #fef2f2; }
.callout-title { font-weight: 700; margin-bottom: 2px; color: #0f2942; font-size: 9pt; }
.chart-box { text-align: center; margin: 5px 0; }
.chart-box img { max-width: 100%; max-height: 132mm; border: 1px solid #cbd5e1; border-radius: 5px; }
.chart-cap { font-size: 8pt; color: #475569; margin-top: 3px; font-style: italic; }
.svg-box { margin: 5px 0 7px 0; }
.pill { display: inline-block; padding: 1px 6px; border-radius: 10px; font-size: 7.5pt; font-weight: 700; }
.pill-ok { background: #dcfce7; color: #166534; }
.pill-warn { background: #fef3c7; color: #92400e; }
.pill-crit { background: #fee2e2; color: #991b1b; }
/* Cover page */
.cover { background: linear-gradient(160deg, #0f2942 0%, #1e3a5f 58%, #1d4ed8 100%); color: #ffffff; justify-content: space-between; padding: 18mm 16mm; }
.cover-top { border-left: 5px solid #38bdf8; padding-left: 14px; margin-top: 8mm; }
.cover-kicker { font-size: 10pt; letter-spacing: 2px; color: #7dd3fc; font-weight: 700; text-transform: uppercase; }
.cover-title { font-size: 26pt; font-weight: 800; line-height: 1.15; margin: 8px 0 10px 0; color: #ffffff; }
.cover-sub { font-size: 12pt; color: #cbd5e1; max-width: 165mm; }
.cover-card { background: rgba(255,255,255,0.09); border: 1px solid rgba(255,255,255,0.22); border-radius: 8px; padding: 12px 14px; margin: 8mm 0; }
.cover-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px 18px; font-size: 9.5pt; }
.cover-lbl { color: #93c5fd; font-size: 8pt; font-weight: 700; text-transform: uppercase; }
.cover-val { color: #ffffff; font-weight: 600; margin-bottom: 4px; }
.cover-ftr { border-top: 1px solid rgba(255,255,255,0.25); padding-top: 8px; display: flex; justify-content: space-between; font-size: 8.5pt; color: #cbd5e1; }
"""
