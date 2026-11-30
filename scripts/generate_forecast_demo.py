"""
Generate a forecast demo dataset with GRADUAL DRIFT anomalies.

Unlike the abrupt step-change demo data, this dataset has:
  - Slow, learnable pre-fault signals (rising PRB, dropping SINR, rising BLER)
  - Anomaly PEAKS near end of dataset so forecaster predicts FUTURE impact
  - 3 cells with different fault trajectories for interesting viva demo

Files generated:
  data/raw/forecast_demo_kpi.csv    — 8 hours KPI (5-min), 4 cells
  data/raw/forecast_demo_stats.csv  — 8 hours Stats (1-min), 4 cells

Upload with run_prediction=true to see FUTURE anomaly warnings.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path

rng = np.random.default_rng(42)

CELLS    = ["PCI_1", "PCI_2", "PCI_3", "PCI_4"]
GNBS     = {"PCI_1": "gNB-1", "PCI_2": "gNB-1", "PCI_3": "gNB-2", "PCI_4": "gNB-2"}
HOURS    = 8
NOW      = datetime.now().replace(second=0, microsecond=0)
START    = NOW - timedelta(hours=HOURS)

# ── Fault scenarios: gradual drift starting early, peaking near end ──────────
# Each fault: (start_hour, peak_hour, cell, type, severity_at_peak)
FAULTS = [
    # Cell PCI_2: PRB congestion building up — starts hour 2, peaks hour 7
    # Forecaster can detect this ~2hrs early
    (2.0, 7.0, "PCI_2", "prb_congestion", 1.0),

    # Cell PCI_3: SNR degradation slow drift — starts hour 1, peaks hour 6
    # Gradual SINR drop → BLER rise → throughput fall
    (1.0, 6.0, "PCI_3", "snr_degradation", 1.0),

    # Cell PCI_4: Handover failure trend — starts hour 3, peak at hour 8 (future!)
    # Anomaly peak is BEYOND the data — forecaster predicts it will happen soon
    (3.0, 8.5, "PCI_4", "ho_failure", 0.8),
]

OUT_DIR = Path("data/raw")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def _fault_severity(hour_offset: float, cell: str) -> tuple[float, str]:
    """Return (0-1 severity, fault_type) for a cell at given hour."""
    for (h_start, h_peak, c, ftype, max_sev) in FAULTS:
        if cell != c:
            continue
        if hour_offset < h_start:
            return 0.0, "normal"
        # Gradual ramp from start to peak
        progress = min(1.0, (hour_offset - h_start) / (h_peak - h_start))
        # S-curve for realistic slow start, rapid finish
        sev = max_sev * (progress ** 1.5)
        return round(sev, 4), ftype
    return 0.0, "normal"


def generate_kpi():
    rows = []
    total_minutes = HOURS * 60
    ts = START
    while ts <= NOW:
        hour_offset = (ts - START).total_seconds() / 3600
        load = 0.4 + 0.4 * np.sin(2 * np.pi * hour_offset / 24 + 1)  # diurnal

        for cell in CELLS:
            sev, ftype = _fault_severity(hour_offset, cell)

            # Base values
            dl_tput   = rng.uniform(180, 280) * (1 - load * 0.2)
            ul_tput   = rng.uniform(40, 80)
            prb_dl    = 30 + 40 * load + rng.uniform(-3, 3)
            sinr      = rng.uniform(14, 22)
            bler_dl   = rng.uniform(0.5, 2.5)
            rrc_att   = int(rng.integers(80, 120))
            rrc_succ  = int(rrc_att * rng.uniform(0.96, 0.99))
            ho_att    = int(rng.integers(10, 25))
            ho_succ   = int(ho_att * rng.uniform(0.92, 0.98))
            avail     = rng.uniform(99.5, 100.0)

            # Apply fault degradation
            if ftype == "prb_congestion":
                prb_dl    = min(99, prb_dl + sev * 65)
                dl_tput   = max(5, dl_tput * (1 - sev * 0.80))
                rrc_succ  = max(0, int(rrc_succ * (1 - sev * 0.40)))
                bler_dl   = bler_dl + sev * 12

            elif ftype == "snr_degradation":
                sinr     = max(-5, sinr - sev * 20)
                bler_dl  = bler_dl + sev * 25
                dl_tput  = max(5, dl_tput * (1 - sev * 0.70))
                ho_succ  = max(0, int(ho_succ * (1 - sev * 0.50)))

            elif ftype == "ho_failure":
                ho_succ  = max(0, int(ho_succ * (1 - sev * 0.70)))
                ho_att   = int(ho_att * (1 + sev * 0.30))
                sinr     = max(2, sinr - sev * 8)

            rows.append({
                "Timestamp":                  ts.strftime("%Y-%m-%d %H:%M:%S"),
                "Cell_ID":                    cell,
                "gNB_ID":                     GNBS[cell],
                "Channel_Type":               "TDD",
                "DL_Throughput_Mbps":         round(dl_tput + rng.uniform(-5, 5), 2),
                "UL_Throughput_Mbps":         round(ul_tput + rng.uniform(-2, 2), 2),
                "PRB_Utilization_DL_%":       round(min(99.9, prb_dl), 2),
                "PRB_Utilization_UL_%":       round(min(99.9, prb_dl * 0.4), 2),
                "SINR_dB":                    round(sinr, 2),
                "DL_BLER_%":                  round(min(40, bler_dl), 2),
                "RRC_Connection_Attempts":    rrc_att,
                "RRC_Connection_Success":     rrc_succ,
                "RRC_Setup_Success_Rate_%":   round(rrc_succ / rrc_att * 100, 2),
                "Handover_Attempts":          ho_att,
                "Handover_Success":           ho_succ,
                "HO_Success_Rate_%":          round(ho_succ / ho_att * 100, 2),
                "Cell_Availability_%":        round(avail, 3),
                "Active_UEs":                 int(rng.integers(10, 25)),
                "Fault_Type":                 ftype,
                "Fault_Severity":             sev,
            })
        ts += timedelta(minutes=5)

    df = pd.DataFrame(rows)
    path = OUT_DIR / "forecast_demo_kpi.csv"
    df.to_csv(path, index=False)
    print(f"KPI saved: {path}  ({len(df)} rows, {len(CELLS)} cells, {HOURS}h)")
    return df


def generate_stats():
    rows = []
    ts = START
    while ts <= NOW:
        hour_offset = (ts - START).total_seconds() / 3600
        load = 0.4 + 0.4 * np.sin(2 * np.pi * hour_offset / 24 + 1)

        for cell in CELLS:
            sev, ftype = _fault_severity(hour_offset, cell)

            # Base L1/L2 counters
            ul_bler        = rng.uniform(1.0, 3.5)
            dl_bler        = rng.uniform(0.8, 2.5)
            harq_nack      = rng.uniform(0.5, 2.0)
            mac_sched_eff  = rng.uniform(85, 95)
            rlc_drop       = rng.uniform(0.0, 0.3)
            cqi            = rng.uniform(10, 14)
            cell_avail     = rng.uniform(99.5, 100.0)

            if ftype == "prb_congestion":
                harq_nack     = harq_nack + sev * 15
                mac_sched_eff = max(20, mac_sched_eff - sev * 50)
                rlc_drop      = rlc_drop + sev * 5

            elif ftype == "snr_degradation":
                ul_bler       = ul_bler + sev * 30
                dl_bler       = dl_bler + sev * 25
                cqi           = max(1, cqi - sev * 10)
                harq_nack     = harq_nack + sev * 20

            elif ftype == "ho_failure":
                ul_bler       = ul_bler + sev * 8
                cqi           = max(3, cqi - sev * 5)

            rows.append({
                "timestamp":           ts.strftime("%Y-%m-%d %H:%M:%S"),
                "cell_id":             cell,
                "gnb_id":              GNBS[cell],
                "ul_bler_%":           round(min(60, ul_bler + rng.uniform(-0.3, 0.3)), 3),
                "dl_bler_%":           round(min(60, dl_bler + rng.uniform(-0.3, 0.3)), 3),
                "harq_nack_rate_%":    round(min(40, harq_nack + rng.uniform(-0.2, 0.2)), 3),
                "mac_sched_efficiency_%": round(max(10, mac_sched_eff + rng.uniform(-1, 1)), 2),
                "rlc_pdu_drop_rate_%": round(max(0, rlc_drop + rng.uniform(-0.05, 0.05)), 4),
                "avg_cqi":             round(max(1, cqi + rng.uniform(-0.3, 0.3)), 2),
                "cell_availability_%": round(cell_avail, 3),
                "active_ues":          int(rng.integers(8, 20)),
            })
        ts += timedelta(minutes=1)

    df = pd.DataFrame(rows)
    path = OUT_DIR / "forecast_demo_stats.csv"
    df.to_csv(path, index=False)
    print(f"Stats saved: {path}  ({len(df)} rows, {len(CELLS)} cells, {HOURS}h)")
    return df


if __name__ == "__main__":
    print(f"\nGenerating 8-hour GRADUAL DRIFT forecast demo dataset...")
    print(f"Window: {START.strftime('%H:%M')} → {NOW.strftime('%H:%M')}\n")

    print("Fault scenarios:")
    print("  PCI_2 — PRB Congestion:     starts hour 2, peaks hour 7 (gradual)")
    print("  PCI_3 — SNR Degradation:    starts hour 1, peaks hour 6 (gradual)")
    print("  PCI_4 — HO Failure trend:   starts hour 3, peak at HOUR 8.5 (FUTURE!)\n")

    kpi   = generate_kpi()
    stats = generate_stats()

    print(f"\nDemo Tips:")
    print(f"  1. Upload forecast_demo_kpi.csv with run_prediction=true")
    print(f"  2. Upload forecast_demo_stats.csv")
    print(f"  3. KPI tab will show PREDICTED future anomalies (4-hr ahead)")
    print(f"  4. PCI_4 HO failure will appear as PREDICTED (not yet detected)")
    print(f"  5. PCI_2 and PCI_3 show both current + predicted anomalies")
    print(f"\nFiles ready in data/raw/")
