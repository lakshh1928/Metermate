"""Inline SVG Technical Diagrams for the 70-Page AIOps Portfolio."""
from __future__ import annotations


def svg_day01_architecture() -> str:
    return """
<svg viewBox="0 0 820 330" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;background:#f8fafc;border:1px solid #cbd5e1;border-radius:8px;">
  <defs>
    <marker id="arr1" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
      <polygon points="0 0, 8 3, 0 6" fill="#334155"/>
    </marker>
  </defs>
  <text x="410" y="24" text-anchor="middle" font-family="Segoe UI, Arial" font-size="13" font-weight="bold" fill="#0f2942">UniPulse Campus Portal — 4-Tier Service &amp; 5-Stage AIOps Data-Flow Architecture</text>

  <!-- Tier 1: Sample Service -->
  <rect x="20" y="42" width="780" height="118" rx="8" fill="#eff6ff" stroke="#93c5fd" stroke-width="1.5"/>
  <text x="34" y="60" font-family="Segoe UI, Arial" font-size="11" font-weight="bold" fill="#1e40af">TARGET SERVICE TOPOLOGY (UniPulse Campus Portal — Simulated Lab)</text>

  <rect x="35" y="76" width="120" height="62" rx="6" fill="#ffffff" stroke="#2563eb" stroke-width="1.5"/>
  <text x="95" y="101" text-anchor="middle" font-family="Segoe UI, Arial" font-size="11" font-weight="bold" fill="#1e293b">api-gateway</text>
  <text x="95" y="118" text-anchor="middle" font-family="Segoe UI, Arial" font-size="9" fill="#475569">NGINX / TLS</text>

  <line x1="155" y1="107" x2="205" y2="88" stroke="#334155" stroke-width="1.4" marker-end="url(#arr1)"/>
  <line x1="155" y1="107" x2="205" y2="126" stroke="#334155" stroke-width="1.4" marker-end="url(#arr1)"/>

  <rect x="210" y="68" width="145" height="36" rx="5" fill="#ffffff" stroke="#0284c7" stroke-width="1.4"/>
  <text x="282" y="90" text-anchor="middle" font-family="Segoe UI, Arial" font-size="10.5" font-weight="bold" fill="#0f172a">auth-service (JWT)</text>

  <rect x="210" y="112" width="145" height="36" rx="5" fill="#ffffff" stroke="#0284c7" stroke-width="1.4"/>
  <text x="282" y="134" text-anchor="middle" font-family="Segoe UI, Arial" font-size="10.5" font-weight="bold" fill="#0f172a">course-reg-service</text>

  <rect x="400" y="90" width="145" height="44" rx="5" fill="#ffffff" stroke="#0284c7" stroke-width="1.4"/>
  <text x="472" y="116" text-anchor="middle" font-family="Segoe UI, Arial" font-size="10.5" font-weight="bold" fill="#0f172a">payment-service</text>
  <line x1="355" y1="130" x2="395" y2="112" stroke="#334155" stroke-width="1.4" marker-end="url(#arr1)"/>

  <rect x="605" y="70" width="170" height="36" rx="5" fill="#fef3c7" stroke="#d97706" stroke-width="1.5"/>
  <text x="690" y="92" text-anchor="middle" font-family="Segoe UI, Arial" font-size="10.5" font-weight="bold" fill="#92400e">postgres-primary (DB)</text>
  <rect x="605" y="113" width="170" height="34" rx="5" fill="#ecfdf5" stroke="#059669" stroke-width="1.5"/>
  <text x="690" y="134" text-anchor="middle" font-family="Segoe UI, Arial" font-size="10.5" font-weight="bold" fill="#065f46">redis-cache (Sessions)</text>

  <line x1="545" y1="104" x2="600" y2="88" stroke="#334155" stroke-width="1.4" marker-end="url(#arr1)"/>
  <line x1="355" y1="86" x2="600" y2="128" stroke="#334155" stroke-width="1.2" stroke-dasharray="4,3" marker-end="url(#arr1)"/>

  <!-- Tier 2: AIOps 5-Stage Pipeline -->
  <rect x="20" y="178" width="780" height="134" rx="8" fill="#f1f5f9" stroke="#94a3b8" stroke-width="1.5"/>
  <text x="34" y="198" font-family="Segoe UI, Arial" font-size="11" font-weight="bold" fill="#0f2942">5-STAGE AIOPS OBSERVABILITY &amp; RESPONSE PIPELINE</text>

  <g font-family="Segoe UI, Arial" text-anchor="middle">
    <rect x="36" y="216" width="128" height="76" rx="6" fill="#1e3a5f"/>
    <text x="100" y="242" font-size="11" font-weight="bold" fill="#ffffff">1. Data Collection</text>
    <text x="100" y="259" font-size="9.5" fill="#cbd5e1">Metrics, Logs,</text>
    <text x="100" y="273" font-size="9.5" fill="#cbd5e1">Traces &amp; Events</text>

    <line x1="164" y1="254" x2="188" y2="254" stroke="#334155" stroke-width="1.8" marker-end="url(#arr1)"/>

    <rect x="192" y="216" width="128" height="76" rx="6" fill="#1d4ed8"/>
    <text x="256" y="242" font-size="11" font-weight="bold" fill="#ffffff">2. Anomaly Detect</text>
    <text x="256" y="259" font-size="9.5" fill="#dbeafe">Z-Score, IQR,</text>
    <text x="256" y="273" font-size="9.5" fill="#dbeafe">Log Clustering</text>

    <line x1="320" y1="254" x2="344" y2="254" stroke="#334155" stroke-width="1.8" marker-end="url(#arr1)"/>

    <rect x="348" y="216" width="128" height="76" rx="6" fill="#7c3aed"/>
    <text x="412" y="242" font-size="11" font-weight="bold" fill="#ffffff">3. Alert &amp; Denoise</text>
    <text x="412" y="259" font-size="9.5" fill="#ede9fe">Duration, Dedup,</text>
    <text x="412" y="273" font-size="9.5" fill="#ede9fe">Inhibition Rules</text>

    <line x1="476" y1="254" x2="500" y2="254" stroke="#334155" stroke-width="1.8" marker-end="url(#arr1)"/>

    <rect x="504" y="216" width="128" height="76" rx="6" fill="#d97706"/>
    <text x="568" y="242" font-size="11" font-weight="bold" fill="#ffffff">4. Correlate &amp; RCA</text>
    <text x="568" y="259" font-size="9.5" fill="#fef3c7">Time-Window +</text>
    <text x="568" y="273" font-size="9.5" fill="#fef3c7">Topology Graph</text>

    <line x1="632" y1="254" x2="656" y2="254" stroke="#334155" stroke-width="1.8" marker-end="url(#arr1)"/>

    <rect x="660" y="216" width="124" height="76" rx="6" fill="#059669"/>
    <text x="722" y="242" font-size="11" font-weight="bold" fill="#ffffff">5. Remediate</text>
    <text x="722" y="259" font-size="9.5" fill="#d1fae5">Runbooks +</text>
    <text x="722" y="273" font-size="9.5" fill="#d1fae5">Human Approval</text>
  </g>
</svg>
"""


def svg_day05_signal_hierarchy() -> str:
    return """
<svg viewBox="0 0 820 190" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;background:#f8fafc;border:1px solid #cbd5e1;border-radius:8px;">
  <defs>
    <marker id="arr5" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
      <polygon points="0 0, 8 3, 0 6" fill="#475569"/>
    </marker>
  </defs>
  <text x="410" y="24" text-anchor="middle" font-family="Segoe UI, Arial" font-size="12.5" font-weight="bold" fill="#0f2942">Operational Signal Transformation: Metric vs Event vs Alert vs Incident</text>
  <g font-family="Segoe UI, Arial" text-anchor="middle">
    <rect x="24" y="48" width="170" height="114" rx="7" fill="#eff6ff" stroke="#2563eb" stroke-width="1.6"/>
    <text x="109" y="72" font-size="11.5" font-weight="bold" fill="#1e3a8a">METRIC (Continuous)</text>
    <text x="109" y="92" font-size="9.5" fill="#334155">Numeric gauge sampled</text>
    <text x="109" y="106" font-size="9.5" fill="#334155">every 60s (e.g.,</text>
    <text x="109" y="120" font-size="9.5" font-weight="bold" fill="#1e40af">db_pool_pct = 92.4%)</text>
    <text x="109" y="144" font-size="8.5" fill="#64748b">High volume, low context</text>

    <line x1="194" y1="105" x2="222" y2="105" stroke="#475569" stroke-width="1.8" marker-end="url(#arr5)"/>

    <rect x="226" y="48" width="170" height="114" rx="7" fill="#fef3c7" stroke="#d97706" stroke-width="1.6"/>
    <text x="311" y="72" font-size="11.5" font-weight="bold" fill="#92400e">EVENT (Discrete)</text>
    <text x="311" y="92" font-size="9.5" fill="#334155">Timestamped state</text>
    <text x="311" y="106" font-size="9.5" fill="#334155">change or error log</text>
    <text x="311" y="120" font-size="9.5" font-weight="bold" fill="#92400e">(Pool crossed 85%)</text>
    <text x="311" y="144" font-size="8.5" fill="#64748b">Informational record</text>

    <line x1="396" y1="105" x2="424" y2="105" stroke="#475569" stroke-width="1.8" marker-end="url(#arr5)"/>

    <rect x="428" y="48" width="170" height="114" rx="7" fill="#fee2e2" stroke="#dc2626" stroke-width="1.6"/>
    <text x="513" y="72" font-size="11.5" font-weight="bold" fill="#991b1b">ALERT (Actionable)</text>
    <text x="513" y="92" font-size="9.5" fill="#334155">Threshold sustained</text>
    <text x="513" y="106" font-size="9.5" fill="#334155">for N minutes; routed</text>
    <text x="513" y="120" font-size="9.5" font-weight="bold" fill="#991b1b">to dba-oncall</text>
    <text x="513" y="144" font-size="8.5" fill="#64748b">Requires human attention</text>

    <line x1="598" y1="105" x2="626" y2="105" stroke="#475569" stroke-width="1.8" marker-end="url(#arr5)"/>

    <rect x="630" y="48" width="166" height="114" rx="7" fill="#f3e8ff" stroke="#7c3aed" stroke-width="1.6"/>
    <text x="713" y="72" font-size="11.5" font-weight="bold" fill="#5b21b6">INCIDENT (Correlated)</text>
    <text x="713" y="92" font-size="9.5" fill="#334155">Bundled multi-service</text>
    <text x="713" y="106" font-size="9.5" fill="#334155">alerts &amp; root cause</text>
    <text x="713" y="120" font-size="9.5" font-weight="bold" fill="#5b21b6">(INC-2026-1203)</text>
    <text x="713" y="144" font-size="8.5" fill="#64748b">Single triage workflow</text>
  </g>
</svg>
"""


def svg_day09_alert_pipeline() -> str:
    return """
<svg viewBox="0 0 820 205" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;background:#f8fafc;border:1px solid #cbd5e1;border-radius:8px;">
  <defs>
    <marker id="arr9" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
      <polygon points="0 0, 8 3, 0 6" fill="#334155"/>
    </marker>
  </defs>
  <text x="410" y="24" text-anchor="middle" font-family="Segoe UI, Arial" font-size="12.5" font-weight="bold" fill="#0f2942">Day 09 Alert Noise-Reduction Funnel (Measured Run: 113 Raw Breaches → 3 Actionable Pages)</text>
  <g font-family="Segoe UI, Arial" text-anchor="middle">
    <rect x="20" y="50" width="145" height="118" rx="6" fill="#fee2e2" stroke="#dc2626" stroke-width="1.5"/>
    <text x="92" y="76" font-size="11" font-weight="bold" fill="#991b1b">Raw Breaches</text>
    <text x="92" y="108" font-size="22" font-weight="bold" fill="#b91c1c">113</text>
    <text x="92" y="130" font-size="9" fill="#7f1d1d">Per-minute static</text>
    <text x="92" y="144" font-size="9" fill="#7f1d1d">threshold triggers</text>

    <line x1="165" y1="109" x2="195" y2="109" stroke="#334155" stroke-width="1.8" marker-end="url(#arr9)"/>

    <rect x="199" y="50" width="150" height="118" rx="6" fill="#fef3c7" stroke="#d97706" stroke-width="1.5"/>
    <text x="274" y="76" font-size="11" font-weight="bold" fill="#92400e">Duration + Dedup</text>
    <text x="274" y="108" font-size="22" font-weight="bold" fill="#b45309">4</text>
    <text x="274" y="130" font-size="9" fill="#78350f">for: 2–5 min streaks</text>
    <text x="274" y="144" font-size="9" fill="#78350f">+ active-state grouping</text>

    <line x1="349" y1="109" x2="379" y2="109" stroke="#334155" stroke-width="1.8" marker-end="url(#arr9)"/>

    <rect x="383" y="50" width="160" height="118" rx="6" fill="#ede9fe" stroke="#7c3aed" stroke-width="1.5"/>
    <text x="463" y="76" font-size="11" font-weight="bold" fill="#5b21b6">Inhibition Gate</text>
    <text x="463" y="108" font-size="22" font-weight="bold" fill="#6d28d9">-1</text>
    <text x="463" y="130" font-size="9" fill="#4c1d95">ALT-DB-POOL suppresses</text>
    <text x="463" y="144" font-size="9" fill="#4c1d95">downstream ALT-LAT-HIGH</text>

    <line x1="543" y1="109" x2="573" y2="109" stroke="#334155" stroke-width="1.8" marker-end="url(#arr9)"/>

    <rect x="577" y="50" width="220" height="118" rx="6" fill="#dcfce7" stroke="#059669" stroke-width="1.8"/>
    <text x="687" y="74" font-size="11" font-weight="bold" fill="#065f46">Routed Pages (97.3% Cut)</text>
    <text x="687" y="102" font-size="22" font-weight="bold" fill="#047857">3</text>
    <text x="687" y="124" font-size="9" fill="#065f46">1. dba-oncall (CRITICAL)</text>
    <text x="687" y="138" font-size="9" fill="#065f46">2. payments-oncall (CRIT)</text>
    <text x="687" y="152" font-size="9" fill="#065f46">3. infra-ops (WARNING)</text>
  </g>
</svg>
"""


def svg_day10_correlation_timeline() -> str:
    return """
<svg viewBox="0 0 820 265" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;background:#f8fafc;border:1px solid #cbd5e1;border-radius:8px;">
  <text x="410" y="24" text-anchor="middle" font-family="Segoe UI, Arial" font-size="12.5" font-weight="bold" fill="#0f2942">Day 10 — Correlated Incident Timeline (INC-2026-1203: 188 Signals Bundled into 1 Episode)</text>

  <!-- Timeline Axis -->
  <line x1="150" y1="225" x2="780" y2="225" stroke="#334155" stroke-width="1.6"/>
  <g font-family="Segoe UI, Arial" font-size="9.5" fill="#475569" text-anchor="middle">
    <text x="170" y="244">13:15</text>
    <text x="290" y="244">13:20</text>
    <text x="410" y="244">13:25</text>
    <text x="530" y="244">13:35</text>
    <text x="650" y="244">13:45</text>
    <text x="760" y="244">13:50</text>
  </g>

  <!-- Swimlanes -->
  <g font-family="Segoe UI, Arial" font-size="10">
    <text x="18" y="72" font-weight="bold" fill="#92400e">postgres-primary</text>
    <text x="18" y="85" font-size="8.5" fill="#b45309">(ROOT CAUSE)</text>
    <rect x="170" y="54" width="490" height="36" rx="4" fill="#fef3c7" stroke="#d97706" stroke-width="1.4"/>
    <text x="415" y="76" text-anchor="middle" fill="#78350f" font-weight="bold">67 signals: db_pool_pct 85→100% + ERR_DB_POOL_EXHAUSTED (13:17–13:45)</text>

    <text x="18" y="128" font-weight="bold" fill="#1e40af">course-reg-service</text>
    <text x="18" y="141" font-size="8.5" fill="#475569">(SYMPTOM)</text>
    <rect x="182" y="110" width="478" height="36" rx="4" fill="#dbeafe" stroke="#2563eb" stroke-width="1.4"/>
    <text x="421" y="132" text-anchor="middle" fill="#1e3a8a" font-weight="bold">70 signals: P95 Latency spike to 1740ms + ERR_UPSTREAM_TIMEOUT</text>

    <text x="18" y="184" font-weight="bold" fill="#991b1b">payment-service</text>
    <text x="18" y="197" font-size="8.5" fill="#475569">(SYMPTOM)</text>
    <rect x="170" y="166" width="490" height="36" rx="4" fill="#fee2e2" stroke="#dc2626" stroke-width="1.4"/>
    <text x="415" y="188" text-anchor="middle" fill="#7f1d1d" font-weight="bold">51 signals: HTTP 5xx Error Rate 16.27% + ERR_PAYMENT_GATEWAY_504</text>
  </g>
</svg>
"""


def svg_day11_rca_tree() -> str:
    return """
<svg viewBox="0 0 820 295" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;background:#f8fafc;border:1px solid #cbd5e1;border-radius:8px;">
  <defs>
    <marker id="arr11" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
      <polygon points="0 0, 8 3, 0 6" fill="#475569"/>
    </marker>
  </defs>
  <text x="410" y="24" text-anchor="middle" font-family="Segoe UI, Arial" font-size="12.5" font-weight="bold" fill="#0f2942">Day 11 — Evidence-Ranked Root Cause Hypothesis Tree (INC-2026-1203)</text>

  <g font-family="Segoe UI, Arial" text-anchor="middle">
    <rect x="255" y="42" width="310" height="44" rx="6" fill="#1e3a5f"/>
    <text x="410" y="61" font-size="11" font-weight="bold" fill="#ffffff">Observed Outage: Portal 504s &amp; 1.74s P95 Latency</text>
    <text x="410" y="77" font-size="9" fill="#cbd5e1">13:15–13:45 UTC | 60,676 Failed Requests</text>

    <line x1="330" y1="86" x2="145" y2="128" stroke="#475569" stroke-width="1.5" marker-end="url(#arr11)"/>
    <line x1="410" y1="86" x2="410" y2="128" stroke="#475569" stroke-width="1.5" marker-end="url(#arr11)"/>
    <line x1="490" y1="86" x2="675" y2="128" stroke="#475569" stroke-width="1.5" marker-end="url(#arr11)"/>

    <!-- Hypothesis 1 -->
    <rect x="25" y="132" width="240" height="140" rx="7" fill="#dcfce7" stroke="#059669" stroke-width="2"/>
    <text x="145" y="153" font-size="11" font-weight="bold" fill="#065f46">H1: DB Pool Exhaustion [RANK #1]</text>
    <text x="145" y="170" font-size="9.5" font-weight="bold" fill="#047857">Confidence: HIGH (Strong Evidence)</text>
    <text x="145" y="190" font-size="9" fill="#1e293b">• db_pool_pct hit 100.0% (100/100)</text>
    <text x="145" y="205" font-size="9" fill="#1e293b">• 40 ERR_DB_POOL_EXHAUSTED logs</text>
    <text x="145" y="220" font-size="9" fill="#1e293b">• Both course-reg &amp; payment depend</text>
    <text x="145" y="234" font-size="9" fill="#1e293b">  directly on postgres-primary</text>
    <text x="145" y="256" font-size="8.5" font-weight="bold" fill="#065f46">Next: Inspect pg_stat_activity locks</text>

    <!-- Hypothesis 2 -->
    <rect x="290" y="132" width="240" height="140" rx="7" fill="#fef3c7" stroke="#d97706" stroke-width="1.5"/>
    <text x="410" y="153" font-size="11" font-weight="bold" fill="#92400e">H2: Retry Storm [RANK #2]</text>
    <text x="410" y="170" font-size="9.5" font-weight="bold" fill="#b45309">Confidence: MEDIUM (Contributing)</text>
    <text x="410" y="190" font-size="9" fill="#1e293b">• payment-service failed at 13:15</text>
    <text x="410" y="205" font-size="9" fill="#1e293b">  before DB pool reached 85% (13:17)</text>
    <text x="410" y="220" font-size="9" fill="#1e293b">• Circuit breaker half-open warnings</text>
    <text x="410" y="234" font-size="9" fill="#1e293b">• Client retries may amplify pool load</text>
    <text x="410" y="256" font-size="8.5" font-weight="bold" fill="#92400e">Next: Audit client retry backoff logs</text>

    <!-- Hypothesis 3 -->
    <rect x="555" y="132" width="240" height="140" rx="7" fill="#f1f5f9" stroke="#64748b" stroke-width="1.5"/>
    <text x="675" y="153" font-size="11" font-weight="bold" fill="#334155">H3: Network / Redis [RANK #3]</text>
    <text x="675" y="170" font-size="9.5" font-weight="bold" fill="#475569">Confidence: LOW (Unlikely Primary)</text>
    <text x="675" y="190" font-size="9" fill="#1e293b">• Redis errors flat across 8h window</text>
    <text x="675" y="205" font-size="9" fill="#1e293b">• Ingress RPS actually dropped (-55)</text>
    <text x="675" y="220" font-size="9" fill="#1e293b">  rather than external DDoS spike</text>
    <text x="675" y="234" font-size="9" fill="#1e293b">• No packet-drop alerts triggered</text>
    <text x="675" y="256" font-size="8.5" font-weight="bold" fill="#475569">Next: Verify NIC rx_dropped counters</text>
  </g>
</svg>
"""


def svg_day13_runbook_flow() -> str:
    return """
<svg viewBox="0 0 820 220" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;background:#f8fafc;border:1px solid #cbd5e1;border-radius:8px;">
  <defs>
    <marker id="arr13" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
      <polygon points="0 0, 8 3, 0 6" fill="#334155"/>
    </marker>
  </defs>
  <text x="410" y="24" text-anchor="middle" font-family="Segoe UI, Arial" font-size="12.5" font-weight="bold" fill="#0f2942">Day 13 — Safe Runbook Execution, Validation &amp; Stop/Rollback Workflow</text>
  <g font-family="Segoe UI, Arial" text-anchor="middle">
    <rect x="20" y="55" width="130" height="58" rx="6" fill="#fee2e2" stroke="#dc2626" stroke-width="1.5"/>
    <text x="85" y="80" font-size="10.5" font-weight="bold" fill="#991b1b">1. Alert Trigger</text>
    <text x="85" y="96" font-size="9" fill="#7f1d1d">ALT-DB-POOL &gt;= 85%</text>

    <line x1="150" y1="84" x2="178" y2="84" stroke="#334155" stroke-width="1.6" marker-end="url(#arr13)"/>

    <rect x="182" y="55" width="145" height="58" rx="6" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
    <text x="254" y="80" font-size="10.5" font-weight="bold" fill="#1e40af">2. Read-Only Validate</text>
    <text x="254" y="96" font-size="9" fill="#1e3a8a">Check idle_in_tx &gt;= 5</text>

    <line x1="327" y1="84" x2="355" y2="84" stroke="#334155" stroke-width="1.6" marker-end="url(#arr13)"/>
    <line x1="254" y1="113" x2="254" y2="148" stroke="#dc2626" stroke-width="1.5" marker-end="url(#arr13)"/>

    <rect x="172" y="152" width="165" height="48" rx="6" fill="#fef3c7" stroke="#d97706" stroke-width="1.5"/>
    <text x="254" y="173" font-size="10" font-weight="bold" fill="#92400e">STOP CONDITION</text>
    <text x="254" y="188" font-size="8.5" fill="#78350f">If &lt; 5 idle: Escalate L2 DBA</text>

    <rect x="359" y="55" width="150" height="58" rx="6" fill="#dcfce7" stroke="#059669" stroke-width="1.5"/>
    <text x="434" y="80" font-size="10.5" font-weight="bold" fill="#065f46">3. Safe Action (Dry/Gate)</text>
    <text x="434" y="96" font-size="9" fill="#047857">Terminate stale &gt;120s</text>

    <line x1="509" y1="84" x2="537" y2="84" stroke="#334155" stroke-width="1.6" marker-end="url(#arr13)"/>

    <rect x="541" y="55" width="125" height="58" rx="6" fill="#ede9fe" stroke="#7c3aed" stroke-width="1.5"/>
    <text x="603" y="80" font-size="10.5" font-weight="bold" fill="#5b21b6">4. Post-Verify</text>
    <text x="603" y="96" font-size="9" fill="#4c1d95">Pool &lt; 75%?</text>

    <line x1="666" y1="84" x2="694" y2="84" stroke="#334155" stroke-width="1.6" marker-end="url(#arr13)"/>
    <line x1="603" y1="113" x2="603" y2="148" stroke="#dc2626" stroke-width="1.5" marker-end="url(#arr13)"/>

    <rect x="518" y="152" width="170" height="48" rx="6" fill="#fee2e2" stroke="#dc2626" stroke-width="1.5"/>
    <text x="603" y="173" font-size="10" font-weight="bold" fill="#991b1b">ROLLBACK / ESCALATE</text>
    <text x="603" y="188" font-size="8.5" fill="#7f1d1d">Enable breaker + Page DBA</text>

    <rect x="698" y="55" width="102" height="58" rx="6" fill="#059669"/>
    <text x="749" y="81" font-size="10.5" font-weight="bold" fill="#ffffff">5. Resolved</text>
    <text x="749" y="97" font-size="9" fill="#d1fae5">Audit Log</text>
  </g>
</svg>
"""


def svg_day14_ai_guardrail() -> str:
    return """
<svg viewBox="0 0 820 175" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;background:#f8fafc;border:1px solid #cbd5e1;border-radius:8px;">
  <defs>
    <marker id="arr14" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
      <polygon points="0 0, 8 3, 0 6" fill="#334155"/>
    </marker>
  </defs>
  <text x="410" y="23" text-anchor="middle" font-family="Segoe UI, Arial" font-size="12" font-weight="bold" fill="#0f2942">Day 14 — Grounded AI Incident Summarisation &amp; Source Verification Guardrail</text>
  <g font-family="Segoe UI, Arial" text-anchor="middle">
    <rect x="20" y="45" width="150" height="96" rx="6" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
    <text x="95" y="72" font-size="10.5" font-weight="bold" fill="#1e40af">1. PII-Scrubbed JSON</text>
    <text x="95" y="90" font-size="9" fill="#334155">Correlated Incident +</text>
    <text x="95" y="104" font-size="9" fill="#334155">Paged Alerts Only</text>
    <text x="95" y="122" font-size="8.5" fill="#059669">Zero secrets/tokens</text>

    <line x1="170" y1="93" x2="202" y2="93" stroke="#334155" stroke-width="1.6" marker-end="url(#arr14)"/>

    <rect x="206" y="45" width="160" height="96" rx="6" fill="#f3e8ff" stroke="#7c3aed" stroke-width="1.5"/>
    <text x="286" y="72" font-size="10.5" font-weight="bold" fill="#5b21b6">2. Grounded Prompt</text>
    <text x="286" y="90" font-size="9" fill="#334155">Strict citation rule:</text>
    <text x="286" y="104" font-size="9" fill="#334155">mark gaps UNVERIFIED</text>
    <text x="286" y="122" font-size="8.5" fill="#5b21b6">1,856-char context</text>

    <line x1="366" y1="93" x2="398" y2="93" stroke="#334155" stroke-width="1.6" marker-end="url(#arr14)"/>

    <rect x="402" y="45" width="175" height="96" rx="6" fill="#fef3c7" stroke="#d97706" stroke-width="1.5"/>
    <text x="489" y="72" font-size="10.5" font-weight="bold" fill="#92400e">3. Claim Verifier</text>
    <text x="489" y="90" font-size="9" fill="#334155">Programmatic check vs</text>
    <text x="489" y="104" font-size="9" fill="#334155">ground-truth JSON fields</text>
    <text x="489" y="122" font-size="8.5" font-weight="bold" fill="#b45309">3/3 Claims VERIFIED</text>

    <line x1="577" y1="93" x2="609" y2="93" stroke="#334155" stroke-width="1.6" marker-end="url(#arr14)"/>

    <rect x="613" y="45" width="185" height="96" rx="6" fill="#dcfce7" stroke="#059669" stroke-width="1.5"/>
    <text x="705" y="72" font-size="10.5" font-weight="bold" fill="#065f46">4. SRE Triage Brief</text>
    <text x="705" y="90" font-size="9" fill="#334155">Verified summary +</text>
    <text x="705" y="104" font-size="9" fill="#334155">3 diagnostic questions</text>
    <text x="705" y="122" font-size="8.5" fill="#047857">Human reviewer sign-off</text>
  </g>
</svg>
"""


def svg_day17_governance_gate() -> str:
    return """
<svg viewBox="0 0 820 220" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;background:#f8fafc;border:1px solid #cbd5e1;border-radius:8px;">
  <defs>
    <marker id="arr17" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
      <polygon points="0 0, 8 3, 0 6" fill="#334155"/>
    </marker>
  </defs>
  <text x="410" y="23" text-anchor="middle" font-family="Segoe UI, Arial" font-size="12.5" font-weight="bold" fill="#0f2942">Day 17 — AIOps Governance &amp; Human-in-the-Loop (HITL) Remediation Gate</text>

  <g font-family="Segoe UI, Arial" text-anchor="middle">
    <rect x="22" y="72" width="150" height="72" rx="6" fill="#1e3a5f"/>
    <text x="97" y="102" font-size="11" font-weight="bold" fill="#ffffff">AIOps Recommendation</text>
    <text x="97" y="120" font-size="9" fill="#cbd5e1">PII-Redacted + Logged</text>

    <line x1="172" y1="108" x2="210" y2="108" stroke="#334155" stroke-width="1.6" marker-end="url(#arr17)"/>

    <rect x="214" y="64" width="155" height="88" rx="6" fill="#fef3c7" stroke="#d97706" stroke-width="1.6"/>
    <text x="291" y="92" font-size="10.5" font-weight="bold" fill="#92400e">Risk Classification</text>
    <text x="291" y="110" font-size="9" fill="#78350f">Read-Only / Low Risk</text>
    <text x="291" y="126" font-size="9" fill="#78350f">vs Stateful / Destructive</text>

    <line x1="369" y1="84" x2="435" y2="62" stroke="#059669" stroke-width="1.6" marker-end="url(#arr17)"/>
    <line x1="369" y1="132" x2="435" y2="156" stroke="#dc2626" stroke-width="1.6" marker-end="url(#arr17)"/>

    <!-- Auto Tier -->
    <rect x="440" y="38" width="355" height="68" rx="6" fill="#dcfce7" stroke="#059669" stroke-width="1.5"/>
    <text x="617" y="58" font-size="10.5" font-weight="bold" fill="#065f46">TIER 1 — AUTO-ALLOWED (No State Mutation)</text>
    <text x="617" y="75" font-size="9" fill="#1e293b">Log parsing, anomaly scoring, alert deduplication, Slack/email</text>
    <text x="617" y="90" font-size="9" fill="#1e293b">digest, read-only health checks, draft AI summary generation</text>

    <!-- Human Approved Tier -->
    <rect x="440" y="122" width="355" height="78" rx="6" fill="#fee2e2" stroke="#dc2626" stroke-width="1.6"/>
    <text x="617" y="142" font-size="10.5" font-weight="bold" fill="#991b1b">TIER 2 — MANDATORY HUMAN APPROVAL GATE</text>
    <text x="617" y="159" font-size="9" fill="#1e293b">Terminating DB sessions (pg_terminate_backend), service restarts,</text>
    <text x="617" y="173" font-size="9" fill="#1e293b">autoscaling changes, firewall/auth blocks, log deletion, rollbacks</text>
    <text x="617" y="189" font-size="8.5" font-weight="bold" fill="#b91c1c">Requires Named SRE Ticket Approval + Immutable Audit Trail</text>
  </g>
</svg>
"""


def svg_day18_integrated_pipeline() -> str:
    return """
<svg viewBox="0 0 820 225" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;background:#f8fafc;border:1px solid #cbd5e1;border-radius:8px;">
  <defs>
    <marker id="arr18" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
      <polygon points="0 0, 8 3, 0 6" fill="#334155"/>
    </marker>
  </defs>
  <text x="410" y="23" text-anchor="middle" font-family="Segoe UI, Arial" font-size="12.5" font-weight="bold" fill="#0f2942">Day 18 — Integrated End-to-End Pipeline Architecture (UniPulse AIOps Lite v1.0)</text>
  <g font-family="Segoe UI, Arial" text-anchor="middle">
    <rect x="18" y="48" width="132" height="106" rx="6" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
    <text x="84" y="70" font-size="10.5" font-weight="bold" fill="#1e40af">1. Ingest &amp; Prep</text>
    <text x="84" y="90" font-size="9" fill="#334155">480 metric rows</text>
    <text x="84" y="104" font-size="9" fill="#334155">2,400 raw logs</text>
    <text x="84" y="122" font-size="8.5" fill="#0284c7">ffill/bfill NaN</text>
    <text x="84" y="136" font-size="8.5" fill="#0284c7">imputation</text>

    <line x1="150" y1="101" x2="176" y2="101" stroke="#334155" stroke-width="1.6" marker-end="url(#arr18)"/>

    <rect x="180" y="48" width="140" height="106" rx="6" fill="#fef3c7" stroke="#d97706" stroke-width="1.5"/>
    <text x="250" y="70" font-size="10.5" font-weight="bold" fill="#92400e">2. IQR + Hysteresis</text>
    <text x="250" y="90" font-size="9" fill="#334155">Healthy Q1–Q3 base</text>
    <text x="250" y="104" font-size="9" fill="#334155">k = 2.5 IQR fence</text>
    <text x="250" y="122" font-size="8.5" fill="#b45309">2-window hysteresis</text>
    <text x="250" y="136" font-size="8.5" fill="#b45309">cuts single-tick FPs</text>

    <line x1="320" y1="101" x2="346" y2="101" stroke="#334155" stroke-width="1.6" marker-end="url(#arr18)"/>

    <rect x="350" y="48" width="140" height="106" rx="6" fill="#f3e8ff" stroke="#7c3aed" stroke-width="1.5"/>
    <text x="420" y="70" font-size="10.5" font-weight="bold" fill="#5b21b6">3. Correlate</text>
    <text x="420" y="90" font-size="9" fill="#334155">5-min episode gap</text>
    <text x="420" y="104" font-size="9" fill="#334155">48 triggers → 2 eps</text>
    <text x="420" y="122" font-size="8.5" fill="#6d28d9">Topology graph</text>
    <text x="420" y="136" font-size="8.5" fill="#6d28d9">root candidate</text>

    <line x1="490" y1="101" x2="516" y2="101" stroke="#334155" stroke-width="1.6" marker-end="url(#arr18)"/>

    <rect x="520" y="48" width="135" height="106" rx="6" fill="#fee2e2" stroke="#dc2626" stroke-width="1.5"/>
    <text x="587" y="70" font-size="10.5" font-weight="bold" fill="#991b1b">4. Alert &amp; Summary</text>
    <text x="587" y="90" font-size="9" fill="#334155">2 paged bundles</text>
    <text x="587" y="104" font-size="9" fill="#334155">Verified JSON claims</text>
    <text x="587" y="122" font-size="8.5" fill="#b91c1c">Execution time:</text>
    <text x="587" y="136" font-size="8.5" font-weight="bold" fill="#b91c1c">17.54 ms</text>

    <line x1="655" y1="101" x2="681" y2="101" stroke="#334155" stroke-width="1.6" marker-end="url(#arr18)"/>

    <rect x="685" y="48" width="118" height="106" rx="6" fill="#dcfce7" stroke="#059669" stroke-width="1.5"/>
    <text x="744" y="70" font-size="10.5" font-weight="bold" fill="#065f46">5. Runbook Gate</text>
    <text x="744" y="90" font-size="9" fill="#334155">RB-01 / RB-02</text>
    <text x="744" y="104" font-size="9" fill="#334155">Dry-run preview</text>
    <text x="744" y="122" font-size="8.5" fill="#047857">HITL Sign-Off</text>
    <text x="744" y="136" font-size="8.5" fill="#047857">Audit JSON</text>

    <!-- Bottom bar -->
    <rect x="18" y="172" width="785" height="36" rx="5" fill="#0f2942"/>
    <text x="410" y="194" font-size="10" fill="#e2e8f0">Measured End-to-End Throughput: 2,880 telemetry signals processed in 17.54 ms | F1 = 0.987 (Outage/Missing/Noisy), 1.000 (Normal)</text>
  </g>
</svg>
"""


def svg_day20_capstone_topology() -> str:
    return """
<svg viewBox="0 0 820 195" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;background:#f8fafc;border:1px solid #cbd5e1;border-radius:8px;">
  <text x="410" y="23" text-anchor="middle" font-family="Segoe UI, Arial" font-size="12.5" font-weight="bold" fill="#0f2942">Day 20 — UniPulse AIOps Lite v1.0 Reproducible Capstone Repository Map</text>
  <g font-family="Segoe UI, Arial">
    <rect x="24" y="42" width="180" height="132" rx="6" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
    <text x="114" y="64" text-anchor="middle" font-size="11" font-weight="bold" fill="#1e40af">data/ (Inputs)</text>
    <text x="36" y="84" font-size="9.5" fill="#1e293b">• raw_unipulse.log (2,400)</text>
    <text x="36" y="101" font-size="9.5" fill="#1e293b">• parsed_logs.csv</text>
    <text x="36" y="118" font-size="9.5" fill="#1e293b">• service_metrics.csv (480)</text>
    <text x="36" y="135" font-size="9.5" fill="#1e293b">• capacity_90d.csv (90d)</text>
    <text x="36" y="152" font-size="9.5" fill="#1e293b">• host_checks_input.csv</text>

    <rect x="224" y="42" width="185" height="132" rx="6" fill="#fef3c7" stroke="#d97706" stroke-width="1.5"/>
    <text x="316" y="64" text-anchor="middle" font-size="11" font-weight="bold" fill="#92400e">src/ (16 Modules)</text>
    <text x="236" y="84" font-size="9.5" fill="#1e293b">• day04_log_parser.py</text>
    <text x="236" y="101" font-size="9.5" fill="#1e293b">• day08_anomaly_detection.py</text>
    <text x="236" y="118" font-size="9.5" fill="#1e293b">• day09_alert_engine.py</text>
    <text x="236" y="135" font-size="9.5" fill="#1e293b">• day10_event_correlator.py</text>
    <text x="236" y="152" font-size="9.5" fill="#1e293b">• day18_aiops_pipeline.py</text>

    <rect x="429" y="42" width="180" height="132" rx="6" fill="#dcfce7" stroke="#059669" stroke-width="1.5"/>
    <text x="519" y="64" text-anchor="middle" font-size="11" font-weight="bold" fill="#065f46">tests/ &amp; outputs/</text>
    <text x="441" y="84" font-size="9.5" fill="#1e293b">• test_health_check.py (5/5)</text>
    <text x="441" y="101" font-size="9.5" fill="#1e293b">• day14_summary.json</text>
    <text x="441" y="118" font-size="9.5" fill="#1e293b">• day16_slo.json</text>
    <text x="441" y="135" font-size="9.5" fill="#1e293b">• day18_pipeline_output.json</text>
    <text x="441" y="152" font-size="9.5" fill="#1e293b">• day19_eval_results.json</text>

    <rect x="629" y="42" width="167" height="132" rx="6" fill="#f3e8ff" stroke="#7c3aed" stroke-width="1.5"/>
    <text x="712" y="64" text-anchor="middle" font-size="11" font-weight="bold" fill="#5b21b6">Deliverables</text>
    <text x="641" y="84" font-size="9.5" fill="#1e293b">• 6 Matplotlib PNG Charts</text>
    <text x="641" y="101" font-size="9.5" fill="#1e293b">• README.md Setup Guide</text>
    <text x="641" y="118" font-size="9.5" fill="#1e293b">• 21-Day Excel Tracker</text>
    <text x="641" y="135" font-size="9.5" fill="#1e293b">• 70-Page Portfolio PDF</text>
    <text x="641" y="152" font-size="9.5" fill="#1e293b">• 8-Slide Exec Deck</text>
  </g>
</svg>
"""
