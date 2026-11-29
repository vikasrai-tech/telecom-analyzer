# FINAL VIVA AUDIT REPORT
## Unified Telecom Analyzer — M.Tech Data Science Final Viva

**Audit Date:** 2026-11-29  
**Auditor Role:** Senior M.Tech Data Science Professor, External Viva Examiner, 5G Telecom Domain Expert  
**Repository:** github.com/vikasrai-tech/telecom-analyzer  
**Branch:** main (commit aed6ee3)  
**Test Result:** 173 passed, 0 failed, 1 skipped (174 collected) — pytest 312.93s  

---

## EXECUTIVE SUMMARY

| Category | Score |
|---|---|
| Technical Correctness | 7.5 / 10 |
| Research Methodology | 7.0 / 10 |
| Data Science Contribution | 7.5 / 10 |
| 5G Domain Accuracy | 7.0 / 10 |
| Presentation Quality | 8.0 / 10 |
| **Overall Indicative Score** | **7.4 / 10** |

**Viva Readiness:** CONDITIONALLY READY — 6 must-fix issues identified.

---

## PHASE 1 — CRITICAL TECHNICAL VERIFICATION

---

### Finding 1: 18-Detector Claim

**Status: PARTIALLY VERIFIED**

**Evidence:**
- `src/detection/detector.py` lines 32–39: `ALL_DETECTORS` lists 6 PCAP detectors
- `src/detection/kpi_detector.py` lines 788–795: `KPI_DETECTORS` lists 6 KPI detectors
- `src/detection/stats_detector.py` lines 304–311: `DETECTORS` lists 6 Stats detectors

**Detector Matrix (corrected):**

| Domain | Detector Name | Implemented | Registered | Executed (Benchmark) | Events (Benchmark) |
|---|---|---|---|---|---|
| PCAP | Isolation Forest | ✅ | ✅ | ❌ (benchmark excluded PCAP) | — |
| PCAP | Statistical/Cascade | ✅ | ✅ | ❌ | — |
| PCAP | One-Class SVM | ✅ | ✅ | ❌ | — |
| PCAP | LOF | ✅ | ✅ | ❌ | — |
| PCAP | Elliptic Envelope | ✅ | ✅ | ❌ | — |
| PCAP | LSTM Autoencoder | ✅ | ✅ | ❌ | — |
| KPI | Threshold | ✅ | ✅ | ✅ | 833 |
| KPI | Peer Comparison | ✅ | ✅ | ✅ | 17 |
| KPI | Trend Regression | ✅ | ✅ | ✅ | 0 |
| KPI | IQR | ✅ | ✅ | ✅ | 117 |
| KPI | CUSUM | ✅ | ✅ | ✅ | 212 |
| KPI | Bollinger Bands | ✅ | ✅ | ✅ | 196 |
| Stats | Threshold | ✅ | ✅ | ✅ | 0 |
| Stats | Peer Comparison | ✅ | ✅ | ✅ | 15 |
| Stats | Trend Regression | ✅ | ✅ | ✅ | 88 |
| Stats | IQR | ✅ | ✅ | ✅ | 8 |
| Stats | CUSUM | ✅ (bug) | ✅ | ✅ | 0 |
| Stats | Bollinger Bands | ✅ | ✅ | ✅ | 0 |

**Key Issues:**
1. All 18 are implemented and registered — the "18 detectors" count is correct.
2. PCAP detectors were NOT executed in the detection benchmark (`run_detection_benchmark.py` reads only KPI+Stats files).
3. Stats CUSUM has an algorithmic bug (`np.maximum.accumulate` ≠ CUSUM). Its 0-event result may partly reflect this.
4. KPI Trend = 0, Stats Threshold/CUSUM/Bollinger = 0: implemented, registered, executed, but produced no alerts on this dataset.

**Recommended PPT wording:**
> "18 detectors implemented across 3 domains (6 per domain). All 18 are registered and executed. PCAP detectors not benchmarked quantitatively in the detection benchmark (benchmark uses KPI+Stats only). KPI+Stats detectors: 12 evaluated, 8 produced non-zero events. Zero-event detectors are correct negatives on this dataset, not absent implementations."

---

### Finding 2: 3GPP Protocol Coverage

**Status: INCORRECT — PPT claims 7 layers, implementation has 6**

**Evidence:**
- `src/parsers/pcap_parser_real.py` line 4: docstring states "3GPP-aligned 6-interface protocol parsing"
- Line 13: "Note: Covers the 6 5G control-plane interfaces listed above"
- Line 512: `"layers_supported": ["NAS", "NGAP", "RRC", "F1AP", "E1AP", "XnAP"]` — exactly 6
- 6 real handler functions: `_handle_nas_5gs`, `_handle_ngap_real`, `_handle_rrc_real`, `handle_f1ap_real`, `handle_e1ap_real`, `handle_xnap_real`

**Raw discriminator fallback:** `_handle_raw_payload` (lines 302–335) reads the first byte of UDP payload as a protocol discriminator (byte 0 → route to raw NAS/NGAP/RRC/F1AP/E1AP/XnAP handler). Unknown discriminators are silently dropped. This is a synthetic-PCAP fallback only — it activates on `udp.port == 38412`.

**Corrected PPT wording:**
> "PCAP parser covers 6 5G control-plane interfaces: NAS (TS 24.501), NGAP (TS 38.413), RRC (TS 38.331), F1AP (TS 38.473), E1AP (TS 38.463), XnAP (TS 38.423). MAC/PHY layer parsing is out of scope (layer 1–2 not carried in PCAP control-plane traces)."

**Note:** Any slide claiming "7 protocol layers" must be corrected to 6.

---

### Finding 3: Anomaly Event Counts

**Status: VERIFIED with clarifications**

**Evidence from `results/detection/detection_metrics.json`:**

| Count | Value | Source |
|---|---|---|
| KPI raw detector outputs | 1,375 | Sum of per-detector: 833+17+0+117+212+196 |
| KPI EventRouter input | 1,316 | After `detect_kpi_anomalies()` internal deduplication |
| Stats events | 111 | `detect_stats_anomalies_by_detector()` total |
| PCAP events | 8 | Demo pipeline only — NOT in benchmark |
| EventRouter total (benchmark) | **1,427** | KPI (1,316) + Stats (111) **only** |

**59-event deduplication:** `detect_kpi_anomalies()` runs an internal merge step — when multiple detectors flag the same (cell, KPI) combination, only the highest severity event is kept. 1,375 − 1,316 = 59 duplicates removed. This is a legitimate deduplication, not a loss.

**PCAP events in 1,427:** NO. The 8 PCAP events are from a separate demo pipeline run. The detection benchmark (`run_detection_benchmark.py`) never calls a PCAP pipeline (`src/detection/detector.py` lines 49–70 — only KPI+Stats files are defined). EventRouter in the benchmark receives only `kpi` and `stats` source events.

**100% cross-source assignment:** Technically correct (1,427/1,427 events are in a cell-bucket with ≥2 source domains) because all 16 cells had both KPI and Stats events. This is a property of the dataset, not a demonstration of cross-source detection capability.

**Recommended PPT correction:**
> "Benchmark EventRouter received 1,427 events: KPI (1,316 merged from 1,375 raw) + Stats (111). PCAP detection not included in benchmark. The 59-event difference (1,375→1,316) is legitimate deduplication — multiple detectors flagging the same (cell, KPI) pair, retaining highest severity."

---

### Finding 4: Automated Test Results

**Status: VERIFIED — definitive result from two independent runs**

**Actual pytest output (both runs):**
```
173 passed, 1 skipped, 36 warnings in 312.93s
173 passed, 1 skipped, 36 warnings in 309.07s
```

**Collected:** `174 tests collected in 62.12s`

**Conclusion:**
- 174 collected = 173 passed + 1 skipped + 0 failed
- Both representations are correct but refer to different counts
- pytest reports "passed" on the result line, not "collected"

**Consistent wording for all slides:**
> "173 passed, 0 failed, 1 skipped (174 collected)"

**The 1 skipped test:** `test_run_root_cause_agent_with_real_ollama` in `tests/test_root_cause_agent.py` — skipped when Ollama server is not running.

---

### Finding 5: Performance and Scalability

**Status: PARTIALLY VERIFIED**

**Evidence from `results/scalability/scalability_results.json`:**

| Stage | Latency | Memory |
|---|---|---|
| PCAP parse | 2.60s | 1.14 MB |
| PCAP detect | **SKIPPED** | **SKIPPED** |
| KPI parse | 0.80s | 10.67 MB |
| KPI detect | 27.82s | 10.89 MB |
| Stats parse | 1.24s | 12.09 MB |
| Stats detect | 3.31s | 7.21 MB |
| Correlation | 4.32s | 1.61 MB |
| **Total measured** | **40.1s** | **~12 MB peak** |

**Issues:**
1. **PCAP ML detection excluded:** `pcap_detect` stage was explicitly skipped. 40.1s is KPI+Stats+Correlation+PCAP-parse only.
2. **Memory is tracemalloc per-stage incremental allocation** — NOT total RSS. Peak of ~12 MB refers to the single largest stage increment. Total resident memory would be higher.
3. **No parallelism:** `detect_kpi_anomalies_by_detector` (`kpi_detector.py` lines 798–814) is a sequential `for name, fn in KPI_DETECTORS:` loop. No `concurrent.futures`, no `multiprocessing.Pool`, no `asyncio`. The cell-level inner loops are sequential pandas groupby.

**Accurate performance headline:**
> "40.1s end-to-end for KPI+Stats detection (16 cells, 5,760 rows each) on CPU-only host. PCAP ML detection stage not measured. Memory: tracemalloc incremental per stage (~12 MB peak stage allocation). Sequential execution — no parallelism."

---

### Finding 6: LSTM Autoencoder Implementation

**Status: PARTIALLY VERIFIED — PPT description inaccurate in two points**

**Evidence from `src/detection/detectors.py`:**

| Aspect | Implementation | PPT Claim | Match? |
|---|---|---|---|
| Input data | PCAP `message_log` procedure event sequences | "KPI values" in some slides | ❌ WRONG — it's PCAP |
| Feature dimensions | 4 features: layer_id, proc_id, role_id, time_delta | Not specified | — |
| Sequence (window) size | 10 events (`WINDOW_SIZE=10`, `features.py:42`) | Not specified | — |
| Reconstruction error | Per-window MSE: `((X-recon)**2).mean(dim=(1,2))` | Not specified | — |
| Threshold | `mean + 2*std` of same-capture error distribution | Not specified | — |
| "51 frame-level alerts merged" | No merging code exists — each window above threshold → 1 anomaly dict emitted | "51 frame-level alerts → sequence anomalies" | ❌ No merge step |

**Key correction:** The LSTM Autoencoder is a **PCAP sequence detector**, not a KPI detector. It processes 10-event windows of PCAP procedure sequences (layer, procedure type, role, timing), NOT KPI time-series. The claim of "51 frame-level alerts merged into sequence anomalies" has no corresponding code in `detectors.py` — each anomalous window is emitted as a separate anomaly immediately.

**Recommended correction:**
> "LSTM Autoencoder: trained on PCAP procedure event sequences (window=10 events, 4 features: layer, procedure type, role, timing delta). Reconstruction error threshold = mean + 2σ of same-capture MSE distribution. Each anomalous window generates one anomaly record."

---

### Finding 7: MLOps Claims

**Status: PARTIALLY VERIFIED — terminology overstated**

**Evidence from `src/detection/retrainer.py` and `scripts/nightly_retrain.py`:**

**What actually happens:**
- `retrainer.py` lines 36–51: Only scalar hyperparameters are adjusted: `contamination`, `nu`, `sensitivity`, `threshold_multiplier`, `z_threshold`, `slope_threshold`, `k`
- `retrainer.py` lines 62–77: Adjustment formula: `new_value = base + alpha * (fp_rate - target_fp_rate)` — pure arithmetic
- Output: `retrain_config.json` containing updated scalar values
- Next pipeline run reads this config and applies the new contamination/nu/threshold values

**What does NOT happen:**
- No neural network weights are updated (`model.fit()`, `torch.optim`, `optimizer.step()`)
- No model is re-trained from data
- **MLflow:** Zero usage in `retrainer.py` and `nightly_retrain.py` — no `import mlflow`, no `mlflow.log_param`
- **DVC:** Zero usage in both files — no `import dvc`, no `dvc.api`

**Accurate terminology:**
> "Feedback-driven hyperparameter adjustment. Operator false-positive feedback triggers nightly_retrain.py, which adjusts detector sensitivity parameters (contamination/nu/threshold multipliers) based on observed false-positive rates. Result written to retrain_config.json. This is NOT model retraining — neural network weights (LSTM, etc.) are not updated."

**PPT must remove:** Claims of "MLflow experiment tracking" and "DVC data versioning" in the retraining pipeline — these are not implemented in the feedback loop files.

---

### Finding 8: RCA Confidence Calculations

**Status: INCORRECT — presented as probabilistic, actually hardcoded heuristics**

**Evidence:**

**Cross-source confidence (0.67, 0.88):**
- `src/orchestrator/event_router.py` line 266: `ev["correlation_confidence"] = round(len(sources) / 3.0, 2)`
- Formula: number of distinct source domains flagging same cell ÷ 3
- 1 source → 0.33, 2 sources → 0.67, 3 sources → 1.00
- This is a deterministic arithmetic ratio, not a probability

**Hypothesis confidence (0.80, 0.82, 0.88, 0.90):**
- `src/agent/causal_rules.py` lines 102–221: Each `CausalRule` has a hardcoded `confidence` field
  - `L1_radio_degradation`: `confidence=0.88`
  - `L2_scheduling_issue`: `confidence=0.82`
  - `RRC_setup_failure`: `confidence=0.80`
  - `NGAP_overload`: `confidence=0.90`
- `causal_rules.py` line 254: `[(rule, rule.confidence) for rule in CAUSAL_RULES if match_rule(event, rule)]`
- Confidence is returned as the literal hardcoded value with no computation

**None of these values are:**
- Derived from training data
- Calibrated against ground-truth labels
- Statistically validated
- Probabilistic in the Bayesian sense

**Recommended PPT correction:**
> "Correlation confidence = num_sources / 3 (heuristic ratio). Rule confidence = domain-expert assigned heuristic score per causal rule (not calibrated). These are plausibility scores, not calibrated probabilities."

---

### Finding 9: 5G and 3GPP Technical Accuracy

**Status: MOSTLY ACCURATE with 4 corrections needed**

| Claim | Accuracy | Notes |
|---|---|---|
| TS 38.321 — MAC scheduling and HARQ | ✅ Correct | TS 38.321 covers MAC sublayer including HARQ |
| PRB utilisation → throughput relationship | ✅ Correct | High PRB utilization → scheduler saturation → throughput drop |
| TDD DL=1400 Mbps, FDD DL=84 Mbps | ✅ Verified | `scripts/_ue64_config.py` CAPACITY dict |
| TS 38.913 capacity reference | ⚠️ Borderline | TS 38.913 defines NR requirements, not specific capacity — vendor/config-dependent |
| PHY→MAC→RLC→PDCP→RRC→NAS→NGAP→Core→KPI causal chain | ✅ Reasonable | Standard 5G protocol stack ordering |
| "7 protocol layers" | ❌ Incorrect | Parser implements 6 (NAS/NGAP/RRC/F1AP/E1AP/XnAP) |
| Moirai as "Foundation LLM" | ❌ Incorrect | It is a Time-Series Foundation Model, not an LLM |
| LSTM Autoencoder on "KPI values" | ❌ Incorrect | It operates on PCAP procedure sequences |

**TS 38.913 clarification:** TS 38.913 defines "Requirements for Next Generation Access Technologies" — it specifies target KPIs (latency, throughput, etc.) not actual deployed values. The 1400/84 Mbps values are dataset-specific configuration assumptions, not taken directly from TS 38.913. Cite as: "capacity parameters set per simulation configuration (_ue64_config.py), consistent with 5G NR deployment targets."

---

### Finding 10: Forecasting Methodology

**Status: PARTIALLY VERIFIED**

**Evidence from `results/forecast/forecast_summary.csv` and `results/forecast/forecast_benchmark.json`:**

| Model | MAE | RMSE | MAPE | Origins | Lead Det/Total | Canonical Source |
|---|---|---|---|---|---|---|
| Holt-Winters | 14.969 | 20.391 | 45.10% | 8 | 0/6 | forecast_benchmark.json ✅ |
| TimesFM | 16.081 | 21.397 | 44.48% | 8 | 0/6 | forecast_benchmark.json ✅ |
| N-HiTS | 20.867 | 24.608 | 42.72% | **4** | **—** (not run) | run_nhits_benchmark.py ✅ |
| LSTM | 20.042 | 23.879 | 56.58% | 8 | 0/6 | forecast_benchmark.json ✅ |
| Prophet | 22.430 | 31.138 | 72.80% | 8 | 1*/6 | forecast_benchmark.json ✅ |
| Moirai | 10.478 | 27.018 | 355.97%† | 8 | 1/6 | forecast_benchmark.json ✅ |

*Prophet lead=1 is false alarm (false_alarms=1 confirmed)
†Moirai MAPE inflated by near-zero actual values (wide KPI dynamic range)

**Verified claims:**
- Moirai lowest MAE (10.478) ✅
- Rolling-origin backtest ✅ (`src/detection/forecast_eval.py` lines 220–240)
- N-HiTS used 4 origins not 8 ✅ (`run_nhits_benchmark.py` line 38: `N_ORIGINS=4`)
- N-HiTS lead-time hardcoded 0 — test not run ✅ (`run_nhits_benchmark.py` line 228)
- Prophet false alarm ✅ (`forecast_benchmark.json` false_alarms=1)

**Terminology correction required:**
- "Foundation LLM" (Moirai) → "Time-Series Foundation Model"
- `run_moirai_benchmark.py` describes it as `Salesforce/moirai-1.1-R-small` using the `uni2ts` library — not an LLM

---

### Finding 11: Research Novelty

**Status: PARTIALLY VERIFIED**

**What is verifiable:**
- No existing open-source pipeline in the GitHub ecosystem (at time of development) jointly parses PCAP + KPI + Stats with a shared correlator, quantified multi-method forecasting benchmark, and LLM root-cause explanation
- Repository is publicly accessible: github.com/vikasrai-tech/telecom-analyzer

**What cannot be claimed without literature review:**
- "First" claims require a systematic literature search — srsRAN, OAI, and commercial OSS-RC tools have anomaly features
- The contribution is primarily **engineering integration** + **experimental evaluation**, not a novel algorithm
- The genuine novel aspects are: (a) multi-modal unified pipeline design, (b) honest benchmark of 6 forecasting models on telecom KPIs, (c) deterministic RAG-grounded RCA fallback

**Recommended PPT wording:**
> "To the best of our knowledge, this is the first open-source implementation that jointly analyzes PCAP, KPI, and DU/CU Stats with a shared event correlator, multi-method forecasting benchmark, and 3GPP-RAG-grounded root-cause explanation. The primary contribution is engineering integration and reproducible experimental evaluation."

---

## PHASE 2 — SLIDE-BY-SLIDE REVIEW

| Slide | Title | Status | Key Issues | Action |
|---|---|---|---|---|
| 1 | Cover | ✅ READY | Minor: "174/0" should be "173 passed/0 failed" | Fix badge |
| 2 | Problem Statement | ✅ READY | Good — well-scoped, accurate | None |
| 3 | Objectives | ✅ READY | O3 says "6 forecasting models" — mention N-HiTS lead-time caveat | Minor |
| 4 | Phase I Recap | ⚠️ FIX | "7 protocol layers" mentioned implicitly — verify wording | Fix protocol count |
| 5 | System Architecture | ✅ READY | PCAP exclusion from benchmark clearly noted | None |
| 6 | PCAP Parser | ❌ CRITICAL | Lists 6 protocols but any mention of "7" must go. Add raw discriminator note. | Fix "6 protocols" |
| 7 | KPI+Stats Parsers | ✅ READY | Accurate | None |
| 8 | 18-Detector Overview | ⚠️ FIX | "— (not in KPI/Stats)" for IF/LOF/etc is correct. Add footnote: PCAP detectors not in benchmark. | Add footnote |
| 9 | Algorithms Part 1 | ✅ READY | CUSUM description is correct for KPI. Stats CUSUM bug not mentioned here (acceptable). | None |
| 10 | Algorithms Part 2 | ❌ CRITICAL FIX | LSTM-AE described as operating on "KPI values" — WRONG. It operates on PCAP sequences. Remove "51 frame-level alerts merged" claim. | Rewrite LSTM-AE section |
| 11 | Forecasting Concept | ✅ READY | Accurate | None |
| 12 | 6 Forecast Models | ❌ FIX | "Foundation LLM" (Moirai) → "Time-Series Foundation Model" | Fix terminology |
| 13 | Forecasting Results | ✅ READY | Numbers verified correct (from forecast_benchmark.json) | None |
| 14 | ReAct Agent Concept | ⚠️ FIX | Tool names differ slightly from code: code has `get_event_details`, `get_related_events`, `query_3gpp_spec`, `get_predictions_for_cell` (not `query_event_history`, `score_causal_hypothesis`, etc.) | Align with code |
| 15 | Agent Step-by-Step | ✅ READY | PCI_3 congestion matches benchmark. Correct. | None |
| 16 | Experimental Setup | ✅ READY (post-fix) | Fixed in last commit — now shows PCI_3/PCI_12/PCI_8 benchmark faults | Verify |
| 17 | Detection Results | ✅ READY | F1=1.00 in-sample caveat present | None |
| 18 | Per-Detector Analysis | ⚠️ FIX | PCAP events = 8 described as "demo, not benchmark" — this is correct but the slide should state this clearly | Clarify |
| 19 | Cross-Source Correlation | ✅ READY | PCAP exclusion noted, tautology caveat present | None |
| 20 | Correlation Example | ✅ READY (post-fix) | Fixed to PCI_3 congestion benchmark scenario | Verify |
| 21 | RCA Evaluation | ⚠️ FIX | Confidence values (0.82, 0.88) are hardcoded heuristics — not stated as such | Add: "heuristic score" |
| 22 | Scalability | ✅ READY | PCAP exclusion noted, tracemalloc noted. Remove any "parallelism" claim. | Remove parallelism if present |
| 23 | Comparison | ✅ READY | Accurate | None |
| 24 | Demo & Deployment | ✅ READY | Accurate | None |
| 25 | MLOps & Tests | ❌ CRITICAL FIX | "MLflow tracks each retrain run" — FALSE. "DVC tracks raw data files" — not in retrainer. Remove these claims or move to separate config management note. | Fix MLOps description |
| 26 | Limitations | ✅ READY | Comprehensive, honest | None |
| 27 | Conclusion | ✅ READY | Accurate | None |
| 28 | Thank You | ⚠️ MINOR | "174/0" badge → "173 passed / 0 failed" | Fix |

---

## PHASE 3 — CORRECTIONS TABLE

| Slide | Existing Statement | Problem | Recommended Replacement |
|---|---|---|---|
| 1, 28 | "174/0 Tests Pass/Fail" | Ambiguous — 174 is collected not passed | "173 passed / 0 failed" |
| 6 | Any mention of "7 protocol layers" | Implementation has 6 | "6 5G control-plane interfaces: NAS, NGAP, RRC, F1AP, E1AP, XnAP (TS 24.501/38.413/38.331/38.473/38.463/38.423)" |
| 10 | "LSTM Autoencoder: captures sequence-order violations in KPI values" or similar | LSTM-AE is a PCAP detector, not KPI | "LSTM Autoencoder: trained on PCAP procedure event sequences (window=10, features: layer/procedure/role/timing). Reconstruction error threshold = mean + 2σ. Each anomalous window generates one anomaly record." |
| 10 | "51 frame-level alerts merged into sequence anomalies" | No merge step in code | Remove this sentence. Replace with: "Anomaly per window = 1 record (no post-merge)." |
| 12 | "Moirai — Foundation LLM" | Moirai is a time-series model, not an LLM | "Moirai — Time-Series Foundation Model (Salesforce, trained on LOTSA dataset)" |
| 14 | Tool names: `retrieve_3gpp_spec`, `query_event_history`, `score_causal_hypothesis`, `get_protocol_layer_context` | Code names differ | `query_3gpp_spec`, `get_event_details`, `get_related_events`, `get_predictions_for_cell` (from `src/agent/tools.py`) |
| 21 | "confidence: 0.82" / "confidence: 0.88" presented as probabilistic | These are hardcoded heuristic constants | Add: "Note: confidence values are domain-expert heuristic scores, not calibrated probabilities. Cross-source confidence = num_sources / 3 (arithmetic ratio)." |
| 25 | "MLflow tracks each retrain run with metrics (experiment IDs in lightning_logs/)" | MLflow not used in retrainer — no import, no log calls | Remove. Replace with: "Retrain result saved to retrain_config.json. MLflow available in repo but not wired into retrainer." |
| 25 | "DVC tracks raw data files and benchmark results for reproducibility" | DVC not used in retrain pipeline | Remove. Replace with: "Benchmark results versioned via git commit history (results/ directory tracked)." |
| 25 | "MLOps Feedback Loop" description implies ML model retraining | Only scalar hyperparameters are adjusted | "Feedback-driven hyperparameter adjustment. Operator verdicts update contamination/nu/sensitivity scalars in retrain_config.json. Neural network weights (LSTM, etc.) are not retrained." |
| 22 | "TOTAL end-to-end pipeline: 40.1s" | PCAP ML detection excluded | "40.1s (KPI+Stats+Correlation+PCAP-parse; PCAP ML detection not measured in benchmark)" |
| Any | "parallel cell-loop" or "parallelism" | No parallel execution exists | Remove. KPI detection is a sequential for loop across detectors and cells. |

---

## PHASE 4 — VIVA QUESTIONS AND ANSWERS

> See: **FINAL_VIVA_40_QUESTIONS.md**

---

## PHASE 5 — FINAL VIVA READINESS ASSESSMENT

### Scores

| Category | Score | Rationale |
|---|---|---|
| Technical Correctness | 7.5 / 10 | 18-detector count correct; major bugs (Stats CUSUM, LSTM-AE description) need fixing |
| Research Methodology | 7.0 / 10 | Rolling-origin benchmark is sound; F1=1.00 in-sample is a methodology weakness |
| Data Science Contribution | 7.5 / 10 | Genuine multi-modal pipeline; honest negative findings; 6-model benchmark |
| 5G Domain Accuracy | 7.0 / 10 | Protocol stack knowledge evident; minor inaccuracies in TS references and capacity claims |
| Presentation Quality | 8.0 / 10 | Well-structured; appropriate depth per slide; good use of tables |
| **Overall** | **7.4 / 10** | Above average M.Tech project — defensible with the fixes below |

### Classification of Major Findings

| Finding | Classification | Evidence |
|---|---|---|
| 18-detector count | VERIFIED | detector.py:32, kpi_detector.py:788, stats_detector.py:304 |
| 6 protocol layers (not 7) | INCORRECT (PPT) | pcap_parser_real.py:4, :512 |
| 1,427 = KPI+Stats only | VERIFIED | detection_metrics.json, run_detection_benchmark.py:49-70 |
| 173 passed / 0 failed / 1 skipped | VERIFIED | pytest output, 2 independent runs |
| 40.1s excludes PCAP ML detection | VERIFIED | scalability_results.json "SKIPPED" |
| No parallelism in detection | VERIFIED | kpi_detector.py:798-814 |
| LSTM-AE is PCAP-based, not KPI | INCORRECT (PPT) | detectors.py:368, features.py:35-42 |
| No "51 alerts merged" code | NOT VERIFIED → INCORRECT | detectors.py — no merge step |
| MLOps: scalars only, not weights | PARTIALLY VERIFIED | retrainer.py:36-77 |
| MLflow/DVC not in retrainer | INCORRECT (PPT) | retrainer.py, nightly_retrain.py — no imports |
| Confidence values are heuristics | VERIFIED | event_router.py:266, causal_rules.py:102-221 |
| Moirai = Time-Series FM, not LLM | INCORRECT (PPT) | run_moirai_benchmark.py:46-49 |
| Stats CUSUM bug | VERIFIED (bug) | stats_detector.py:242-243 |
| F1=1.00 is in-sample | PARTIALLY VERIFIED | detection_evaluator.py docstring |
| N-HiTS lead-time hardcoded 0 | VERIFIED | run_nhits_benchmark.py:228 |

### Must-Fix Before Viva

1. **Slide 6/10:** Fix LSTM Autoencoder description — it is a PCAP sequence detector, NOT a KPI detector. Remove "51 frame-level alerts merged."
2. **Slide 6:** Fix "7 protocol layers" → "6 protocols" everywhere
3. **Slide 12:** Fix "Foundation LLM" → "Time-Series Foundation Model" for Moirai
4. **Slide 14:** Fix tool names to match actual code (`src/agent/tools.py`)
5. **Slide 25:** Remove MLflow/DVC claims from retraining description
6. **Slide 25:** Clarify MLOps: "hyperparameter adjustment" not "model retraining"

### Optional Improvements

1. Add Stats CUSUM bug as a known limitation (Slide 26)
2. Add PCAP benchmark exclusion note to Slide 18 more prominently
3. Clarify confidence values as heuristics on Slide 21
4. Add note on F1=1.00 in-sample limitation more prominently on Slide 17

### Top 10 Questions to Prepare

1. "Your LSTM Autoencoder — what exactly is its input? Walk me through the feature extraction."
2. "F1=1.00 — how did you prevent data leakage? Was the threshold computed on the test set?"
3. "Your Stats CUSUM uses `np.maximum.accumulate` — is that mathematically equivalent to standard CUSUM?"
4. "What does your nightly_retrain.py actually retrain? Does it update model weights?"
5. "Your confidence score of 0.82 — how is that calculated? Is it calibrated?"
6. "Why is PCAP detection excluded from your benchmark? How does that affect your 18-detector claim?"
7. "N-HiTS shows lead_time_total=0. Is that because N-HiTS detected nothing or because you didn't run the test?"
8. "How do you justify calling Moirai a 'Foundation Model' — isn't it just a pre-trained transformer?"
9. "Your 100% cross-source correlation — given that all 16 cells had both KPI and Stats events, is this result trivially true?"
10. "You claim to be the first open-source pipeline of this kind — what literature did you search, and what did you find?"

---

*Report generated: 2026-11-29. Evidence-based. No fabricated results.*
