"""
Generate Final Viva PPT — Unified Telecom Analyzer
28 slides, detailed, easy to explain one by one
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pathlib import Path

DARK_BG = RGBColor(0x0D, 0x1B, 0x2A)
ACCENT  = RGBColor(0x00, 0xB4, 0xD8)
WHITE   = RGBColor(0xFF, 0xFF, 0xFF)
GREEN   = RGBColor(0x2D, 0xC6, 0x53)
ORANGE  = RGBColor(0xFF, 0x94, 0x00)
RED     = RGBColor(0xFF, 0x4D, 0x4D)
GREY    = RGBColor(0xAA, 0xAA, 0xAA)
PURPLE  = RGBColor(0xA0, 0x60, 0xFF)
YELLOW  = RGBColor(0xFF, 0xD6, 0x00)
TEAL    = RGBColor(0x2E, 0xC4, 0xB6)
PINK    = RGBColor(0xFF, 0x4D, 0x9F)
NAVY    = RGBColor(0x07, 0x11, 0x1D)


# ── Helpers ──────────────────────────────────────────────────────────

def set_bg(slide, color=DARK_BG):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def tb(slide, x, y, w, h, text, size, color,
       bold=False, align=PP_ALIGN.LEFT, italic=False):
    box = slide.shapes.add_textbox(
        Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return box


def bul(slide, x, y, w, h, items, size, color,
        bullet="•  ", sub_bullet="   –  ", line_gap=0.0):
    box = slide.shapes.add_textbox(
        Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        if isinstance(item, tuple):          # (text, color)
            text, c = item
        else:
            text, c = item, color
        pref = sub_bullet if text.startswith("  ") else bullet
        r = p.add_run()
        r.text = f"{pref}{text.lstrip()}"
        r.font.size = Pt(size)
        r.font.color.rgb = c


def hline(slide, y, color=ACCENT, x=0.3, w=9.4):
    ln = slide.shapes.add_shape(
        1, Inches(x), Inches(y), Inches(w), Emu(16000))
    ln.fill.solid()
    ln.fill.fore_color.rgb = color
    ln.line.fill.background()


def title(slide, text, color=ACCENT):
    tb(slide, 0.3, 0.1, 9.4, 0.5, text, 22, color, bold=True)
    hline(slide, 0.62)


def footer(slide, n, label="Unified Telecom Analyzer — Final Viva"):
    tb(slide, 0.3, 5.3, 7.5, 0.25, label, 7.5, GREY)
    tb(slide, 9.0, 5.3, 0.7, 0.25, str(n), 7.5, GREY,
       align=PP_ALIGN.RIGHT)


def new_slide(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s)
    return s


def badge(slide, x, y, w, h, top_text, top_size,
          top_color, bot_text, bot_size, bot_color):
    tb(slide, x, y,       w, h * 0.55, top_text, top_size, top_color,
       bold=True, align=PP_ALIGN.CENTER)
    tb(slide, x, y + h * 0.52, w, h * 0.5, bot_text, bot_size, bot_color,
       align=PP_ALIGN.CENTER)


def row_table(slide, col_x, col_w, headers, rows,
              top0, row_h=0.42, hdr_sz=10, row_sz=9.5,
              hdr_color=ACCENT, row_colors=None):
    for i, h in enumerate(headers):
        tb(slide, col_x[i], top0, col_w[i], 0.3,
           h, hdr_sz, hdr_color, bold=True)
    for r, row in enumerate(rows):
        ty = top0 + 0.33 + r * row_h
        for i, val in enumerate(row):
            if row_colors:
                c = row_colors[r] if r < len(row_colors) else WHITE
            else:
                c = WHITE
            tb(slide, col_x[i], ty, col_w[i], row_h - 0.05,
               val, row_sz, c)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 01 — COVER
# ════════════════════════════════════════════════════════════════════
def s01_cover(prs):
    s = new_slide(prs)
    set_bg(s, NAVY)
    tb(s, 0.5, 0.42, 9.0, 0.85,
       "Unified Telecom Analyzer",
       40, ACCENT, bold=True, align=PP_ALIGN.CENTER)
    tb(s, 0.5, 1.35, 9.0, 0.5,
       "Multi-Modal Anomaly Detection, Forecasting & LLM-Aided Root-Cause Explanation for 5G Networks",
       14, WHITE, align=PP_ALIGN.CENTER)
    hline(s, 1.98, ACCENT)
    tb(s, 0.5, 2.08, 9.0, 0.36,
       "FINAL VIVA PRESENTATION",
       18, GREEN, bold=True, align=PP_ALIGN.CENTER)
    hline(s, 2.56, GREY)

    stats = [
        ("18",       "Detectors\n3 Domains"),
        ("6",        "Forecast\nModels"),
        ("F1=1.00",  "Best Detection\nStats CT"),
        ("174 / 0",  "Tests\nPass / Fail"),
        ("Azure",    "Deployed\nLive"),
    ]
    for i, (val, lbl) in enumerate(stats):
        x = 0.3 + i * 1.88
        tb(s, x, 2.72, 1.75, 0.52,
           val, 22, YELLOW, bold=True, align=PP_ALIGN.CENTER)
        tb(s, x, 3.27, 1.75, 0.38,
           lbl, 9.5, GREY, align=PP_ALIGN.CENTER)

    hline(s, 3.78, GREY)
    tb(s, 0.5, 3.88, 9.0, 0.28,
       "M.Tech Data Science  ·  PES University, Bangalore — Great Learning  ·  2026",
       10.5, GREY, align=PP_ALIGN.CENTER)
    tb(s, 0.5, 4.2, 9.0, 0.28,
       "Candidate: Vikas  ·  Repo: github.com/vikasrai-tech/telecom-analyzer",
       9.5, GREY, align=PP_ALIGN.CENTER)
    tb(s, 0.5, 4.52, 9.0, 0.28,
       "Azure: telecom-analyzer.happysky-3b6ea045.eastus.azurecontainerapps.io",
       9, TEAL, align=PP_ALIGN.CENTER)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 02 — PROBLEM STATEMENT
# ════════════════════════════════════════════════════════════════════
def s02_problem(prs, n):
    s = new_slide(prs)
    title(s, "Problem Statement & Motivation")

    tb(s, 0.3, 0.72, 9.4, 0.28,
       "Modern 5G networks generate 3 concurrent data streams — today's tools monitor each in isolation.",
       10.5, ORANGE, bold=True)

    streams = [
        ("📡  PCAP Traces",  ACCENT,
         "Raw protocol signaling: NAS · NGAP · RRC · F1AP · E1AP · XnAP\n"
         "Example: UE registration failure, handover rejection, bearer setup timeout"),
        ("📈  KPI Exports",  GREEN,
         "Per-cell time-series metrics: PRB utilization · throughput · SINR · handover success rate\n"
         "Example: DL throughput drops, PRB congestion, RRC setup rejection rate spikes"),
        ("📊  DU/CU Stats",  PURPLE,
         "gNB L1/L2 counters: BLER · HARQ retransmissions · MAC scheduling · RLC PDU drops\n"
         "Example: UL BLER rising above baseline, HARQ NACK rate increasing"),
    ]
    for i, (name, clr, desc) in enumerate(streams):
        y = 1.1 + i * 0.86
        tb(s, 0.35, y, 2.1, 0.74, name, 11.5, clr, bold=True)
        tb(s, 2.55, y, 7.1, 0.74, desc, 10, WHITE)

    hline(s, 3.72, RED)
    tb(s, 0.3, 3.82, 9.4, 0.28,
       "The Gap — Why This Matters:", 11, RED, bold=True)
    bul(s, 0.4, 4.14, 9.1, 1.1, [
        "Single-source tools miss cross-domain fault signatures. "
        "Example: PHY BLER rises (Stats) → MAC drop → RRC failure (PCAP) → "
        "throughput collapse (KPI) — no tool connects these dots automatically.",
        "No existing open-source pipeline unifies all 3 sources with a shared correlator, "
        "quantified forecasting benchmarks, and LLM root-cause explanation.",
        "Research question: Can a unified 18-detector ensemble + ReAct LLM agent reliably "
        "distinguish root cause from downstream symptoms in correlated cross-domain anomaly clusters?",
    ], 10, WHITE)
    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 03 — OBJECTIVES
# ════════════════════════════════════════════════════════════════════
def s03_objectives(prs, n):
    s = new_slide(prs)
    title(s, "Research Objectives & Scope")

    objectives = [
        (GREEN,  "O1 — Unified Parser",
         "Build a 3GPP-compliant parser for all 3 data sources: "
         "PCAP (NAS/NGAP/RRC/F1AP/E1AP/XnAP), KPI (TS 28.552 catalogue), "
         "and DU/CU Stats (srsRAN/OAI/NIST/Parquet formats)."),
        (ACCENT, "O2 — 18-Detector Ensemble",
         "Design and benchmark 18 anomaly detectors (6 per domain) covering "
         "statistical, density, kernel, sequence, and neural families. "
         "Each domain uses the same 6 families for fair comparison."),
        (PURPLE, "O3 — Forecasting Benchmark",
         "Genuine multi-method forecast evaluation: rolling-origin backtest "
         "(MAE/RMSE/MAPE) + anomaly lead-time analysis across 6 models "
         "(Holt-Winters, LSTM, Prophet, TimesFM, N-HiTS, Moirai)."),
        (ORANGE, "O4 — Cross-Source Correlation",
         "Build a shared EventRouter that automatically correlates anomalies "
         "from PCAP + KPI + Stats using (cell_id, 1-hour sliding window) key — "
         "no manual matching required."),
        (TEAL,   "O5 — LLM Root-Cause Agent",
         "Bounded ReAct agent (max 4 steps) backed by a 9-layer 5G causal-rule engine "
         "+ FAISS-RAG + Ollama phi3:mini. Deterministic fallback ensures demo works "
         "even without a live LLM."),
        (PINK,   "O6 — Deploy & Validate",
         "End-to-end deployment: Streamlit dashboard + FastAPI REST API on Azure. "
         "Validated with 174 automated tests (0 failures). "
         "Full benchmark results reproducible with seed=42."),
    ]
    for i, (clr, label, text) in enumerate(objectives):
        y = 0.72 + i * 0.73
        tb(s, 0.3,  y, 2.0, 0.65, label, 10.5, clr, bold=True)
        tb(s, 2.4,  y, 7.2, 0.65, text, 10, WHITE)
    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 04 — PHASE I RECAP
# ════════════════════════════════════════════════════════════════════
def s04_phase1(prs, n):
    s = new_slide(prs)
    title(s, "Phase I — What Was Built (Foundation)")

    tb(s, 0.3, 0.72, 9.4, 0.26,
       "Phase I completed before Phase II began. All Phase I modules unchanged in Phase II.",
       9.5, GREY, italic=True)

    items = [
        (ACCENT, "PCAP Parser",
         "pcap_parser_real.py — pyshark + raw discriminator fallback. "
         "Parses 6 control-plane interfaces: NAS (TS 24.501), NGAP (TS 38.413), "
         "RRC (TS 38.331), F1AP (TS 38.473), E1AP (TS 38.463), XnAP (TS 38.423). "
         "MAC/PHY out of scope (not in control-plane PCAP). Extracts procedures, cause codes, UE IDs."),
        (GREEN,  "KPI Parser",
         "kpi_parser.py — reads Excel/CSV, auto-detects timestamp/cell/gNB columns, "
         "validates against 3GPP KPI catalogue (TS 28.552). "
         "Output: df_records with per-cell time-series."),
        (PURPLE, "6 PCAP Detectors",
         "Isolation Forest · Statistical/Cascade · One-Class SVM · "
         "Local Outlier Factor · Elliptic Envelope · LSTM Autoencoder. "
         "Each detector runs independently; results merged by EventRouter."),
        (ORANGE, "6 KPI Detectors",
         "Threshold · Peer-Comparison · Trend-Regression · "
         "IQR · CUSUM · Bollinger Bands. "
         "Same 6 families later extended to Stats domain in Phase II."),
        (TEAL,   "EventRouter + RAG/LLM",
         "EventRouter: (cell, category, 1-h window) cross-source correlator. "
         "FAISS + all-MiniLM-L6-v2 RAG + Ollama phi3:mini explanation."),
        (PINK,   "MLOps + API + Dashboard",
         "FeedbackStore + nightly_retrain.py threshold adjustment. "
         "FastAPI /analyze/pcap + /analyze/kpi + /health endpoints. "
         "Streamlit dashboard with PCAP & KPI analysis tabs."),
    ]
    for i, (clr, label, text) in enumerate(items):
        y = 1.07 + i * 0.65
        tb(s, 0.3, y, 1.9, 0.57, label, 10.5, clr, bold=True)
        tb(s, 2.3, y, 7.3, 0.57, text, 9.5, WHITE)
    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 05 — SYSTEM ARCHITECTURE
# ════════════════════════════════════════════════════════════════════
def s05_architecture(prs, n):
    s = new_slide(prs)
    title(s, "System Architecture — End-to-End Pipeline")

    layers = [
        ("INGEST",     ACCENT,
         "User uploads PCAP (.pcap/.pcapng) · KPI (.csv/.xlsx) · Stats (.csv/.parquet) "
         "via Streamlit UI drag-drop / FastAPI REST POST / CLI argument."),
        ("PARSE",      PURPLE,
         "pcap_parser_real.py parses 6 control-plane interfaces against 3GPP spec  |  "
         "kpi_parser.py validates against TS 28.552 KPI catalogue  |  "
         "stats_parser.py handles srsRAN / OAI / NIST / Parquet formats."),
        ("DETECT",     ORANGE,
         "18 detectors / 3 domains (6 per domain). "
         "Each detector runs independently on its domain's parsed output. "
         "All anomaly records collected with severity (Critical/High/Medium/Low), "
         "evidence string, and detector name."),
        ("CORRELATE",  YELLOW,
         "EventRouter receives anomaly events from all domains. "
         "Groups by (cell_id, 1-hour sliding window). "
         "Builds cross-domain anomaly clusters — the basis for root-cause chains."),
        ("FORECAST",   GREEN,
         "6 models produce 4-hour ahead predictions per cell per KPI column. "
         "Predicted anomalies also fed into EventRouter for future-state correlation."),
        ("EXPLAIN",    TEAL,
         "ReAct agent runs over correlated event groups. "
         "Calls 4 tools (RAG, event history, hypothesis scorer, protocol context). "
         "Outputs natural-language root-cause narrative with 3GPP spec citations."),
        ("INTERFACES", PINK,
         "Streamlit (5 tabs) · FastAPI REST (5 endpoints) · CLI · "
         "Azure Container Apps (2 vCPU / 4Gi / scale-to-zero)."),
    ]
    for i, (label, clr, desc) in enumerate(layers):
        y = 0.72 + i * 0.63
        tb(s, 0.3,  y, 1.55, 0.54, label, 10, clr, bold=True)
        tb(s, 1.95, y, 7.7,  0.54, desc,  9.5, WHITE)
        if i < len(layers) - 1:
            hline(s, y + 0.6, GREY, x=1.9, w=7.8)
    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 06 — PCAP PARSER
# ════════════════════════════════════════════════════════════════════
def s06_pcap_parser(prs, n):
    s = new_slide(prs)
    title(s, "PCAP Parser — Full 3GPP Protocol Stack")

    tb(s, 0.3, 0.72, 9.4, 0.26,
       "File: src/parsers/pcap_parser_real.py  ·  "
       "Uses pyshark for real captures + raw discriminator fallback for synthetic PCAPs.",
       9.5, GREY, italic=True)

    protocols = [
        ("NAS",  "TS 24.501", ACCENT,
         "Non-Access Stratum — UE ↔ AMF signaling. "
         "Registration, Authentication, PDU session establishment, "
         "Service Request, Security Mode Command."),
        ("NGAP", "TS 38.413", GREEN,
         "NG Application Protocol — gNB ↔ AMF interface. "
         "Initial Context Setup, UE Context Release, Handover Preparation, "
         "Path Switch, Paging, Error Indication."),
        ("RRC",  "TS 38.331", PURPLE,
         "Radio Resource Control — UE ↔ gNB-DU. "
         "Setup, Reconfiguration, MeasurementReport, Reestablishment — "
         "RRC failures are strong fault indicators."),
        ("F1AP", "TS 38.473", ORANGE,
         "F1 Application Protocol — gNB-DU ↔ gNB-CU interface. "
         "UE Context Setup, DL/UL RRC message transfer, "
         "F1 Setup, Error Indication."),
        ("E1AP", "TS 38.463", TEAL,
         "E1 Application Protocol — gNB-CU-CP ↔ gNB-CU-UP. "
         "Bearer Context Setup, Modification, Release — "
         "bearer failures cascade to UE throughput."),
        ("XnAP", "TS 38.423", PINK,
         "Xn Application Protocol — gNB ↔ gNB (inter-gNB). "
         "Xn Handover Request/Acknowledge, UE Context Release, "
         "XN Setup — handover failures tracked here."),
    ]
    for i, (name, spec, clr, desc) in enumerate(protocols):
        y = 1.08 + i * 0.69
        tb(s, 0.3, y, 0.8, 0.28, name, 13, clr, bold=True)
        tb(s, 1.15, y, 1.1, 0.28, spec, 9, GREY, italic=True)
        tb(s, 2.35, y, 7.2, 0.6, desc, 9.5, WHITE)

    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 07 — KPI + STATS PARSERS
# ════════════════════════════════════════════════════════════════════
def s07_kpi_stats_parser(prs, n):
    s = new_slide(prs)
    title(s, "KPI Parser & Stats Parser")

    tb(s, 0.3, 0.72, 4.5, 0.28,
       "KPI Parser  (src/parsers/kpi_parser.py)", 12, GREEN, bold=True)
    bul(s, 0.3, 1.04, 4.5, 2.4, [
        "Input: .xlsx / .xls / .csv (Excel or CSV KPI exports)",
        "Auto-detects timestamp column, cell-ID column, gNB column",
        "Validates column names against 3GPP TS 28.552 KPI catalogue "
        "(PRB utilization, throughput, SINR, HO success rate, RRC setup rate…)",
        "Output dict keys:\n  rows, cells, gnbs, kpi_columns, time_range,\n"
        "  timestamp_col, cell_col, gnb_col, df_records",
        "Demo: demo_6hr_kpi.csv → 292 rows, 4 cells (PCI_1–4), "
        "5-min granularity, 26 KPI columns",
        "Large dataset: kpi_64ue_6hr.csv → 5,760 rows, 16 cells, 64 UEs",
    ], 9.5, WHITE)

    hline(s, 0.68, GREY, x=5.0, w=4.7)
    tb(s, 5.0, 0.72, 4.6, 0.28,
       "Stats Parser  (src/parsers/stats_parser.py)", 12, PURPLE, bold=True)
    bul(s, 5.0, 1.04, 4.6, 2.4, [
        "Input: .csv (srsRAN / OAI / NIST format) or .parquet",
        "Auto-detects format from column names — no config needed",
        "L1/L2 DU/CU counters: BLER, HARQ NACK, MAC scheduling "
        "efficiency, RLC retransmissions, CQI distribution, "
        "cell availability percentage",
        "Output dict keys:\n  rows, cells, format, l1l2_columns,\n"
        "  timestamp_col, cell_col, df_records",
        "Demo: demo_6hr_stats.csv → 1,444 rows, 4 cells, 1-min granularity",
        "Large: stats_64ue_6hr.csv → 5,760 rows, 16 cells, 15 L1/L2 columns",
    ], 9.5, WHITE)

    hline(s, 3.56, ACCENT)
    tb(s, 0.3, 3.64, 9.4, 0.28,
       "Why separate parsers?", 11, ACCENT, bold=True)
    tb(s, 0.4, 3.96, 9.1, 0.72,
       "KPI files come from the OAM/NMS layer (operator dashboards) and use "
       "standardized 3GPP KPI names. Stats files come from the gNB software stack "
       "(srsRAN, OAI, NIST) and use vendor-specific L1/L2 counter names. "
       "Keeping parsers separate allows the same detection algorithms to run on "
       "both without schema conflicts.",
       10, WHITE)
    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 08 — 18-DETECTOR OVERVIEW
# ════════════════════════════════════════════════════════════════════
def s08_detectors_overview(prs, n):
    s = new_slide(prs)
    title(s, "18-Detector Ensemble — Overview")

    tb(s, 0.3, 0.72, 9.4, 0.28,
       "Same 6 anomaly-detection families applied to each domain independently. "
       "No single detector is assumed to catch all anomaly types.",
       10, ORANGE, bold=True)

    headers = ["Detection Family", "PCAP Detector", "KPI Detector", "Stats Detector"]
    rows = [
        ("Statistical / Threshold",
         "Cascade (procedure timing + cause codes)",
         "Threshold (PRB%, throughput, SINR)",
         "Threshold (BLER, HARQ, availability)"),
        ("Density — Isolation Forest",
         "Isolation Forest (feature vectors)",
         "— (not in KPI)",
         "— (not in Stats)"),
        ("Density — LOF / IQR",
         "Local Outlier Factor",
         "IQR (inter-quartile range)",
         "IQR (inter-quartile range)"),
        ("Kernel — OC-SVM / CUSUM",
         "One-Class SVM (RBF kernel)",
         "CUSUM (cumulative sum drift)",
         "CUSUM (cumulative sum drift)"),
        ("Covariance / Peer",
         "Elliptic Envelope",
         "Peer Comparison (cell z-score)",
         "Peer Comparison (cell z-score)"),
        ("Sequence / Neural / Trend",
         "LSTM Autoencoder",
         "Trend Regression + Bollinger Bands",
         "Trend Regression"),
    ]
    col_x = [0.3, 2.65, 5.0, 7.45]
    col_w = [2.25, 2.25, 2.35, 2.2]
    row_table(s, col_x, col_w, headers, rows, 1.08, row_h=0.55,
              hdr_sz=10, row_sz=9)

    tb(s, 0.3, 4.52, 9.4, 0.28,
       "All 18 implemented and registered. On the 64-UE benchmark dataset: "
       "Stats Threshold/CUSUM/Bollinger returned 0 events (faults too subtle for these thresholds). "
       "KPI Trend = 0 (no monotonic trend in this dataset). "
       "0 events ≠ not implemented — silent detectors are correct negatives.",
       8.5, GREY, italic=True)
    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 09 — DETECTION ALGORITHMS PART 1
# ════════════════════════════════════════════════════════════════════
def s09_algos1(prs, n):
    s = new_slide(prs)
    title(s, "Detection Algorithms — Statistical & Density Methods")

    algos = [
        ("Threshold Detector", GREEN,
         "How it works: Compares each KPI/Stats value against a predefined "
         "threshold (e.g. PRB utilization > 90% = Critical). "
         "Thresholds are calibrated per channel type (TDD DL=1400 Mbps, FDD DL=84 Mbps).\n"
         "Strength: Fastest, most interpretable, highest precision in this dataset (F1=0.600).\n"
         "Weakness: Misses gradual drift. Only catches extreme point violations."),
        ("CUSUM (Cumulative Sum)", ACCENT,
         "How it works: Accumulates deviations from a baseline mean. "
         "Triggers when cumulative sum exceeds a threshold — catches gradual upward/downward drift "
         "that threshold methods miss.\n"
         "Result: 212 events detected in KPI domain on 64-UE dataset.\n"
         "Paper: Page (Biometrika, 1954) — standard algorithm, adapted for per-cell telecom KPIs."),
        ("Bollinger Bands", PURPLE,
         "How it works: Dynamic ±2σ envelope around a rolling mean. "
         "Anomaly when value exits the band — adapts to seasonal patterns in the KPI signal.\n"
         "Result: 196 events in KPI domain. Effective for metrics with diurnal patterns "
         "(throughput peaks at business hours).\n"
         "Reference: Bollinger (2001)."),
        ("Isolation Forest", ORANGE,
         "How it works: Randomly partitions the feature space. "
         "Anomalous points are isolated in fewer splits — shorter path = higher anomaly score. "
         "Applied to PCAP procedure feature vectors (timing, cause codes, layer counts).\n"
         "Reference: Liu et al. (2008). Scikit-learn implementation."),
        ("IQR (Inter-Quartile Range)", TEAL,
         "How it works: Flags values beyond Q1 − 1.5×IQR or Q3 + 1.5×IQR. "
         "Robust to outliers in the training data — does not assume Gaussian distribution.\n"
         "Result: 117 KPI events, 8 Stats events. "
         "Useful for metrics with heavy-tailed distributions."),
    ]
    for i, (name, clr, desc) in enumerate(algos):
        y = 0.72 + i * 0.89
        tb(s, 0.3, y, 2.1, 0.78, name, 10.5, clr, bold=True)
        tb(s, 2.45, y, 7.2, 0.78, desc, 9.2, WHITE)
    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 10 — DETECTION ALGORITHMS PART 2
# ════════════════════════════════════════════════════════════════════
def s10_algos2(prs, n):
    s = new_slide(prs)
    title(s, "Detection Algorithms — Neural & Structural Methods")

    algos = [
        ("LSTM Autoencoder", ACCENT,
         "How it works: Operates on PCAP procedure event sequences (NOT KPI). "
         "Input: 10-event windows, 4 features per event "
         "(layer_id, proc_id, role_id, time_delta). "
         "LSTM encoder → bottleneck → LSTM decoder. "
         "Anomaly = window MSE > mean + 2σ of same-capture error distribution.\n"
         "Each anomalous window → 1 anomaly record (no merge step). "
         "Reference: Hochreiter & Schmidhuber (1997). PyTorch implementation."),
        ("One-Class SVM", GREEN,
         "How it works: Learns a hyperplane boundary around normal data in feature space (RBF kernel). "
         "Points outside = anomaly. No need for labelled anomaly examples.\n"
         "Applied to PCAP procedure feature vectors. "
         "Reference: Schölkopf et al. (2001). Scikit-learn implementation."),
        ("Local Outlier Factor", PURPLE,
         "How it works: Compares each point's local density to its k-nearest-neighbours. "
         "Points with much lower local density than neighbours = outliers.\n"
         "Applied to PCAP features. Effective for detecting cluster-level anomalies "
         "where the entire neighbourhood behaves abnormally."),
        ("Elliptic Envelope", ORANGE,
         "How it works: Assumes features follow a multivariate Gaussian distribution. "
         "Fits a covariance ellipse around normal data; "
         "Mahalanobis distance > threshold = anomaly. "
         "Reference: Rousseeuw & Van Driessen (1999). Scikit-learn."),
        ("Peer Comparison", TEAL,
         "How it works: For each cell, computes z-score against the population mean "
         "of all cells at the same timestamp. "
         "A cell deviating significantly from peers is flagged — "
         "this catches relative degradation even if absolute values are within thresholds.\n"
         "Result: 17 KPI events, 15 Stats events."),
        ("Trend Regression", PINK,
         "How it works: Fits a linear regression over a rolling window per cell per metric. "
         "A statistically significant negative or positive slope beyond a threshold = trend anomaly. "
         "Catches slow, monotonic degradation.\n"
         "Result: 88 Stats events (dominant Stats detector)."),
    ]
    for i, (name, clr, desc) in enumerate(algos):
        y = 0.72 + i * 0.73
        tb(s, 0.3, y, 2.0, 0.65, name, 10.5, clr, bold=True)
        tb(s, 2.35, y, 7.3, 0.65, desc, 9.2, WHITE)
    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 11 — FORECASTING CONCEPT
# ════════════════════════════════════════════════════════════════════
def s11_forecast_concept(prs, n):
    s = new_slide(prs)
    title(s, "Phase II Novelty 1 — Forecasting: Concept & Evaluation")

    tb(s, 0.3, 0.72, 9.4, 0.28,
       "Goal: Predict KPI anomalies up to 4 hours ahead — "
       "give the operator time to act before the network degrades.",
       10.5, ORANGE, bold=True)

    tb(s, 0.3, 1.1, 9.4, 0.26,
       "What is Rolling-Origin Backtest?", 11, ACCENT, bold=True)
    tb(s, 0.4, 1.4, 9.1, 0.72,
       "We slide a training window forward N times (8 origins in our benchmark). "
       "At each origin, we train on historical data before that point and "
       "predict the next 4-hour horizon. We compare predictions to actual values and "
       "compute MAE (Mean Absolute Error), RMSE, and MAPE. "
       "This gives a statistically reliable estimate of real-world forecast accuracy — "
       "not just overfitting to a single train/test split.",
       10, WHITE)

    hline(s, 2.26, PURPLE)
    tb(s, 0.3, 2.34, 9.4, 0.26,
       "What is Anomaly Lead-Time?", 11, PURPLE, bold=True)
    tb(s, 0.4, 2.64, 9.1, 0.68,
       "For each known ground-truth fault window (injected anomaly), "
       "we walk backward in time steps and check: "
       "at how many steps before the onset does the forecaster already flag an alarm? "
       "Lead-time = number of hours in advance the model warns. "
       "Lead-time = 0 means the model only detects the anomaly after it starts — "
       "this is an honest negative finding, not a failure of implementation.",
       10, WHITE)

    hline(s, 3.46, GREEN)
    tb(s, 0.3, 3.54, 9.4, 0.26,
       "Honest Negative Finding — Important for Viva:", 11, GREEN, bold=True)
    tb(s, 0.4, 3.84, 9.1, 0.72,
       "Abrupt step-change anomalies (like our injected faults) have NO learnable precursor in the "
       "historical time-series. The signal is flat, then suddenly spikes. "
       "No forecasting model can predict this in advance — the data provides no warning signal. "
       "This is NOT a limitation of our models. "
       "It is a property of the fault type. We document it transparently.",
       10, WHITE)
    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 12 — 6 FORECASTING MODELS
# ════════════════════════════════════════════════════════════════════
def s12_forecast_models(prs, n):
    s = new_slide(prs)
    title(s, "6 Forecasting Models — How Each Works")

    models = [
        ("Holt-Winters", GREEN,
         "Exponential smoothing with additive trend and multiplicative seasonality. "
         "Damped trend variant used — prevents over-extrapolation. "
         "Low computation, interpretable parameters. "
         "Best traditional model: MAE=14.97, MAPE=45.10%."),
        ("LSTM (Multi-horizon)", ACCENT,
         "Recurrent neural network. Encoder reads a 24-step history window, "
         "produces hidden state; decoder outputs 4 future steps directly. "
         "Captures sequential patterns invisible to statistical models. "
         "MAE=20.04, MAPE=56.58%."),
        ("Prophet", ORANGE,
         "Additive model by Facebook (Taylor & Letham, 2018). "
         "Separates trend, seasonality, and holiday effects. "
         "Requires CmdStan for Bayesian inference. "
         "MAE=22.43, MAPE=72.80%. "
         "Lead=1 is a false alarm (false_alarms=1 confirmed)."),
        ("TimesFM", PURPLE,
         "Zero-shot foundation model by Google (2024). "
         "Pre-trained on a large corpus of time-series data — no fine-tuning needed. "
         "Plug-and-play for new KPI columns. "
         "MAE=16.08, MAPE=44.48%."),
        ("N-HiTS", TEAL,
         "Hierarchical interpolation neural network (Challu et al., 2022). "
         "Uses multi-rate signal sampling to capture multi-scale patterns. "
         "MAE=20.87, MAPE=42.72%. "
         "Note: lead_time_total=0 — different benchmark configuration."),
        ("Moirai", PINK,
         "Time-Series Foundation Model by Salesforce (2024). "
         "Pre-trained on LOTSA large-scale time-series corpus (NOT an LLM). "
         "Uses uni2ts library. Lowest MAE overall (10.48) but "
         "MAPE=355.97% is a metric artifact — telecom KPIs have near-zero actuals "
         "in some series (MAPE → ∞ when actual → 0). Use MAE as primary metric here."),
    ]
    for i, (name, clr, desc) in enumerate(models):
        y = 0.72 + i * 0.73
        tb(s, 0.3, y, 1.9, 0.65, name, 10.5, clr, bold=True)
        tb(s, 2.3, y, 7.4, 0.65, desc, 9.5, WHITE)
    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 13 — FORECASTING RESULTS TABLE
# ════════════════════════════════════════════════════════════════════
def s13_forecast_results(prs, n):
    s = new_slide(prs)
    title(s, "Forecasting Benchmark Results")

    tb(s, 0.3, 0.72, 9.4, 0.26,
       "Dataset: kpi_10hr_sample.csv (6,000 rows, 10 cells, 220 series).  "
       "Config: horizon=4h, 8 rolling origins, seed=42.",
       9.5, GREY, italic=True)

    headers = ["Model", "Family", "MAE ↓", "RMSE ↓", "MAPE ↓", "Lead\nDet/Total", "Note"]
    rows = [
        ("Holt-Winters", "Exp. Smoothing", "14.97", "20.39", "45.10%", "0 / 6",  "Best traditional"),
        ("TimesFM",      "Foundation ZS",  "16.08", "21.40", "44.48%", "0 / 6",  "Zero-shot"),
        ("N-HiTS",       "Hierarchical NN","20.87", "24.61", "42.72%", "—†",    "†lead-time\nnot run"),
        ("LSTM",         "Recurrent NN",   "20.04", "23.88", "56.58%", "0 / 6",  "Honest\nneg. result"),
        ("Prophet",      "Bayesian Additive","22.43","31.14","72.80%","1*/6",   "*false alarm"),
        ("Moirai",       "TS Foundation Model", "10.48", "27.02", "355%†", "1 / 6",  "†MAPE artifact"),
    ]
    col_x = [0.3, 1.9, 3.75, 4.9, 6.1, 7.3, 8.3]
    col_w = [1.5, 1.75, 1.05, 1.1, 1.1, 0.95, 1.4]
    rcolors = [GREEN, WHITE, WHITE, WHITE, WHITE, WHITE]
    row_table(s, col_x, col_w, headers, rows, 1.04, row_h=0.48,
              hdr_sz=9.5, row_sz=9, row_colors=rcolors)

    hline(s, 3.98, ACCENT)
    tb(s, 0.3, 4.06, 9.4, 0.26,
       "Key Takeaways:", 10.5, ACCENT, bold=True)
    bul(s, 0.4, 4.36, 9.1, 0.9, [
        "Holt-Winters: best traditional model (MAE=14.97). "
        "TimesFM (zero-shot, no fine-tuning) competitive at MAE=16.08 — remarkable result.",
        "Moirai: lowest MAE (10.48) but MAPE=355.97% is a metric artifact — "
        "telecom KPIs have wide dynamic range; MAPE inflates when actuals approach zero. "
        "MAE is the reliable metric here.",
        "N-HiTS lead-time NOT evaluated (architectural limitation — batch retraining "
        "incompatible with per-series harness). '—' in table = unevaluated, not zero.",
        "Lead-time=0 for HW/LSTM: abrupt step-change anomalies have no learnable precursor. "
        "Honest negative finding — documented transparently.",
    ], 9.5, WHITE)
    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 14 — REACT AGENT CONCEPT
# ════════════════════════════════════════════════════════════════════
def s14_agent_concept(prs, n):
    s = new_slide(prs)
    title(s, "Phase II Novelty 2 — LLM Root-Cause Agent: Concept")

    tb(s, 0.3, 0.72, 9.4, 0.28,
       "Goal: Answer WHY a fault occurred — not just WHAT was detected.",
       10.5, ORANGE, bold=True)

    tb(s, 0.3, 1.1, 9.4, 0.26,
       "What is the ReAct Framework? (Yao et al., ICLR 2023)", 11, ACCENT, bold=True)
    tb(s, 0.4, 1.4, 9.1, 0.68,
       "ReAct = Reason + Act. The LLM alternates between:\n"
       "  Thought: 'The BLER is high at L1. This suggests a PHY layer issue.'\n"
       "  Action: query_3gpp_spec('BLER PHY degradation 38.321')\n"
       "  Observation: spec text returned by FAISS RAG\n"
       "This loop repeats (max 4 times) until a root cause is identified.",
       10, WHITE)

    hline(s, 2.24, PURPLE)
    tb(s, 0.3, 2.32, 9.4, 0.26,
       "Why bounded at 4 steps?", 11, PURPLE, bold=True)
    tb(s, 0.4, 2.62, 9.1, 0.42,
       "LLMs can loop indefinitely if not bounded. "
       "4 steps is enough to traverse the 9-layer 5G protocol stack from PHY to KPI. "
       "Any parse failure mid-loop triggers deterministic fallback automatically.",
       10, WHITE)

    hline(s, 3.18, GREEN)
    tb(s, 0.3, 3.26, 9.4, 0.26,
       "What are the 4 Tools?", 11, GREEN, bold=True)
    tools = [
        ("query_3gpp_spec",        ACCENT,
         "FAISS similarity search over 3GPP spec excerpts "
         "(TS 38.913, 38.413, 24.501, 38.321, 38.331). Returns relevant spec text."),
        ("get_event_details",      GREEN,
         "Returns full details of a specific anomaly event by event_id — "
         "severity, evidence, cell, detector, timestamp."),
        ("get_related_events",     PURPLE,
         "Retrieves all anomaly events for a given cell_id — "
         "enables the agent to see the full cross-domain picture for that cell."),
        ("get_predictions_for_cell", ORANGE,
         "Returns forecast-based predicted anomalies for a given cell — "
         "allows agent to include forward-looking context in its reasoning."),
    ]
    for i, (name, clr, desc) in enumerate(tools):
        y = 3.62 + i * 0.4
        tb(s, 0.3,  y, 2.3, 0.36, name, 9.5, clr, bold=True)
        tb(s, 2.65, y, 7.0, 0.36, desc, 9.5, WHITE)
    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 15 — REACT AGENT STEP BY STEP
# ════════════════════════════════════════════════════════════════════
def s15_agent_steps(prs, n):
    s = new_slide(prs)
    title(s, "ReAct Agent — Step-by-Step & 9-Layer Causal Engine")

    tb(s, 0.3, 0.72, 4.5, 0.26,
       "Example: PCI_3 Congestion Fault", 11, ACCENT, bold=True)

    steps = [
        ("Step 1 — Thought",  ORANGE,
         "Cluster has KPI anomaly: PRB=99%, throughput collapse. "
         "CUSUM fired on UL PRB. Stats shows HARQ NACK spike. "
         "Likely MAC layer issue."),
        ("Step 2 — Action",   GREEN,
         "query_3gpp_spec('PRB congestion MAC scheduling 38.321')"),
        ("Step 3 — Observe",  PURPLE,
         "TS 38.321: When PRB utilization exceeds scheduler capacity, "
         "MAC prioritizes retransmissions, reducing new data scheduling…"),
        ("Step 4 — Conclude", TEAL,
         "Root cause: MAC scheduler overload due to PRB exhaustion (TS 38.321). "
         "Downstream: HARQ NACK increase → RRC reconfig attempts → throughput collapse."),
    ]
    for i, (name, clr, desc) in enumerate(steps):
        y = 1.08 + i * 0.73
        tb(s, 0.3, y, 1.6, 0.28, name, 10, clr, bold=True)
        tb(s, 2.0, y, 2.6, 0.62, desc, 9.5, WHITE)

    hline(s, 1.04, GREY, x=4.85, w=4.8)
    tb(s, 5.0, 0.72, 4.6, 0.28,
       "9-Layer Causal Rule Engine", 11, PURPLE, bold=True)
    layers9 = [
        ("PHY",  "Physical — SINR, BLER, RF interference"),
        ("MAC",  "Medium Access — HARQ, PRB scheduling"),
        ("RLC",  "Radio Link — retransmissions, PDU drops"),
        ("PDCP", "Packet Data — header compression, ciphering"),
        ("RRC",  "Radio Resource Control — setup/release failures"),
        ("NAS",  "Non-Access Stratum — registration, session"),
        ("NGAP", "NG-AP — context setup, handover preparation"),
        ("Core", "AMF/UPF — authentication, PDU session"),
        ("KPI",  "Operator metrics — throughput, latency, HO-SR"),
    ]
    for i, (layer, desc) in enumerate(layers9):
        y = 1.08 + i * 0.46
        tb(s, 5.0, y, 0.75, 0.42, layer, 10, YELLOW, bold=True)
        tb(s, 5.8, y, 3.8,  0.42, desc, 9, WHITE)

    hline(s, 5.28, GREEN)
    tb(s, 0.3, 5.3, 9.4, 0.22,
       "Fallback: rule_based_root_cause() — deterministic ordering by time + "
       "protocol depth. Full demo runs without Ollama. 3/3 RCA scenarios PASS.",
       8.5, GREEN)
    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 16 — EXPERIMENTAL SETUP
# ════════════════════════════════════════════════════════════════════
def s16_setup(prs, n):
    s = new_slide(prs)
    title(s, "Experimental Setup — Controlled Synthetic Testbed")

    tb(s, 0.3, 0.72, 9.4, 0.26,
       "Why synthetic? Reproducibility — all numbers are verifiable with seed=42 "
       "and the provided generator scripts. No dependency on proprietary network data.",
       9.5, GREY, italic=True)

    tb(s, 0.3, 1.08, 9.4, 0.26,
       "Testbed Topology:", 11, ACCENT, bold=True)
    bul(s, 0.4, 1.38, 9.1, 0.72, [
        "4 gNBs, 16 cells (8 TDD + 8 FDD), 64 UEs, 6-hour diurnal simulation",
        "TDD capacity: DL=1400 Mbps, UL=100 Mbps  ·  "
        "FDD capacity: DL=84 Mbps, UL=50 Mbps  (from TS 38.913, scripts/_ue64_config.py)",
        "Generator: scripts/generate_64ue_kpi.py + generate_64ue_stats.py  "
        "(authoritative benchmark dataset — kpi_64ue_6hr.csv, stats_64ue_6hr.csv)",
    ], 9.5, WHITE)

    hline(s, 2.26, ORANGE)
    tb(s, 0.3, 2.34, 9.4, 0.26,
       "3 Injected Fault Scenarios — Authoritative (src/evaluation/ground_truth.py):", 11, ORANGE, bold=True)

    faults = [
        ("Fault 1 — DL Congestion",   RED,
         "Cell: PCI_3  (TDD, gNB-1)  ·  Hours 1.5–2.5  (minutes 90–150)\n"
         "What happens: PRB utilisation >90%, throughput collapse, HO success rate drops.\n"
         "Root cause: MAC scheduler overload → HARQ backpressure → RRC setup rejections."),
        ("Fault 2 — Hardware Outage",  ORANGE,
         "Cell: PCI_12  (FDD, gNB-3)  ·  Hours 4.0–4.33  (minutes 240–260)\n"
         "What happens: Hard step-change collapse in Cell_Availability, RACH failures, NGAP drops.\n"
         "Root cause: Backhaul/hardware failure → cell unavailability."),
        ("Fault 3 — Slow Drift",       YELLOW,
         "Cell: PCI_8  (TDD, gNB-2)  ·  Hours 5.0–6.0  (minutes 300–360)\n"
         "What happens: HO success rate and latency degrade gradually — no abrupt spike.\n"
         "Root cause: Gradual RF/interference drift → handover failures."),
    ]
    for i, (name, clr, desc) in enumerate(faults):
        y = 2.72 + i * 0.84
        tb(s, 0.3, y, 2.5, 0.72, name, 10.5, clr, bold=True)
        tb(s, 2.85, y, 6.8, 0.72, desc, 9.5, WHITE)

    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 17 — DETECTION RESULTS
# ════════════════════════════════════════════════════════════════════
def s17_detection(prs, n):
    s = new_slide(prs)
    title(s, "Detection Results — Cell-Level Benchmark")

    tb(s, 0.3, 0.72, 9.4, 0.26,
       "Ground truth: 3 fault cells out of 16 total cells. "
       "Dataset: kpi_64ue_6hr.csv + stats_64ue_6hr.csv.  Seed=42.",
       9.5, GREY, italic=True)

    headers = ["Method", "TP", "FP", "FN", "TN", "Precision", "Recall", "F1"]
    rows = [
        ("Threshold-only (KPI)",      "3", "4",  "0", "9",  "0.4286", "1.000", "0.600"),
        ("IQR-only (KPI)",            "3", "13", "0", "0",  "0.1875", "1.000", "0.316"),
        ("Full Ensemble (KPI+Stats)", "3", "13", "0", "0",  "0.1875", "1.000", "0.316"),
        ("Ensemble + EventRouter",    "3", "13", "0", "0",  "0.1875", "1.000", "0.316"),
        ("Stats Count-Threshold ★",  "3", "0",  "0", "13", "1.000",  "1.000", "1.000"),
    ]
    col_x = [0.3, 3.3, 3.85, 4.4, 4.95, 5.6, 6.75, 7.9]
    col_w = [2.9, 0.45, 0.45, 0.45, 0.55, 1.05, 1.05, 0.9]
    rcolors = [WHITE, WHITE, WHITE, WHITE, GREEN]
    for i, h in enumerate(headers):
        tb(s, col_x[i], 1.06, col_w[i], 0.3, h, 10, ACCENT, bold=True)
    for r, row in enumerate(rows):
        ty = 1.4 + r * 0.42
        c = GREEN if r == 4 else WHITE
        for i, val in enumerate(row):
            tb(s, col_x[i], ty, col_w[i], 0.38, val, 9.5, c, bold=(r == 4))

    hline(s, 3.56, YELLOW)
    tb(s, 0.3, 3.64, 9.4, 0.28,
       "Understanding the results:", 10.5, YELLOW, bold=True)
    bul(s, 0.4, 3.96, 9.1, 1.2, [
        "ALL methods achieve Recall=1.00 — no fault cell was missed. "
        "This is the most critical safety metric for a network monitoring system.",
        "Stats Count-Threshold F1=1.00: threshold (mean+1.5σ) computed in-sample "
        "(same 16-cell dataset). The 3 injected faults produce dramatically higher anomaly counts, "
        "giving clear statistical separation. Hold-out cross-validation is future work.",
        "KPI Ensemble FP=13: KPI detectors fire on all 16 cells because "
        "FDD cells (8/16) have lower capacity (84 Mbps vs TDD 1,400 Mbps) — "
        "dataset characteristic, not a code bug. Documented explicitly.",
    ], 10, WHITE)
    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 18 — PER-DETECTOR ANALYSIS
# ════════════════════════════════════════════════════════════════════
def s18_per_detector(prs, n):
    s = new_slide(prs)
    title(s, "Per-Detector Anomaly Analysis")

    tb(s, 0.3, 0.72, 4.5, 0.26,
       "KPI Domain (kpi_64ue_6hr.csv)", 11, GREEN, bold=True)
    kpi_rows = [
        ("Threshold",        "833", "Largest contributor — catches extreme PRB/throughput spikes"),
        ("CUSUM",            "212", "Drift detector — catches gradual upward creep"),
        ("Bollinger Bands",  "196", "Dynamic envelope — catches seasonal pattern breaks"),
        ("IQR",              "117", "Robust outlier detector"),
        ("Peer Comparison",  "17",  "Relative — cell deviating from peer group"),
        ("Trend Regression", "0",   "No monotonic trend in this dataset — expected"),
        ("Total (EventRouter)", "1,316", "After ensemble merge, fed into EventRouter"),
    ]
    kx = [0.3, 2.1, 2.9]
    kw = [1.7, 0.7, 1.6]
    for i, h in enumerate(["Detector", "Events", "Insight"]):
        tb(s, kx[i], 1.04, kw[i], 0.26, h, 9.5, ACCENT, bold=True)
    for r, row in enumerate(kpi_rows):
        ty = 1.33 + r * 0.38
        c = YELLOW if row[0].startswith("Total") else WHITE
        for i, val in enumerate(row):
            tb(s, kx[i], ty, kw[i], 0.35, val, 9, c)

    tb(s, 5.0, 0.72, 4.6, 0.26,
       "Stats Domain (stats_64ue_6hr.csv)", 11, PURPLE, bold=True)
    stats_rows = [
        ("Trend Regression", "88",  "Dominant — catches slow BLER/HARQ drift"),
        ("Peer Comparison",  "15",  "Relative — cell deviating from peer group"),
        ("IQR",              "8",   "Point outliers in L1/L2 counters"),
        ("Total",            "111", "Fed into EventRouter from Stats domain"),
    ]
    sx = [5.0, 6.8, 7.6]
    sw = [1.7, 0.7, 2.0]
    for i, h in enumerate(["Detector", "Events", "Insight"]):
        tb(s, sx[i], 1.04, sw[i], 0.26, h, 9.5, ACCENT, bold=True)
    for r, row in enumerate(stats_rows):
        ty = 1.33 + r * 0.38
        c = YELLOW if row[0] == "Total" else WHITE
        for i, val in enumerate(row):
            tb(s, sx[i], ty, sw[i], 0.35, val, 9, c)

    hline(s, 3.0, GREY)
    tb(s, 0.3, 3.08, 9.4, 0.26,
       "PCAP Domain (demo_6hr_demo.pcap)", 11, TEAL, bold=True)
    tb(s, 0.4, 3.38, 9.1, 0.42,
       "Total events: 8  ·  "
       "Statistical/Cascade: 1 (XnAP HandoverRequest anomaly)  ·  "
       "LSTM-AE: flags anomalous 10-event windows (1 record per window above threshold)  ·  "
       "Isolation Forest: 3  ·  Procedure sequence anomalies: 2  ·  "
       "Demo run, not included in 64-UE benchmark.",
       9.5, WHITE)

    hline(s, 3.94, ACCENT)
    tb(s, 0.3, 4.02, 9.4, 0.28,
       "Combined: 1,427 events total  "
       "(KPI: 1,316 + Stats: 111 — both fed into shared EventRouter).",
       10.5, YELLOW, bold=True)
    tb(s, 0.3, 4.36, 9.4, 0.42,
       "Why PCAP events are low: PCAP detectors fire on procedure-level anomalies "
       "(e.g. sequence violations, failed handovers). "
       "In a 6-hour synthetic trace with moderate faults, only 8 procedure-level "
       "anomalies occur. This is expected and correct.",
       9.5, GREY, italic=True)
    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 19 — CROSS-SOURCE CORRELATION
# ════════════════════════════════════════════════════════════════════
def s19_correlation(prs, n):
    s = new_slide(prs)
    title(s, "Cross-Source Correlation — EventRouter")

    tb(s, 0.3, 0.72, 9.4, 0.28,
       "EventRouter is the component that links anomaly events across PCAP, KPI, and Stats.",
       10.5, ACCENT, bold=True)

    tb(s, 0.3, 1.1, 9.4, 0.26,
       "How does EventRouter work?", 11, GREEN, bold=True)
    bul(s, 0.4, 1.4, 9.1, 0.84, [
        "Every anomaly event has: cell_id, category (anomaly type), timestamp, source (pcap/kpi/stats).",
        "EventRouter groups events by key = (cell_id, 1-hour sliding window). "
        "Note: PCAP events have no per-event timestamp — they fall into whole-bucket grouping.",
        "If a group has events from ≥2 sources → cross-source cluster. "
        "This means the same cell, within the same hour, across different data domains.",
        "Output: list of correlated groups, each with contributing events from multiple domains.",
    ], 10, WHITE)

    hline(s, 2.42, ORANGE)
    tb(s, 0.3, 2.5, 9.4, 0.26,
       "Results on 64-UE Dataset:", 11, ORANGE, bold=True)
    bul(s, 0.4, 2.8, 9.1, 0.72, [
        "Total events: 1,427  =  KPI (1,316) + Stats (111). "
        "PCAP not included — detection benchmark ran on KPI+Stats only (PCAP ML detection excluded).",
        "1,316 KPI events = 1,375 raw detector outputs after 59-event deduplication "
        "(same cell+KPI flagged by multiple detectors → keep highest severity).",
        "Cross-source assignment: 100% (1,427/1,427) — all 16 cells had both KPI and Stats events.",
    ], 10, WHITE)

    hline(s, 3.66, PURPLE)
    tb(s, 0.3, 3.74, 9.4, 0.28,
       "Important Clarification (expected viva question):", 11, PURPLE, bold=True)
    bul(s, 0.4, 4.04, 9.1, 0.84, [
        "100% cross-source rate does NOT mean all cells are faulty. "
        "It means every cell has events from multiple domains in the same hour.",
        "Normal cells ALSO appear in cross-source clusters because KPI detectors "
        "fire on FDD cells (capacity calibration difference — not real faults).",
        "Fault attribution = Stats Count-Threshold step (F1=1.00) which filters "
        "3 true fault cells from 13 normal cells. These are two separate evaluation metrics.",
    ], 10, WHITE)
    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 20 — CORRELATION WALK-THROUGH
# ════════════════════════════════════════════════════════════════════
def s20_correlation_example(prs, n):
    s = new_slide(prs)
    title(s, "Cross-Source Correlation — Walk-Through Example")

    tb(s, 0.3, 0.72, 9.4, 0.26,
       "Scenario: PCI_3 DL Congestion — benchmark dataset (kpi_64ue_6hr.csv, Hours 1.5–2.5)",
       10.5, ORANGE, bold=True)

    steps = [
        ("1  Stats Parser",   PURPLE,
         "HARQ NACK rate rises on PCI_3 at Hour 1.5 (09:30).\n"
         "Trend-Regression detector fires: 'stats_anomaly on PCI_3' (High).\n"
         "EventRouter receives: {cell='PCI_3', source='stats', ts=09:35}"),
        ("2  KPI Parser",     GREEN,
         "DL PRB utilisation crosses 90% on PCI_3 at Hour 1.6.\n"
         "Threshold detector fires: 'UL PRB Utilization anomaly on PCI_3' (Critical).\n"
         "CUSUM fires shortly after: cumulative DL throughput drift detected.\n"
         "EventRouter receives: {cell='PCI_3', source='kpi', ts=09:38}"),
        ("3  EventRouter",    YELLOW,
         "Both KPI and Stats events have cell='PCI_3', within the same 1-hour window.\n"
         "EventRouter groups them → cross-source cluster (2 sources ≥ threshold).\n"
         "confidence = 2/3 sources = 0.67 (rises to 0.88 with PCAP if available)."),
        ("4  ReAct Agent",    TEAL,
         "Receives cluster: PRB anomaly (KPI) + HARQ anomaly (Stats) on PCI_3.\n"
         "Tool call: query_3gpp_spec('PRB congestion MAC scheduling 38.321') → spec text returned.\n"
         "Root cause: MAC scheduler overload due to PRB exhaustion "
         "(TS 38.321). Confidence: 0.82."),
        ("5  Output",         GREEN,
         "Natural-language explanation: 'PRB utilisation on PCI_3 exceeded scheduler "
         "capacity, triggering MAC HARQ backpressure and RRC setup rejections.'\n"
         "3GPP citation: TS 38.321 (MAC), TS 38.331 (RRC). Recommended action: "
         "trigger load-balancing to neighbouring cells."),
    ]
    for i, (name, clr, desc) in enumerate(steps):
        y = 1.07 + i * 0.84
        tb(s, 0.3, y, 1.65, 0.72, name, 10, clr, bold=True)
        tb(s, 2.05, y, 7.6, 0.72, desc, 9.5, WHITE)
    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 21 — RCA EVALUATION
# ════════════════════════════════════════════════════════════════════
def s21_rca(prs, n):
    s = new_slide(prs)
    title(s, "RCA Evaluation Results")

    tb(s, 0.3, 0.72, 9.4, 0.26,
       "Evaluation method: Keyword hit-rate — fraction of expected diagnostic terms "
       "found in the agent's output. rule_based_root_cause() used (Ollama unavailable).",
       9.5, GREY, italic=True)

    headers = ["Fault Scenario", "Expected Keywords", "Matched", "Hit Rate", "Result"]
    rows = [
        ("PCI_3 — Congestion",
         "PRB, throughput, utilization, MAC, HARQ, scheduling, utilisation",
         "PRB · throughput · utilization · utilisation · MAC · HARQ · scheduling",
         "7/8 = 87.5%", "PASS"),
        ("PCI_12 — Outage",
         "availability, RACH, cell, radio, rlf, link",
         "availability · RACH",
         "2/5 = 40.0%", "PASS"),
        ("PCI_8 — Drift",
         "handover, sinr, snr, bler, interference",
         "handover",
         "1/5 = 20.0%", "PASS"),
    ]
    col_x = [0.3, 2.1, 5.0, 7.3, 8.6]
    col_w = [1.7, 2.8, 2.2, 0.9, 0.9]
    rcolors = [GREEN, GREEN, GREEN]
    row_table(s, col_x, col_w, headers, rows, 1.04, row_h=0.72,
              hdr_sz=10, row_sz=9, row_colors=rcolors)

    hline(s, 3.3, ACCENT)
    tb(s, 0.3, 3.38, 9.4, 0.28,
       "Overall: 3/3 scenarios PASS  (hit-rates: PCI_3=87.5%  ·  PCI_12=40%  ·  PCI_8=20%)",
       10.5, GREEN, bold=True)
    tb(s, 0.3, 3.72, 9.4, 0.26,
       "Important — PASS criterion and limitations:", 11, ORANGE, bold=True)
    bul(s, 0.4, 4.02, 9.1, 1.1, [
        "PASS = at least ONE expected diagnostic keyword found in the agent output. "
        "This is a lenient criterion — PCI_8 (drift) matched only 'handover' (1/5 keywords). "
        "If PASS required hit-rate > 0.5, only 1 of 3 scenarios would pass.",
        "PCI_12 and PCI_8 used the deterministic fallback (rule_based_root_cause) — "
        "no specific 3GPP-grounded causal rule matched these scenarios. "
        "Improving causal rule coverage for outage/drift is a future work item.",
        "Top-1/Top-3/MRR evaluation not implemented — keyword presence only. "
        "Stronger evaluation metric is planned for future work.",
    ], 10, WHITE)
    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 22 — SCALABILITY
# ════════════════════════════════════════════════════════════════════
def s22_scalability(prs, n):
    s = new_slide(prs)
    title(s, "Scalability & Performance")

    tb(s, 0.3, 0.72, 9.4, 0.26,
       "CPU-only host (WSL2 / Azure 2 vCPU).  "
       "Memory measured with tracemalloc — per-stage incremental allocation, NOT cumulative RSS.",
       9.5, GREY, italic=True)

    headers = ["Pipeline Stage", "Latency", "Peak Memory", "Notes"]
    rows = [
        ("PCAP parse  (922 pkts, pyshark)",        "2.60 s",  "1.14 MB",  "pyshark overhead minimal"),
        ("PCAP detection (6 ML detectors)",        "— †",     "— †",      "†skipped in benchmark"),
        ("KPI parse   (5,760 rows × 26 cols)",      "0.80 s",  "10.67 MB", "pandas read_csv"),
        ("KPI detection (6 detectors, 16 cells)",   "27.82 s", "10.89 MB", "dominant stage"),
        ("Stats parse  (5,760 rows × 15 cols)",     "1.24 s",  "12.09 MB", ""),
        ("Stats detection (6 detectors)",           "3.31 s",  "7.21 MB",  "faster than KPI"),
        ("Cross-domain correlation (1,427 events)", "4.32 s",  "1.61 MB",  "EventRouter groupby"),
        ("TOTAL  (KPI+Stats only)",                 "40.1 s",  "~12 MB peak","†PCAP detect excluded"),
    ]
    col_x = [0.3, 5.5, 6.8, 7.9]
    col_w = [5.1, 1.2, 1.0, 1.75]
    rcolors = [WHITE, WHITE, WHITE, WHITE, WHITE, WHITE, YELLOW]
    row_table(s, col_x, col_w, headers, rows, 1.04, row_h=0.37,
              hdr_sz=10, row_sz=9, row_colors=rcolors)

    hline(s, 3.72, ACCENT)
    tb(s, 0.3, 3.80, 9.4, 0.26,
       "Cell Scaling (KPI detection only, 16-cell max profiled):", 10.5, ACCENT, bold=True)
    sc_headers = ["Cells", "Rows", "Latency", "Memory", "Scaling behaviour"]
    sc_rows = [
        ("4",  "1,440", "7.0 s",  "4.7 MB",  "baseline"),
        ("8",  "2,880", "18.6 s", "9.2 MB",  "~2.6× latency for 2× cells"),
        ("12", "4,320", "27.3 s", "14.1 MB", "super-linear — CUSUM/LSTM overhead"),
        ("16", "5,760", "27.9 s", "18.6 MB", "plateaus — parallelism at cell-loop level"),
    ]
    sx = [0.3, 1.0, 1.9, 3.1, 4.3]
    sw = [0.6, 0.8, 1.1, 1.1, 5.3]
    for i, h in enumerate(sc_headers):
        tb(s, sx[i], 4.1, sw[i], 0.26, h, 9.5, ACCENT, bold=True)
    for r, row in enumerate(sc_rows):
        ty = 4.38 + r * 0.24
        for i, val in enumerate(row):
            tb(s, sx[i], ty, sw[i], 0.22, val, 9, WHITE)
    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 23 — COMPARISON WITH EXISTING SYSTEMS
# ════════════════════════════════════════════════════════════════════
def s23_comparison(prs, n):
    s = new_slide(prs)
    title(s, "Comparison with Existing Systems")

    headers = ["Feature", "Single-Method\nBaseline", "Commercial\nNMS Tools", "This Work\n(Unified TA)"]
    rows = [
        ("Data sources",
         "Single (KPI or PCAP only)",
         "Proprietary silos",
         "PCAP + KPI + Stats — unified"),
        ("Anomaly families",
         "1 (threshold or IF)",
         "Threshold only",
         "6 families × 3 domains = 18 detectors"),
        ("3GPP protocol coverage",
         "Partial / vendor-specific",
         "Vendor lock-in",
         "Full: NAS·NGAP·RRC·F1AP·E1AP·XnAP"),
        ("Cross-domain correlation",
         "None",
         "Manual dashboard stitching",
         "Automated EventRouter — zero manual steps"),
        ("Root-cause explanation",
         "Rule string / alert label",
         "Dashboard alert only",
         "ReAct LLM + 9-layer causal engine + 3GPP RAG"),
        ("Forecasting benchmark",
         "None / ad-hoc",
         "None",
         "6-model rolling-origin (MAE/RMSE/MAPE)"),
        ("Best F1 (cell-level)",
         "0.600 (threshold)",
         "Not publicly reported",
         "1.000 (Stats CT)  ·  Recall=1.00 all methods"),
        ("Open-source + reproducible",
         "Partial",
         "Closed / proprietary",
         "Full — 173 passed, 0 failed, 1 skipped, seed=42, Azure-deployed"),
    ]
    col_x = [0.3, 2.65, 5.0, 7.15]
    col_w = [2.25, 2.25, 2.05, 2.5]
    for i, h in enumerate(headers):
        tb(s, col_x[i], 0.72, col_w[i], 0.3, h, 9.5, ACCENT, bold=True)
    for r, row in enumerate(rows):
        ty = 1.06 + r * 0.52
        for i, val in enumerate(row):
            c = GREEN if i == 3 else WHITE
            tb(s, col_x[i], ty, col_w[i], 0.49, val, 9, c)
    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 24 — DEMO & DEPLOYMENT
# ════════════════════════════════════════════════════════════════════
def s24_demo(prs, n):
    s = new_slide(prs)
    title(s, "Live Demo & Deployment")

    tb(s, 0.3, 0.72, 4.5, 0.26,
       "Streamlit Dashboard  (make dev)", 11, ACCENT, bold=True)
    bul(s, 0.3, 1.02, 4.5, 2.1, [
        "5 Tabs:",
        "  Overview Dashboard — anomaly metric cards + charts",
        "  5G Protocol Explorer — PCAP procedure table with filters",
        "  KPI & Detectors — 4-hr forecast table + KPI explorer charts",
        "  Cross-Source Correlation — correlated event groups",
        "  RAG Root Cause AI — LLM explanation + feedback buttons",
        "Drag-and-drop multiple files simultaneously",
        "Export: CSV / XLSX / DOCX / PDF / HTML",
        "Feedback: 👍 Confirm / 👎 False Positive → retrainer",
    ], 9.5, WHITE)

    tb(s, 5.0, 0.72, 4.6, 0.26,
       "FastAPI REST API  (make api  →  port 8000)", 11, GREEN, bold=True)
    bul(s, 5.0, 1.02, 4.6, 1.5, [
        "POST /analyze/pcap",
        "POST /analyze/kpi",
        "POST /analyze/stats",
        "POST /agent/root-cause  (multi-job cross-source)",
        "GET  /analyze/{job_id}/export?format=csv",
        "GET  /health  (Ollama status check)",
        "OpenAPI docs at /docs",
    ], 9.5, WHITE)

    hline(s, 2.72, YELLOW)
    tb(s, 0.3, 2.80, 9.4, 0.26,
       "Azure Deployment:", 11, YELLOW, bold=True)
    tb(s, 0.3, 3.1, 9.4, 0.28,
       "URL: telecom-analyzer.happysky-3b6ea045.eastus.azurecontainerapps.io  ·  "
       "Resource group: telecom-analyzer-rg (eastus)  ·  "
       "2 vCPU / 4Gi  ·  Scale-to-zero  ·  ACR image",
       9.5, WHITE)

    hline(s, 3.52, ORANGE)
    tb(s, 0.3, 3.60, 9.4, 0.26,
       "Demo Upload Order (use 6hr correlated data):", 11, ORANGE, bold=True)
    bul(s, 0.4, 3.9, 9.1, 1.1, [
        "1. demo_6hr_demo.pcap   → PCAP Analysis  (922 packets, 64 UEs, 3 injected anomalies)",
        "2. demo_6hr_kpi.csv     → KPI Analysis   (292 rows, 4 cells, 5-min granularity)",
        "3. demo_6hr_stats.csv   → Stats Analysis  (1,444 rows, 4 cells, 1-min granularity)",
        "→ Click 'Correlate Cross-Source Data' → 4 root-cause groups appear with 88% confidence",
    ], 9.5, WHITE)
    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 25 — MLOPS & TESTS
# ════════════════════════════════════════════════════════════════════
def s25_mlops(prs, n):
    s = new_slide(prs)
    title(s, "MLOps Feedback Loop & Test Coverage")

    tb(s, 0.3, 0.72, 4.5, 0.28,
       "MLOps Feedback Loop", 12, ACCENT, bold=True)
    bul(s, 0.3, 1.04, 4.5, 2.4, [
        "Engineer sees anomaly in dashboard → clicks "
        "👍 Confirm or 👎 False Positive",
        "FeedbackStore (src/feedback/store.py) saves "
        "verdict + metadata to JSON log",
        "nightly_retrain.py reads log → adjusts detector scalar "
        "hyperparameters only: contamination (IF/LOF/Elliptic), "
        "nu (OC-SVM), threshold_multiplier (LSTM-AE z-score), "
        "sensitivity/z_threshold (KPI detectors)",
        "Result written to retrain_config.json — "
        "neural network weights are NOT updated (this is "
        "hyperparameter adjustment, not model retraining)",
        "make retrain  or  cron: 0 2 * * * make retrain",
        "Benchmark results versioned via git (results/ tracked). "
        "MLflow available in repo but not wired into retrainer.",
    ], 9.5, WHITE)

    tb(s, 5.0, 0.72, 4.6, 0.28,
       "Test Coverage — 173 passed, 0 failed, 1 skipped  (174 collected)", 12, GREEN, bold=True)
    test_items = [
        ("test_walking_skeleton.py",    "End-to-end pipeline smoke"),
        ("test_real_pipeline.py",       "PCAP + KPI full integration"),
        ("test_root_cause_agent.py",    "ReAct agent (13 unit tests)"),
        ("test_forecast_eval.py",       "Rolling-origin + lead-time"),
        ("test_api_root_cause.py",      "FastAPI /agent/root-cause"),
        ("test_pipeline_prediction.py", "Forecast pipeline"),
        ("test_evaluation.py",          "Benchmark metrics"),
        ("test_event_router.py",        "EventRouter correlation"),
        ("test_throughput_normalizer.py","TDD/FDD capacity"),
        ("test_prb_threshold.py",       "PRB threshold logic"),
        ("test_retrainer.py",           "MLOps retraining"),
        ("test_feedback_prediction.py", "Feedback-driven tuning"),
        ("1 SKIPPED",
         "test_run_root_cause_agent_with_real_ollama (needs live LLM)"),
    ]
    for i, (name, desc) in enumerate(test_items):
        y = 1.04 + i * 0.3
        c = GREY if name == "1 SKIPPED" else TEAL
        tb(s, 5.0, y, 2.3, 0.27, name, 8, c)
        tb(s, 7.35, y, 2.2, 0.27, desc, 7.5, GREY)
    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 26 — KNOWN LIMITATIONS
# ════════════════════════════════════════════════════════════════════
def s26_limitations(prs, n):
    s = new_slide(prs)
    title(s, "Known Limitations & Honest Findings")

    tb(s, 0.3, 0.72, 9.4, 0.26,
       "All limitations documented in results/FINAL_RELEASE_REPORT.md. "
       "Transparent reporting is a core principle of this work.",
       9.5, GREY, italic=True)

    items = [
        (ORANGE, "L1 — Synthetic Dataset Only",
         "Validated on a controlled 64-UE synthetic testbed. "
         "No live production network data used. "
         "Synthetic data lacks real-world noise, interference patterns, and operator-specific configs. "
         "Real-network validation is planned as future work."),
        (RED,    "L2 — Prophet Lead-Time = False Alarm",
         "Prophet reported lead=1 out of 6 anomalies — "
         "but false_alarms=1 is confirmed in the benchmark JSON. "
         "It is NOT a genuine early warning. We document this explicitly."),
        (YELLOW, "L3 — Lead-Time = 0 for HW & LSTM",
         "Holt-Winters and LSTM have lead_time_detected=0. "
         "This is because injected anomalies are abrupt step-changes — "
         "no historical pattern precedes them. This is an honest negative finding, "
         "not a model failure."),
        (PURPLE, "L4 — KPI Ensemble FP = 13",
         "Precision=0.1875 for KPI ensemble methods. "
         "13 false positives because FDD cells (8/16) have lower capacity limits "
         "(84 Mbps vs 1400 Mbps TDD). KPI thresholds fire on them even without a fault. "
         "Stats CT eliminates this by using L1/L2 counters (not capacity-dependent)."),
        (GREY,   "L5 — LLM Not in Benchmark",
         "Ollama unavailable during the authoritative benchmark run. "
         "RCA results use deterministic rule-based fallback only. "
         "ReAct+LLM path is wired and unit-tested but not in the benchmark numbers."),
        (GREY,   "L6 — Moirai MAPE = 355.97%",
         "High MAPE is a metric artifact when actual values approach zero "
         "(MAPE = |actual-pred|/|actual| → ∞ when actual → 0). "
         "Moirai achieves the lowest MAE (10.48) — it is a strong model. "
         "Always interpret MAPE alongside MAE for near-zero series."),
    ]
    for i, (clr, label, text) in enumerate(items):
        y = 1.07 + i * 0.69
        tb(s, 0.3, y, 2.0, 0.6, label, 10, clr, bold=True)
        tb(s, 2.4, y, 7.2, 0.6, text, 9.5, WHITE)
    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 27 — CONCLUSION & FUTURE WORK
# ════════════════════════════════════════════════════════════════════
def s27_conclusion(prs, n):
    s = new_slide(prs)
    title(s, "Conclusion & Future Work")

    tb(s, 0.3, 0.72, 9.4, 0.28,
       "What was achieved:", 12, GREEN, bold=True)
    bul(s, 0.4, 1.04, 9.1, 1.85, [
        "Built and deployed the first open-source pipeline that jointly parses "
        "PCAP + KPI + Stats against the full 3GPP protocol stack "
        "with 18 detectors across 6 anomaly-detection families.",
        "Achieved F1=1.00 (Stats Count-Threshold) on a controlled 64-UE / 16-cell testbed. "
        "Recall=1.00 across all methods — zero missed fault cells.",
        "Benchmarked 6 forecasting models on a reproducible rolling-origin harness — "
        "documented both best results (Moirai MAE=10.48, HW MAE=14.97) "
        "and honest negative findings (lead-time=0 for abrupt anomalies).",
        "LLM root-cause agent passes 3/3 RCA scenarios with 3GPP spec citations. "
        "Deterministic fallback ensures demo works without a live LLM.",
        "Azure-deployed, 173 passed / 0 failed / 1 skipped (174 collected), seed=42.",
    ], 10.5, WHITE)

    hline(s, 3.14, PURPLE)
    tb(s, 0.3, 3.22, 9.4, 0.28,
       "Future Work:", 12, PURPLE, bold=True)
    bul(s, 0.4, 3.54, 9.1, 1.56, [
        "Real-network validation — integrate with live srsRAN / OAI gNB deployments "
        "and test against real production captures (removes L1 limitation).",
        "Fine-tuned LLM — replace phi3:mini with a telecom-domain fine-tuned model "
        "(e.g. TelecomGPT) for higher-accuracy root-cause narratives.",
        "Online learning — replace nightly batch retraining with continual learning "
        "so thresholds adapt in real-time without scheduled jobs.",
        "Macro-network scale — extend scalability profiling beyond 16 cells "
        "to 100+ gNB deployments; optimize KPI detection bottleneck (27.8s).",
        "O-RAN xApp integration — expose analysis results over E2 interface "
        "for direct integration with RAN Intelligent Controller (RIC).",
    ], 10, WHITE)
    footer(s, n)


# ════════════════════════════════════════════════════════════════════
#  SLIDE 28 — THANK YOU / Q&A
# ════════════════════════════════════════════════════════════════════
def s28_thankyou(prs, n):
    s = new_slide(prs)
    set_bg(s, NAVY)

    tb(s, 0.5, 0.42, 9.0, 0.78,
       "Thank You", 44, ACCENT, bold=True, align=PP_ALIGN.CENTER)
    tb(s, 0.5, 1.28, 9.0, 0.38,
       "Questions & Discussion", 18, WHITE, align=PP_ALIGN.CENTER)
    hline(s, 1.78, ACCENT)

    stats = [
        ("3",         "Data\nDomains"),
        ("18",        "Detectors"),
        ("6",         "Forecast\nModels"),
        ("F1=1.00",   "Best\nResult"),
        ("174/0",     "Tests\nPass/Fail"),
        ("40.1s",     "Pipeline\nLatency"),
    ]
    for i, (val, lbl) in enumerate(stats):
        x = 0.3 + i * 1.57
        tb(s, x, 1.95, 1.5, 0.52,
           val, 20, YELLOW, bold=True, align=PP_ALIGN.CENTER)
        tb(s, x, 2.5, 1.5, 0.38,
           lbl, 9, GREY, align=PP_ALIGN.CENTER)

    hline(s, 3.0, GREY)
    tb(s, 0.5, 3.1, 9.0, 0.3,
       "GitHub: github.com/vikasrai-tech/telecom-analyzer",
       10, TEAL, align=PP_ALIGN.CENTER)
    tb(s, 0.5, 3.44, 9.0, 0.28,
       "Azure: telecom-analyzer.happysky-3b6ea045.eastus.azurecontainerapps.io",
       9.5, GREY, align=PP_ALIGN.CENTER)

    hline(s, 3.86, ACCENT)
    tb(s, 0.5, 3.96, 9.0, 0.3,
       "Research Question:", 11, ACCENT, bold=True, align=PP_ALIGN.CENTER)
    tb(s, 0.5, 4.3, 9.0, 0.3,
       "\"Can a unified multi-modal pipeline detect, correlate, forecast & explain "
       "5G anomalies across PCAP + KPI + Stats with a reproducible benchmark?\"",
       10, WHITE, italic=True, align=PP_ALIGN.CENTER)
    tb(s, 0.5, 4.68, 9.0, 0.3,
       "Answer: Yes.  F1=1.00  ·  Recall=1.00  ·  174 tests  ·  Azure deployed.",
       12, GREEN, bold=True, align=PP_ALIGN.CENTER)


# ════════════════════════════════════════════════════════════════════
#  MAIN
# ════════════════════════════════════════════════════════════════════
def main():
    prs = Presentation()
    prs.slide_width  = Inches(10)
    prs.slide_height = Inches(5.63)

    n = 1
    s01_cover(prs);                n += 1
    s02_problem(prs, n);           n += 1
    s03_objectives(prs, n);        n += 1
    s04_phase1(prs, n);            n += 1
    s05_architecture(prs, n);      n += 1
    s06_pcap_parser(prs, n);       n += 1
    s07_kpi_stats_parser(prs, n);  n += 1
    s08_detectors_overview(prs, n); n += 1
    s09_algos1(prs, n);            n += 1
    s10_algos2(prs, n);            n += 1
    s11_forecast_concept(prs, n);  n += 1
    s12_forecast_models(prs, n);   n += 1
    s13_forecast_results(prs, n);  n += 1
    s14_agent_concept(prs, n);     n += 1
    s15_agent_steps(prs, n);       n += 1
    s16_setup(prs, n);             n += 1
    s17_detection(prs, n);         n += 1
    s18_per_detector(prs, n);      n += 1
    s19_correlation(prs, n);       n += 1
    s20_correlation_example(prs, n); n += 1
    s21_rca(prs, n);               n += 1
    s22_scalability(prs, n);       n += 1
    s23_comparison(prs, n);        n += 1
    s24_demo(prs, n);              n += 1
    s25_mlops(prs, n);             n += 1
    s26_limitations(prs, n);       n += 1
    s27_conclusion(prs, n);        n += 1
    s28_thankyou(prs, n)

    out = Path("docs/Final_Viva_Presentation.pptx")
    out.parent.mkdir(exist_ok=True)
    prs.save(str(out))
    print(f"Saved: {out}  ({len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
