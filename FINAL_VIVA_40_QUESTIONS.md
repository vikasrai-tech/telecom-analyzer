# FINAL VIVA — 40 CHALLENGING QUESTIONS WITH ANSWERS
## Unified Telecom Analyzer — M.Tech Data Science

**Prepared:** 2026-11-29  
**Purpose:** Pre-viva preparation for external examiner questions

---

## SECTION 1: 5G Architecture and Protocol Stack (Q1–Q7)

---

**Q1. Can you explain the 5G control-plane protocol stack and where your PCAP parser sits in it?**

**Answer:**
5G separates the user plane (data) from the control plane (signalling). The control-plane stack relevant to our parser is:

- **NAS (TS 24.501):** Non-Access Stratum — signalling between UE and AMF (5G Core). Handles registration, authentication, PDU session establishment. Runs over NGAP.
- **NGAP (TS 38.413):** NG Application Protocol — between gNB and AMF. Carries Initial Context Setup, Handover Preparation, UE Context Release.
- **RRC (TS 38.331):** Radio Resource Control — between UE and gNB. Handles radio bearer setup, reconfiguration, measurement reports, reestablishment.
- **F1AP (TS 38.473):** F1 interface between gNB-DU and gNB-CU-CP.
- **E1AP (TS 38.463):** E1 interface between gNB-CU-CP and gNB-CU-UP. Manages PDCP bearer contexts.
- **XnAP (TS 38.423):** Xn interface between gNBs for inter-gNB handover.

Our parser covers these 6 control-plane interfaces. MAC/PHY layers are not carried in control-plane PCAP traces.

---

**Q2. Why is there no MAC or PHY layer parsing in your PCAP parser?**

**Answer:**
MAC and PHY are Layer 1/2 functions implemented in the radio hardware/software stack (e.g., srsRAN gNB-DU). They are not carried as named protocols in standard Wireshark/pyshark-visible PCAP captures, which capture Ethernet/IP/UDP encapsulated signalling. PHY metrics (SINR, BLER, PRB utilization) are captured through DU/CU stats exports (our Stats domain), not PCAP. This is a correct design choice, not a gap.

---

**Q3. What is the difference between TDD and FDD in 5G, and how does it affect your capacity model?**

**Answer:**
- **TDD (Time Division Duplex):** DL and UL share the same frequency band, alternating in time slots. Allows flexible DL/UL ratio. Higher peak DL throughput. Used in mmWave and mid-band 5G.
- **FDD (Frequency Division Duplex):** DL and UL use separate frequency bands simultaneously. More predictable latency. Lower peak throughput per cell.

In our dataset, TDD cells (PCI 1–8) have DL capacity 1,400 Mbps, UL 100 Mbps. FDD cells (PCI 9–16) have DL 84 Mbps, UL 50 Mbps. These are simulation configuration parameters set in `scripts/_ue64_config.py`. The KPI Threshold detector normalizes throughput against these capacities — this is why FDD cells generate more threshold violations (their lower absolute capacity makes threshold breaches more frequent).

---

**Q4. What is PRB utilization and why does it matter for anomaly detection?**

**Answer:**
PRB (Physical Resource Block) is the minimum resource unit in 5G NR scheduling. Each PRB is 180 kHz wide × 1 slot (0.5ms). PRB utilization % = (number of occupied PRBs / total PRBs) × 100.

When PRB utilization exceeds ~80–90%, the MAC scheduler is saturated — it cannot accommodate new data transmission requests. This causes:
- HARQ retransmissions (more airtime per packet)
- RRC setup rejections (no resources for new UE bearers)
- Throughput collapse (scheduler prioritizes retransmissions over new data)

In our system, the KPI Threshold detector flags PRB utilization > 90% as Critical. This is consistent with 3GPP guidance on congestion identification.

---

**Q5. What is HARQ and what does a rising HARQ NACK rate indicate?**

**Answer:**
HARQ (Hybrid Automatic Repeat reQuest) is a MAC-layer error correction mechanism. The receiver sends ACK (data received correctly) or NACK (data received with errors, requesting retransmission). HARQ combines FEC (Forward Error Correction) with ARQ (Automatic Repeat Request).

A rising HARQ NACK rate indicates:
- PHY layer degradation (poor SINR → more decoding errors)
- RF interference or coverage hole
- UE moving to cell edge

This is a leading indicator of throughput degradation — the gNB wastes PRBs on retransmissions, leaving fewer for new data. In our causal chain: PHY SINR degrades → HARQ NACKs rise → PRB waste → MAC scheduler pressure → throughput collapse.

---

**Q6. Explain the relationship between SINR, BLER, and cell throughput.**

**Answer:**
- **SINR (Signal-to-Interference-plus-Noise Ratio):** Measures radio signal quality. Higher SINR → higher modulation order (e.g., 256-QAM), more bits per PRB.
- **BLER (Block Error Rate):** Fraction of transport blocks received in error before HARQ retransmission. Target BLER ≈ 10%.
- **Throughput = PRBs × bits-per-PRB × (1 − BLER)**

When SINR degrades: BLER rises → gNB adapts to lower modulation (fewer bits/PRB) via link adaptation → throughput drops even if PRB count unchanged. If SINR degrades severely, effective throughput may approach zero even with 100% PRB allocation.

---

**Q7. What is the purpose of NGAP and when do NGAP errors indicate a network fault?**

**Answer:**
NGAP (TS 38.413) is the control-plane protocol between gNB and 5G Core AMF. Key procedures:
- Initial UE Message (UE registration trigger)
- Initial Context Setup (allocate radio bearer, establish DRB)
- Handover Preparation / Resource Allocation (inter-gNB handover)
- UE Context Release (RRC release, idle transition)

NGAP errors that indicate faults:
- `Initial Context Setup Failure` → AMF or gNB resource exhaustion
- `Handover Preparation Failure` → Target cell congestion or radio failure
- `UE Context Release` with cause `radio-connection-with-ue-lost` → Radio link failure

In our system, NGAP failures contribute to the PCAP anomaly count and feed into the EventRouter for cross-source correlation.

---

## SECTION 2: PCAP Parsing and Protocol Decoding (Q8–Q12)

---

**Q8. How does pyshark work, and what is its limitation for synthetic PCAPs?**

**Answer:**
pyshark is a Python wrapper around Wireshark's tshark command-line dissector. It reads PCAP files and returns packets with protocol-layer attributes (e.g., `pkt.ngap.procedure_code`). It requires tshark to be installed.

Limitation for synthetic PCAPs: Synthetic PCAPs (generated by scripts) may not have correctly structured protocol headers that tshark can dissect. If tshark cannot identify the protocol, pyshark returns a generic packet with no named layers.

Our solution: a raw discriminator fallback (`_handle_raw_payload`) that reads the first byte of UDP payload (port 38412) as a protocol discriminator and manually parses the payload using our own parsing functions. This allows synthetic PCAP analysis without pyshark dissection.

---

**Q9. What is a "cause code" in 5G signalling, and how do you use it for anomaly detection?**

**Answer:**
Cause codes are enumerated values in 3GPP procedures that indicate WHY a procedure failed. Example in NGAP: `cause.radioNetwork = handoverDesirableForRadioReasons` or `cause.nas = normal-release`.

In our Statistical/Cascade detector, cause code concentration is one of 5 rules:
- Rule R3: If a large fraction of procedure outcomes carry the same cause code (e.g., >70% of releases cite `radio-connection-with-ue-lost`), this indicates a systematic fault rather than random failures.

This provides diagnostic specificity — we know not just that failures occurred but which layer/reason caused them.

---

**Q10. How does your LSTM Autoencoder detect PCAP anomalies? What features does it use?**

**Answer:**
The LSTM Autoencoder in `src/detection/detectors.py` operates on PCAP procedure event sequences, NOT KPI time-series.

**Input features** (from `src/detection/features.py`):
1. `layer_id`: which protocol layer (NAS/NGAP/RRC etc., normalized 0–1)
2. `proc_id`: procedure vocabulary index (e.g., Registration vs. Handover, normalized)
3. `role_id`: role in procedure (request/response/reject/timeout, normalized 0–1)
4. `time_delta`: seconds since previous event (capped 60s, normalized)

**Mechanics:**
- Window size: 10 consecutive events
- Architecture: LSTM encoder (hidden_dim=32) → bottleneck → LSTM decoder
- Loss: per-window MSE between input and reconstructed sequence
- Threshold: mean + 2σ of same-capture MSE distribution (trained on same data)
- Anomaly: each window with MSE > threshold → 1 anomaly record (no merging step)

**Limitation:** Threshold is trained and evaluated on the same capture (no held-out test set). The model learns the "normal" pattern of this specific capture.

---

**Q11. Can your PCAP parser handle real production network captures?**

**Answer:**
Our primary parser (`pcap_parser_real.py`) uses pyshark, which can handle any real PCAP from Wireshark captures — including real srsRAN, OAI, or commercial gNB traces. The parser maps pyshark's protocol attributes to our schema.

Limitations:
1. Requires tshark installation
2. The parser is calibrated for the 6 control-plane protocols — application-layer traffic (HTTP/2, QUIC) is not analysed
3. Protocol attribute names differ slightly between vendors (e.g., Wireshark's NGAP dissector may use different field names for different firmware versions)
4. The raw discriminator fallback is only for our synthetic test PCAPs and would not apply to real captures

---

**Q12. What does "event sequence anomaly" mean in the context of your PCAP LSTM detector?**

**Answer:**
In 5G signalling, procedures follow defined sequences. For example, UE registration should follow: Registration Request → Authentication → Security Mode → Registration Complete. A sequence anomaly occurs when this order is violated:
- Out-of-order messages (Security Mode before Authentication)
- Missing steps (Registration Complete without prior Authentication)
- Unexpected message types in a procedure context

The LSTM Autoencoder learns the normal distribution of 10-event windows from the training capture. High reconstruction error on a window means the sequence of (layer, procedure, role, timing) in that window does not match learned normal patterns, suggesting a protocol violation or unusual procedure flow.

---

## SECTION 3: Anomaly Detection Algorithms (Q13–Q19)

---

**Q13. What is CUSUM and how is it different from a simple threshold detector?**

**Answer:**
CUSUM (Cumulative Sum, Page 1954) detects gradual drift by accumulating deviations from a baseline:
```
S+[i] = max(0, S+[i-1] + (x[i] - μ - k))
```
where k is the slack (reference value, typically 0.5σ), H is the threshold.

**Key difference from threshold:**
- **Threshold:** fires when x[i] > static_limit — catches only point spikes
- **CUSUM:** fires when the cumulative sum of small deviations exceeds H — catches gradual, sustained drift that never crosses the absolute threshold

Example: throughput dropping by 5% per hour for 3 hours. Each individual reading is below the threshold, but CUSUM accumulates the drift and fires after 3 hours.

**Important note:** Our KPI CUSUM is correctly implemented (`kpi_detector.py` lines 659–661). Our Stats CUSUM has a bug — `np.maximum.accumulate` computes running maximum, not cumulative sum. This is a known limitation, documented as future work.

---

**Q14. Explain Isolation Forest and why it was chosen for PCAP anomaly detection.**

**Answer:**
Isolation Forest (Liu et al., 2008) isolates anomalies by randomly partitioning the feature space. Anomalous points, being unusual, are isolated in fewer splits — they have shorter path lengths in the random trees.

**Why chosen for PCAP:**
- PCAP procedure features are multi-dimensional (layer, procedure type, outcome, timing)
- No labelled anomaly examples needed (unsupervised)
- Efficient: O(n log n) training, O(1) scoring per point
- Robust: effective for small, sparse anomaly sets

In our implementation: `contamination=0.15` (expected 15% anomalous), 200 trees. Applied to procedure-level feature vectors from the PCAP parser.

---

**Q15. What is Bollinger Bands in the context of anomaly detection?**

**Answer:**
Bollinger Bands (Bollinger 2001) define a dynamic envelope around a time series:
- Middle Band = rolling mean (window=5 in our implementation)
- Upper Band = rolling mean + 2σ (rolling std)
- Lower Band = rolling mean - 2σ

Anomaly: value exits the bands (above upper or below lower).

**Key property:** The bands adapt to the signal's current variability. When a KPI is volatile, bands widen; when stable, they narrow. This catches relative deviations from recent behaviour, not absolute threshold violations.

**Why useful:** A throughput value of 500 Mbps might be normal at peak hours but anomalous at off-peak — Bollinger Bands capture this contextual variation that a static threshold misses.

---

**Q16. What is the difference between IQR and standard deviation for outlier detection?**

**Answer:**
Both detect outliers but differ in robustness:

| Property | IQR (Tukey Fence) | Standard Deviation |
|---|---|---|
| Resistance to outliers | High (uses quartiles) | Low (mean/std affected by outliers) |
| Distribution assumption | None | Gaussian |
| Threshold | Q1 − k×IQR, Q3 + k×IQR (k=1.5 or 3) | μ ± zσ (z=2 or 3) |

**When to use IQR:** Data with heavy tails or when outliers may already be in the training set (can't use std). Our Stats IQR uses k=3 (wider fence than KPI's k=1.5) to be less aggressive on L1/L2 counters which have naturally higher variance.

---

**Q17. How does One-Class SVM work, and what does `nu` control?**

**Answer:**
One-Class SVM (Schölkopf et al., 2001) learns a boundary enclosing the normal data in a feature space (using RBF kernel for our PCAP features). Points outside the boundary are anomalies.

**`nu` parameter:** An upper bound on the fraction of training samples that can be outside the boundary AND a lower bound on the fraction of support vectors. `nu=0.15` means at most 15% of training data can be classified as anomalous.

**Why useful:** Unlike Isolation Forest which measures path length, OC-SVM learns an explicit non-linear decision boundary. Effective for multi-modal normal distributions where normal data forms clusters in feature space.

---

**Q18. Why does your Stats Count-Threshold achieve F1=1.00? Is this result generalizable?**

**Answer:**
The Stats Count-Threshold computes, for each cell, the total count of anomaly events detected across all Stats detectors. It then flags cells with count > mean + 1.5σ across all 16 cells.

It achieves F1=1.00 on this dataset because:
1. The 3 injected fault cells (PCI_3/PCI_8/PCI_12) produce dramatically more anomaly events than normal cells (the faults are severe and sustained)
2. The threshold (mean + 1.5σ) cleanly separates 3 outlier cells from 13 normal cells
3. The threshold is computed from the same 16 cells being evaluated (in-sample)

**Generalizability:** Limited. This result is not generalizable because:
- The threshold is in-sample — no hold-out validation
- With subtler faults (gradual drift or brief outages), fault cells may not produce dramatically more events
- With more cells or different fault types, the statistical separation may not hold

This is explicitly acknowledged as a limitation in our report.

---

**Q19. Your Stats CUSUM is algorithmically incorrect. How would you fix it?**

**Answer:**
Current incorrect code (`stats_detector.py` lines 242–243):
```python
cusum_pos = np.maximum.accumulate(np.maximum(z - slack, 0))
cusum_neg = np.maximum.accumulate(np.maximum(-z - slack, 0))
```

`np.maximum.accumulate` returns running maximum (never decreases), not cumulative sum (resets to 0 when drift reverses). This causes false persistent alarms.

**Correct implementation** (matching KPI CUSUM in `kpi_detector.py`):
```python
cusum_pos, cusum_neg = 0.0, 0.0
alarms = []
for i, zi in enumerate(z_scores):
    cusum_pos = max(0.0, cusum_pos + zi - slack)
    cusum_neg = max(0.0, cusum_neg - zi - slack)
    if cusum_pos > threshold or cusum_neg > threshold:
        alarms.append(i)
        cusum_pos = 0.0  # reset after alarm
        cusum_neg = 0.0
```

The fix requires replacing the vectorized accumulate with an explicit loop (or equivalent recursive computation). This would be a Priority 1 improvement in a next version.

---

## SECTION 4: Forecasting Methodology (Q20–Q26)

---

**Q20. What is rolling-origin backtesting and why is it better than a simple train/test split?**

**Answer:**
Rolling-origin backtesting (also called time-series cross-validation) slides the training window forward through N origins:
- Origin 1: train on data[0:t1], test on data[t1:t1+h]
- Origin 2: train on data[0:t2], test on data[t2:t2+h]
- ...
- Origin N: train on data[0:tN], test on data[tN:tN+h]

**Advantages over single train/test split:**
1. N error estimates instead of 1 — more statistically reliable
2. Tests model on multiple different time periods — reduces temporal bias
3. Reflects real-world deployment: model always trained on past, tested on future
4. Exposes whether model degrades over time (drift detection)

In our benchmark: 8 origins, horizon=4h, seed=42 for reproducibility.

---

**Q21. Why does Moirai have the lowest MAE but the highest MAPE (355%)?**

**Answer:**
MAE (Mean Absolute Error) = average absolute difference between prediction and actual.  
MAPE (Mean Absolute Percentage Error) = average of |actual − predicted| / |actual|.

**Why they can disagree:**
When actual values are near zero (e.g., a KPI column recording failure rates that are normally 0.0–0.5%), a small absolute error of, say, 0.3 produces MAPE = 0.3/0.1 = 300%. MAPE inflates catastrophically when actuals approach zero.

Moirai, as a foundation model trained on diverse time-series, may produce predictions that are absolutely close to true values (hence low MAE) but are proportionally large when actuals are near zero.

**Conclusion:** For telecom KPIs with wide dynamic range (0–1400 Mbps throughput, 0–100% PRB utilization), MAE is a more reliable metric than MAPE. Moirai's performance should be quoted using MAE=10.48 as the primary metric, with the MAPE caveat explicitly stated.

---

**Q22. What is the difference between Holt-Winters and LSTM for time-series forecasting?**

**Answer:**
| Property | Holt-Winters | LSTM |
|---|---|---|
| Type | Statistical | Neural (sequential) |
| Parameters | 3 smoothing parameters (α, β, γ) + seasonal init | Millions of weights |
| Training data | Current series only | Same series (or pre-trained) |
| Assumption | Additive/multiplicative trend + seasonality | Learned from data, no structural assumption |
| Computation | Very fast (seconds) | Slower (seconds to minutes) |
| Lead-time | 0 (this dataset) | 0 (this dataset) |
| MAE (ours) | 14.969 | 20.042 |

**Why HW outperforms LSTM here:** Our KPI series have clear diurnal seasonality (load peaks in business hours). Holt-Winters explicitly models this seasonality. LSTM must learn it from limited 10-hour training data, which is insufficient for a robust neural model.

---

**Q23. Prophet detected lead=1 out of 6 — but you say this is a false alarm. How do you know?**

**Answer:**
In our benchmark, `forecast_benchmark.json` records `false_alarms=1` for Prophet alongside `lead_time_detected=1`. The `evaluate_anomaly_lead_time()` function in `src/detection/forecast_eval.py` checks:
1. For each ground-truth anomaly window, walk backward — does the model flag an alarm before onset?
2. Also scan for alarms OUTSIDE any anomaly window — these are false alarms.

For Prophet's 1 lead detection: the alarm fired before a ground-truth window (counted as lead=1) but the same alarm also fires outside any other ground-truth window, making it a false alarm. The function records both: lead_time_detected=1 AND false_alarms=1.

Conclusion: Prophet's single early detection is not a true early warning — it fires randomly and would trigger a false alert in a production system.

---

**Q24. Why does N-HiTS have lead_time_total=0 when other models show 6?**

**Answer:**
N-HiTS architecture requires full-dataset batch training per origin. The standard `evaluate_anomaly_lead_time()` function in our system makes per-series point-forecast calls — incompatible with N-HiTS's batch inference requirement.

The value `lead_time_total=0` in `run_nhits_benchmark.py` line 228 is **hardcoded** — the lead-time evaluation was not run for N-HiTS. It does not mean N-HiTS detected 0 anomalies in advance; it means the test was not conducted.

Other models (HW, LSTM, Prophet, TimesFM, Moirai) show `lead_time_total=6` because all 6 ground-truth anomaly windows were evaluated. N-HiTS simply lacks the evaluation result. This is an architectural limitation of our evaluation harness, not a model failure.

---

**Q25. TimesFM achieves MAE=16.08 with zero fine-tuning. What does this tell us?**

**Answer:**
TimesFM (Google, 2024) is a foundation model pre-trained on a large corpus of time-series data (Google Trends, Wikipedia, synthetic series, etc.). In our benchmark, it is applied zero-shot — no fine-tuning on telecom KPI data.

MAE=16.08 versus Holt-Winters MAE=14.97 means TimesFM is competitive without any domain adaptation. This has two implications:
1. Telecom KPI time-series are not so domain-specific that pre-training on general time-series is insufficient
2. Zero-shot foundation models may replace traditional statistical methods for KPI forecasting without retraining cost

**Limitation:** TimesFM was not evaluated on lead-time detection in a way that shows true early warning — further research needed.

---

**Q26. What are the limitations of your forecasting evaluation?**

**Answer:**
1. **Abrupt anomalies:** Our injected faults are step-change anomalies — abrupt onset with no learnable precursor. Lead-time=0 for most models is therefore an honest negative result, but it limits the benchmark's ability to test early-warning capability.
2. **Short series:** 10 hours of data with 8 rolling origins is a small sample for robust evaluation.
3. **Synthetic data:** KPI patterns are generated by our scripts — real network data may have different noise characteristics, non-stationarity, or multi-cell correlations.
4. **N-HiTS not evaluated on lead-time:** Architectural incompatibility means one model is incompletely evaluated.
5. **Moirai MAPE unreliable:** Near-zero actuals make MAPE meaningless for comparative evaluation.

---

## SECTION 5: EventRouter and Cross-Source Correlation (Q27–Q30)

---

**Q27. How does the EventRouter perform cross-source correlation?**

**Answer:**
EventRouter (`src/orchestrator/event_router.py`) implements cell-level cross-source correlation:

1. Every anomaly event is tagged with `cell_id`, `source` (pcap/kpi/stats), and timestamp
2. `_run_correlation()` groups events by `cell_id` within a 1-hour sliding window
3. If a cell-bucket contains events from ≥2 distinct source domains → cross-source cluster
4. All events in that bucket have `correlated_sources` updated to list all source domains
5. `correlation_confidence = len(sources) / 3.0` (arithmetic ratio)

**Limitation:** The clustering key is `cell_id` only (not `cell_id + category`). This means any two anomalies from the same cell within the same hour are correlated, even if they represent different fault types. PCAP events have no per-event timestamp, so they fall into whole-bucket grouping without temporal gating.

---

**Q28. You claim 100% cross-source assignment. Is this result meaningful?**

**Answer:**
The 100% cross-source assignment rate means every one of the 1,427 events (KPI+Stats) belongs to a cell-bucket that has events from both KPI and Stats domains.

**Is it meaningful?** Partially. It is **dataset-specific**, not a demonstration of detection capability:
- The dataset has 16 cells, all 16 with both KPI (1,316) and Stats (111) events
- Since every cell is covered by both domains, every event trivially falls into a cross-source cluster
- This is a **property of the dataset design**, not evidence of the router's ability to detect cross-domain faults

**What is meaningful:** The router correctly groups events from different detectors pointing to the same cell, enabling the RCA agent to reason about multi-modal evidence for that cell. The correlation does NOT imply causation or fault attribution — that requires the separate Stats Count-Threshold step.

---

**Q29. What is the difference between correlation confidence (0.67) and hypothesis confidence (0.82)?**

**Answer:**
These are two different heuristic scores from two different components:

**Correlation confidence (0.67):**
- Computed by `event_router.py` line 266: `len(sources) / 3.0`
- 2 source domains flagging same cell → 2/3 = 0.67
- 3 source domains → 3/3 = 1.00
- This is a deterministic arithmetic ratio, not a probability
- Never validated against ground truth

**Hypothesis confidence (0.82):**
- Stored as a literal constant in `causal_rules.py` for the `L2_scheduling_issue` rule (line 123)
- Assigned by domain expert when defining the causal rule
- Returned unchanged when the rule matches an event
- Not derived from data, not calibrated

**Neither is a calibrated probability.** Both are heuristic plausibility scores. For viva: "These are domain-expert heuristic scores used to rank competing hypotheses, not statistical probabilities. Calibration against labelled ground truth is future work."

---

**Q30. If your cross-source correlation only uses cell_id, can it distinguish two simultaneous faults on the same cell?**

**Answer:**
No. The current EventRouter uses `cell_id` as the sole grouping key. If a single cell has two simultaneous, independent faults (e.g., congestion AND coverage degradation at the same time), all their anomaly events would be grouped into one cluster, and the RCA agent would receive a combined event set that may confuse the two fault types.

This is a known architectural limitation. A more sophisticated implementation would use `(cell_id, fault_category)` as the key — but this requires reliable fault category assignment upfront, which itself requires some detection semantics.

For this M.Tech project scope, single-fault-per-cell is an explicit assumption in our synthetic dataset design.

---

## SECTION 6: ReAct Architecture, RAG, and FAISS (Q31–Q35)

---

**Q31. What is the ReAct framework and why is it appropriate for root-cause analysis?**

**Answer:**
ReAct (Yao et al., ICLR 2023) = Reasoning + Acting. It interleaves LLM reasoning with tool calls:
1. **Thought:** LLM reasons about the current state
2. **Action:** LLM selects a tool and parameters
3. **Observation:** Tool returns results, fed back to LLM
4. Repeat until conclusion

**Why appropriate for RCA:**
- 5G root-cause analysis requires multi-step reasoning: observe anomaly → hypothesize fault layer → verify against 3GPP spec → score hypothesis → conclude
- Single-shot prompting cannot do this iteratively
- Tool calls provide grounding (actual event history, actual spec text) rather than LLM hallucination
- Bounded iteration (max 4 steps) prevents infinite loops and controls latency

**Our implementation:** 4 tools in `src/agent/tools.py`: `get_event_details`, `get_related_events`, `query_3gpp_spec`, `get_predictions_for_cell`. Max iterations = 4 (`react_agent.py` line 26).

---

**Q32. How does FAISS-based RAG work in your system?**

**Answer:**
RAG (Retrieval-Augmented Generation) = retrieve relevant context from a knowledge base, then generate response conditioned on that context.

**Our implementation (`src/rag/`):**
1. **Knowledge base:** 3GPP specification excerpts (TS 38.913, 38.413, 24.501, 38.321, 38.331) chunked and stored
2. **Embedding:** `all-MiniLM-L6-v2` (sentence-transformers) converts text chunks to 384-dim vectors
3. **Index:** FAISS `IndexFlatL2` for nearest-neighbour search
4. **Query:** At inference, the query string (e.g., "PRB congestion MAC scheduling") is embedded → FAISS returns top-k similar spec chunks → these chunks are prepended to the LLM prompt
5. **Generation:** Ollama phi3:mini generates root-cause explanation conditioned on retrieved spec text

**Why FAISS:** Fast approximate nearest-neighbour search at ~microsecond per query, in-memory, no server needed.

---

**Q33. What happens when Ollama is not available? How reliable is the fallback?**

**Answer:**
When Ollama is not running, `react_agent.py` calls `rule_based_root_cause()` from `src/agent/rule_based.py` as a deterministic fallback.

The fallback:
1. Sorts anomaly events by (severity, timestamp, protocol layer depth)
2. Runs `score_causal_hypothesis()` from `causal_rules.py` on the event cluster
3. Returns the highest-scoring causal rule's explanation + 3GPP citation
4. If no rule matches: returns generic layer-0-first ordering

**Reliability:** 3/3 fault scenarios PASS in our evaluation, with keyword hit-rates of 87.5% (congestion), 40% (outage), 20% (drift). The congestion scenario is well-covered by causal rules; outage and drift are less well-covered. PASS criterion is "any match" — lenient.

**Conclusion:** The fallback is reliable for demonstrating the system works without an LLM, but it is a simplified rule-based approximation — not equivalent to a well-prompted LLM response.

---

**Q34. How do you ensure the LLM doesn't hallucinate 3GPP spec citations?**

**Answer:**
Two mechanisms:
1. **RAG grounding:** The actual spec text is retrieved and injected into the prompt. The LLM generates text conditioned on real spec excerpts, reducing hallucination of spec content.
2. **Deterministic fallback:** `rule_based_root_cause()` returns hardcoded citation strings (e.g., "TS 38.321") that are literal constants in `causal_rules.py` — the fallback never generates text, so it cannot hallucinate citations.

**Limitation:** We do not post-verify LLM-generated spec citations against the actual spec text. If phi3:mini generates a citation not present in the retrieved chunks, it may still appear in the output. This is an acknowledged limitation. Production systems would require citation verification.

---

**Q35. What is the difference between your 9 protocol layers and the OSI 7-layer model?**

**Answer:**
Our 9-layer causal rule engine (`src/agent/causal_rules.py`) maps to 5G-specific functional layers, not the OSI model:

| Our Layer | 5G Function | Closest OSI |
|---|---|---|
| PHY (0) | Physical — SINR, BLER | Layer 1 |
| MAC (1) | Medium Access — HARQ, PRB | Layer 2 |
| RLC (2) | Radio Link Control — ARQ, segmentation | Layer 2 |
| PDCP (3) | Packet Data Convergence — header compression | Layer 2–3 |
| RRC (4) | Radio Resource Control — bearer/cell management | Layer 3 |
| NAS (5) | Non-Access Stratum — registration, session | Layer 7 (control) |
| NGAP (6) | NG-AP — gNB-AMF interface | Application (control) |
| Core (7) | AMF/SMF/UPF functions | Application |
| KPI (8) | Operator-level metrics | Management plane |

This is a 5G-specific causal ordering for fault propagation analysis, not a standard model.

---

## SECTION 7: MLOps, Deployment, and Scalability (Q36–40)

---

**Q36. Does your nightly_retrain.py actually retrain neural network weights?**

**Answer:**
No. This is an important distinction.

`nightly_retrain.py` calls `src/detection/retrainer.py::run_retraining()`. The retrainer:
1. Reads feedback from `FeedbackStore` (operator verdicts)
2. Computes false-positive rate per detector
3. Adjusts scalar hyperparameters: `contamination` (Isolation Forest/LOF/Elliptic Envelope), `nu` (One-Class SVM), `threshold_multiplier` (LSTM Autoencoder — z-score multiplier, NOT weights), `sensitivity`, `z_threshold`
4. Writes updated values to `retrain_config.json`

The next pipeline execution reads `retrain_config.json` and uses the updated contamination/nu/threshold values. No `model.fit()`, no `optimizer.step()`, no weight tensors modified.

**Correct terminology:** "Feedback-driven hyperparameter adjustment" — not "model retraining." The neural networks (LSTM Autoencoder) would require full retraining with new data to update weights.

---

**Q37. What are the advantages and limitations of your Azure Container Apps deployment?**

**Answer:**
**Advantages:**
- Scale-to-zero: no cost when idle; instances spin up on first request
- Managed infrastructure: no server maintenance
- ACR integration: easy image updates via `az acr build`
- 2 vCPU / 4Gi matches our CPU-only profile (no GPU required)

**Limitations:**
- Cold start latency: scale-to-zero means first request after idle triggers ~15-30s startup
- CPU-only: KPI detection (27.82s dominant stage) would benefit from GPU but Azure GPU instances are expensive
- In-memory job store: `_results` dict in `src/api/main.py` is per-process — if Container App scales to 2 replicas, job IDs from one replica are not visible to the other
- No persistent state: in-memory feedback store would lose data on restart (production would need Redis/DB)

---

**Q38. Why is KPI detection (27.82s) the dominant pipeline stage?**

**Answer:**
KPI detection runs 6 detectors × 16 cells × 26 KPI columns sequentially:
- Threshold detector: fast (vectorized comparison), but loops over cells/columns
- CUSUM detector: iterative loop per (cell, column) — 16 × ~10 columns = 160 series, each with an explicit Python loop over 360 time steps
- LSTM Autoencoder: not in KPI domain (PCAP only) — but all 6 KPI detectors run on 5,760 rows

The dominant cost is the **per-series iterative CUSUM loop** (pure Python, not vectorized) and the pandas groupby operations across 16 cells × 26 columns.

**Optimization opportunities:**
- Vectorize CUSUM using numba or numpy-based recursive formulation
- Parallelize across cells using `ProcessPoolExecutor` (each cell is independent)
- Batch similar-KPI columns together

No parallelism is currently implemented — all execution is sequential.

---

**Q39. How would you scale your pipeline to 100+ gNBs (macro-network scale)?**

**Answer:**
Current bottleneck: KPI detection scales super-linearly (~O(n × d) for n cells and d KPI columns). At 16 cells: 27.82s. Extrapolating to 160 cells: potentially 5+ minutes — unacceptable for real-time.

**Proposed scaling approaches:**
1. **Parallel cell processing:** Run each cell's detection independently using `ProcessPoolExecutor` or Dask distributed — 16× speedup potential
2. **Streaming architecture:** Replace batch processing with Apache Kafka streams — process each cell's KPI update as it arrives rather than waiting for full 6-hour batch
3. **CUSUM vectorization:** Replace Python loop with numpy-based rolling computation — 10–50× speedup for CUSUM alone
4. **Microservices:** Separate PCAP, KPI, Stats detection into independent services with shared EventRouter — allows horizontal scaling per domain
5. **Foundation model inference batching:** TimesFM/Moirai can process multiple series in a single batch inference call — reduces per-series overhead

---

**Q40. What is the most significant weakness of your research, and how would you address it in future work?**

**Answer:**
The most significant weakness is **synthetic-data-only validation**. All our benchmarks (F1=1.00, MAE values, 40.1s latency) are from a controlled 64-UE synthetic testbed. We do not know whether:

1. The Stats Count-Threshold (F1=1.00) would hold on real network data where faults are subtler and more mixed
2. The 6 forecasting models would achieve similar MAE on real KPI series with unpredictable non-stationarity
3. The EventRouter's 1-hour correlation window is appropriate for real network fault propagation speeds
4. The 40.1s latency is acceptable for real-time operations (some NOCs require <5s alerting)

**How I would address this in future work:**
1. Partner with a telecom operator or use public datasets (e.g., ETSI NFV test data) for real-network validation
2. Run the benchmark on srsRAN or OAI gNB deployments in a testbed lab
3. Implement the streaming architecture for real-time operation
4. Apply calibration to confidence scores using real labelled fault data
5. Add cross-validation to the Stats Count-Threshold (k-fold or leave-one-cell-out)

---

*End of FINAL_VIVA_40_QUESTIONS.md*  
*All answers are evidence-based from actual code and benchmark files.*  
*Generated: 2026-11-29*
