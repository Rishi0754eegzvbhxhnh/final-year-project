"""Build 16.Final_PPT.pptx from D:\\abstracts\\Templates\\Final_PPT.pptx (28 slides) for SignalScout.

    python scripts/docs/build_final.py
Every number comes from docs/REPORT_FACTS.md, experiments/classifier_*/metrics.json and experiments/study/*.json.
Charts are native PowerPoint charts (python-pptx) so they stay editable; diagrams and screenshots are the real files in docs/.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from deckkit import fill, put_picture, remove, set_notes, set_paras, set_table, shape, style_chart, table_size  # noqa: E402
from doc_common import (BATCH, BATCH_TAG, DIAG, GUIDE, GUIDE_DESIG, PRODUCT, REFERENCES, SHOTS, STUDENTS, TITLE, YEAR,  # noqa: E402
                        CLASSIFIER_RUN, exp, study)
from pptx import Presentation  # noqa: E402
from pptx.chart.data import CategoryChartData  # noqa: E402
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.enum.chart import XL_CHART_TYPE  # noqa: E402
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN  # noqa: E402
from pptx.util import Emu, Pt  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402
from lxml import etree  # noqa: E402
import re  # noqa: E402

SRC = r"D:\abstracts\Templates\Final_PPT.pptx"
OUT = BATCH / "16.Final_PPT.pptx"
FOOT = f"Dept. of CSE  |  {BATCH_TAG}  |  Final Review"

CLS = exp(CLASSIFIER_RUN)
SEED = study("seed_study.json")
THR = study("threshold_study.json")
API = study("api_latency.json")["runs"]
TEST = CLS["test_overall_chosen"]
NAVY, BLUE, ORANGE, GREY = "1F4E79", "2E86AB", "F18F01", "8D99AE"


def short_ref(r):
    """Display form of a reference: drop long parenthetical notes and shorten very long author lists."""
    r = re.sub(r"\s*\((?:Authors:|Header states)[^)]*\)\.?", "", r)
    if r.startswith("A. Paszke"):
        r = "A. Paszke et al." + r[r.index(', "PyTorch'):]
    return r


def px(v):
    return Emu(int(v * 9525))


def lat(key):
    v = API[key]
    return v["median_ms"], v["p95_ms"]


def table(s, rows, widths, max_pt=16, h=430, w=1180):
    sz = table_size(rows, w, h, widths, max_pt, 8)
    tshape = [sh for sh in s.shapes if sh.has_table][0]
    set_table(tshape, rows, sz, widths=widths, header_size=sz)


def place_caption(s, cid, text, left, top, width, height, size=13):
    set_paras(shape(s, cid), text, size)
    c = shape(s, cid)
    c.left, c.top, c.width, c.height = px(left), px(top), px(width), px(height)


def two_pics(s, left, right, cap_l, cap_r, box_h=352, top=182, cap_top=546):
    put_picture(s, left, (43, top, 576, box_h), remove_ids=(7,), name=cap_l)
    put_picture(s, right, (657, top, 576, box_h), remove_ids=(9,), name=cap_r)
    place_caption(s, 8, cap_l, 43, cap_top, 576, 100)
    place_caption(s, 10, cap_r, 657, cap_top, 576, 100)


def bullets_panel(s, sid, points, box, size=16, min_pt=11):
    sh = shape(s, sid)
    sh.left, sh.top, sh.width, sh.height = (px(v) for v in box)
    fill(s, sid, ["\u2022  " + p for p in points], size, min_pt=min_pt, gap_pt=6)
    for p in sh.text_frame.paragraphs:
        p.alignment = PP_ALIGN.LEFT
        for r in p.runs:
            r.font.italic = False
            r.font.color.rgb = RGBColor(0x26, 0x26, 0x26)
    sh.text_frame.vertical_anchor = MSO_ANCHOR.TOP


def diagram_with_panel(s, img, points, pic_box, panel_box, size=16):
    put_picture(s, img, pic_box, remove_ids=(7,), name=Path(img).stem)
    bullets_panel(s, 8, points, panel_box, size)


def add_chart(s, box, cats, series, title, colors, nf, axis_title=None, label_pt=9, vmax=None):
    cd = CategoryChartData(number_format=nf)
    cd.categories = cats
    for name, vals in series:
        cd.add_series(name, vals)
    l, t, w, h = box
    gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, px(l), px(t), px(w), px(h), cd)
    style_chart(gf.chart, title, colors, nf, legend=len(series) > 1, label_pt=label_pt, axis_title=axis_title)
    if vmax:
        gf.chart.value_axis.maximum_scale = vmax
    gf.chart.plots[0].gap_width = 60
    return gf


def _blend(share):
    base, top = (0xFF, 0xFF, 0xFF), (0x1F, 0x4E, 0x79)
    return RGBColor(*[int(b + (t - b) * share) for b, t in zip(base, top)])


def confusion_table(s, box, cm, labels):
    """Native table: counts with row-normalised share, shaded by share (rows = true class, columns = predicted)."""
    l, t, w, h = box
    gf = s.shapes.add_table(4, 4, px(l), px(t), px(w), px(h))
    tbl = gf.table
    tblPr = tbl._tbl.tblPr
    for a in ("firstRow", "bandRow"):
        tblPr.set(a, "0")
    tbl.columns[0].width = px(w * 0.28)
    for j in range(1, 4):
        tbl.columns[j].width = px(w * 0.24)
    tbl.rows[0].height = px(h * 0.16)
    for i in range(1, 4):
        tbl.rows[i].height = px(h * 0.28)

    def put(cell, lines, fill_rgb, color, sizes, bold=(True, False)):
        cell.fill.solid()
        cell.fill.fore_color.rgb = fill_rgb
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf = cell.text_frame
        for k, (txt, sz) in enumerate(zip(lines, sizes)):
            p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = txt
            r.font.size = Pt(sz)
            r.font.bold = bold[k] if k < len(bold) else False
            r.font.color.rgb = color

    white, dark = RGBColor(255, 255, 255), RGBColor(0x26, 0x26, 0x26)
    put(tbl.cell(0, 0), ["True \\ Predicted"], RGBColor(0xD9, 0xD9, 0xD9), dark, [12])
    for j, lab in enumerate(labels, 1):
        put(tbl.cell(0, j), [lab], RGBColor(0xD9, 0xD9, 0xD9), dark, [14])
    for i, lab in enumerate(labels, 1):
        tot = sum(cm[i - 1])
        put(tbl.cell(i, 0), [lab, f"{tot:,} rows"], RGBColor(0xD9, 0xD9, 0xD9), dark, [14, 11])
        for j in range(1, 4):
            share = cm[i - 1][j - 1] / tot
            put(tbl.cell(i, j), [f"{cm[i - 1][j - 1]:,}", f"{share * 100:.1f} %"], _blend(min(1.0, share * 1.05) if share > 0.01 else 0.0),
                white if share > 0.45 else dark, [18, 12])
    return gf


def build():
    prs = Presentation(SRC)
    S = list(prs.slides)
    cp = prs.core_properties
    cp.title, cp.subject, cp.author = f"{PRODUCT}: Final Review", TITLE, BATCH_TAG
    cp.keywords = "mobile coverage, dead zone detection, crowdsourced measurement, complaint automation, signal classification"
    cp.category = cp.comments = cp.content_status = ""
    cp.last_modified_by = BATCH_TAG
    for s in S:
        if s.has_notes_slide:
            s.notes_slide.notes_text_frame.text = ""
    for s in S[1:]:
        for sh in s.shapes:
            if sh.has_text_frame and sh.text_frame.text.startswith("Dept. of CSE"):
                set_paras(sh, FOOT)

    per = TEST["per_class"]
    cm = TEST["confusion"]
    cal = CLS["calibration"]
    seeds = SEED["seeds"]
    summ = SEED["summary"]
    lat_h, lat_in200 = lat("GET /api/health"), lat("POST /api/ingest/readings x200")

    # 1 title
    s = S[0]
    set_paras(shape(s, 4), TITLE)
    set_paras(shape(s, 5), "Final Review")
    set_paras(shape(s, 6), f"Team Details : {BATCH_TAG}")
    set_paras(shape(s, 7), [f"{rn}   {n}" for n, rn in STUDENTS], 16)
    set_paras(shape(s, 8), ["Under the Esteemed Guidance of", GUIDE, f"{GUIDE_DESIG}, Department of CSE (Data Science)"])
    set_paras(shape(s, 9), f"DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING (DATA SCIENCE)  \u00b7  Academic Year {YEAR}", 12)
    set_notes(s, "Final review of SignalScout: crowdsourced phone and sensor measurements, a signal-zone classifier, automatic dead-zone complaints with evidence, and verification after a fix.")

    # 2 contents
    s = S[1]
    fill(s, 7, ["Abstract", "Base Paper & Literature Survey", "Research Gap, Problem Statement & Objectives", "Proposed System & Architecture", "Methodology, Dataset & Model",
                "Design & Implementation", "Results: Confusion Matrix, Parameter Analysis, Testing & Comparison", "Output Screens", "Conclusion & Future Scope", "References"], 20, bullet=True)
    set_notes(s, "Outline of the review: problem and literature, the system and its model, measured results, output screens, conclusion.")

    # 3 abstract
    s = S[2]
    fill(s, 7, ["Weak signal and dead zones are usually found by drive tests or by user complaints that carry no location, time or measurement; the batch problem statement asks for continuous monitoring and automatic complaints.",
                "SignalScout is a working web system (React + FastAPI + SQLite): a phone field probe measures round trip, loss, speed and GPS; readings are grouped into H3 hexagons (about 0.1 km2); a zone engine detects a dead zone, registers a complaint with frozen evidence and verifies the fix automatically.",
                f"A PyTorch classifier labels radio readings Strong / Weak / Dead: on 20 held-out Irish drive-test traces accuracy is {TEST['accuracy'] * 100:.1f} % and macro-F1 {TEST['macro_f1']:.3f}; the 0.82 headline (mean over four device profiles) is the best of five splits, mean {summ['PyTorch MLP']['mean']:.3f} +/- {summ['PyTorch MLP']['std']:.3f}.",
                "A Gaussian process suggests a better-signal spot (RSRP RMSE 6.34 dB vs 6.83 dB for inverse-distance weighting). 61 backend tests pass; in an emulated phone session a complaint was registered 0.6 s after upload and verified 14.6 s after the fix.",
                "Honest limits: no field trial; training data are Irish; labels are rule-derived; alert delivery was not demonstrated; one stale-window re-complaint defect.",
                "Keywords: coverage monitoring, dead zone, crowdsourcing, signal classification, complaint automation."], 18, bullet=True)
    set_notes(s, "Abstract. The batch abstract names ESP32 / Raspberry Pi, GSM sensors, SMS gateways and Gaussian Process Regression with Random Forest; the build uses a phone browser probe, an optional ESP32 node (compiled, not run on hardware here), Telegram and Gmail alerts, and a PyTorch classifier with Random Forest and XGBoost as comparisons.")

    # 4 base paper
    s = S[3]
    fill(s, 7, [REFERENCES[0],
                "Task: detect network intrusions in IoT traffic. Data: UNSW-NB15 (257,673 records, 44 features), six classes kept: Normal, Generic, Exploits, Fuzzers, DoS, Reconnaissance.",
                "Method: min-max scaling, label encoding, Pearson filter (0.98), random over- and under-sampling, Random Forest; 80/20 split; compared with DT, AdaBoost, Bernoulli NB, KNN and LR.",
                "Reported: accuracy 90.17 % unbalanced; 98.83 % with random oversampling (98.77 % in Section IV); 81.66 % with undersampling; training 307.3 s with the filter vs 321.6 s without.",
                "Future work it lists: a real-time Random Forest model that detects intrusions in IoT networks.",
                "What we take: IoT data collection feeding a learned classifier, class-imbalance handling (class-weighted loss, not resampling) and a comparison of several classifiers. The task, data and split differ (slide 21)."], 18, bullet=True)
    set_notes(s, "Base paper is batch file 3. It is an intrusion-detection paper; SignalScout is a coverage-monitoring system, so only the pipeline pattern and the evaluation habit are shared. Whether oversampling was applied before the split is not stated in the paper.")

    # 5 literature survey
    s = S[4]
    rows = [["Author / Year", "Methodology", "Dataset", "Key Results", "Limitations"],
            ["Maghrabi, 2024 (base) [1]", "Random Forest IDS; Pearson filter; random over/under-sampling", "UNSW-NB15, 257,673 records, 6 classes", "Accuracy 90.17 % unbalanced, 98.83 % oversampled", "One dataset; balanced result relies on resampling; no coverage task"],
            ["Zaboub et al., 2023 [2]", "GAN interpolates missing signal-strength values", "Public outdoor mobile-signal data (sub-6 GHz)", "Full map from fewer manual measurements; no number verified", "Accuracy depends on input structure; prediction only"],
            ["Tarhuni et al., 2023 [3]", "Neural network from drone data; four coverage grades", "12 campus sites, Muscat, Oman", "97 % ground-level accuracy (from summaries)", "Drone-collected, not crowdsourced; no complaints"],
            ["Fauzi et al., 2022 [6]", "Six model families compared for RSRP prediction", "Drive tests, Putrajaya, Malaysia", "GPR most accurate; Random Forest advised as practical", "Prediction only; numbers not verified"],
            ["J\u00f6rgensen, 2026 [7]", "Gaussian process vs ray-tracing simulator", "Private 5G hall, about 7,000 valid samples", "GPR cuts MAE and RMSE by about two thirds", "One indoor site; robot campaign, not phones"],
            ["Wong et al., 2025 [8]", "One-class SVM per tower on crowdsourced phone data", "Synthetic set from a UK SDK, 4,000+ towers", "F1 0.01-0.22 vs 0.01-0.14 for convex hull", "Low scores; synthetic data; no complaint step"]]
    table(s, rows, [0.16, 0.24, 0.19, 0.22, 0.19], 17, 560)
    set_notes(s, "All six rows were read in docs/LITERATURE_NOTES.md; [2], [3] and [6] are paraphrased from abstracts and secondary summaries, so their numbers are marked as unverified. [4], [5] and [9] are in the reference list but not summarised here.")

    # 6 research gap
    s = S[5]
    rows = [["Author / Paper", "Research Gap"],
            ["Base paper [1]", "Detects intrusions in IoT traffic; no coverage or complaint task; one dataset and a random 80/20 split; a real-time model is left as future work"],
            ["Signal-prediction papers [2], [3], [6]", "Predict signal level from measurements and stop at a map or a number; no detection of a dead zone, no complaint, no check that a fix worked"],
            ["Gaussian-process case study [7]", "One indoor private-5G hall with robot measurements; not noisy phone data and not a complaint workflow"],
            ["Crowdsourced coverage study [8]", "Uses phone data but scores F1 below 0.23 on a synthetic set; weak spots are for operator planning, not complaints"],
            ["All reviewed work", "None joins crowdsourced measurement, zone classification, an automatically registered complaint with evidence, and automatic verification. SignalScout prototypes that loop, without a field trial"]]
    table(s, rows, [0.27, 0.73], 21, 520)
    set_notes(s, "The gap follows the batch problem statement: existing ML studies only predict coverage, without real-time detection or complaint automation. The prototype closes the integration gap, not the evidence gap.")

    # 7 problem statement
    s = S[6]
    fill(s, 7, ["Weak signals and call drops persist, especially in rural and semi-urban areas.",
                "Users must notice a problem and register a complaint by hand; complaints lack accurate technical and location detail.",
                "Existing machine-learning studies predict coverage; they do not detect a dead zone in real time or automate the complaint.",
                "Need: a system that monitors signal quality continuously, classifies zones as Strong, Weak or Dead, registers complaints automatically with evidence, tracks them to resolution and checks that the fix worked."], 20, bullet=True)
    set_notes(s, "Problem statement taken from batch file 6 and restated for the build.")

    # 8 objectives
    s = S[7]
    fill(s, 7, ["Collect signal data continuously - partly met: the phone probe measures round trip, jitter, loss, speed and GPS; a browser cannot read RSSI or SINR; ESP32 firmware was compiled, not run on hardware.",
                "Classify Strong / Weak / Dead with ML - met on replayed drive-test data (accuracy 83.5 %); phone readings use fixed rules, not a learned model.",
                "Recommend a nearby better-signal spot - met: Gaussian process, offline from saved spots on the phone.",
                "Register complaints automatically - partly met: registered in the system's own database; Telegram and Gmail alerts are coded but delivery was not demonstrated; no SMS gateway or operator API.",
                "Track detection to resolution - met: detected, registered, acknowledged, in progress, resolved, verified, with timeline and evidence.",
                "Offline-first operation - met on the phone and dashboard (queue, background sync); ESP32 buffering untested on hardware."], 19, bullet=True)
    set_notes(s, "Each objective from batch file 6, scored against what was measured or demonstrated.")

    # 9 proposed system
    s = S[8]
    fill(s, 7, ["Measure - the phone probe sends 3 round trips every 5-60 s plus an adaptive speed test and GPS; an optional ESP32 node posts Wi-Fi and BLE readings; readings queue offline and sync in batches of up to 200.",
                "Classify - radio readings go through the PyTorch MLP; phone readings use rules on loss, round trip and speed (Dead: 2 of 3 lost; Weak: 1 of 3 lost, over 400 ms or under 2 Mbps).",
                "Detect - readings fall into H3 cells (resolution 9) per operator; a sliding window flags a zone when 70 % or more of at least 8 readings in 30 minutes are bad for 15 minutes.",
                "Register - a complaint is created with a frozen evidence bundle (readings, nearest strong spot) and a summary text; the desk is notified by Telegram and Gmail (queued, retried).",
                "Resolve and verify - engineers acknowledge and resolve; 5 new readings with 70 % Strong verify the fix automatically, 50 % bad reopens it.",
                "Suggest - a Gaussian process proposes the nearest place with P(strong) of 80 % or more, with distance and bearing."], 19, bullet=False)
    set_notes(s, "Standard thresholds from the admin settings: n >= 8, 30 min window, 70 % bad share, 15 min persistence. The demo preset used in the emulated session is 4 readings, 10 min, 2 min persistence.")

    # 10 architecture
    s = S[9]
    diagram_with_panel(s, DIAG / "01_system_architecture.png",
                       ["Field probe (phone PWA) and optional ESP32 nodes post readings; HTTPS through a Cloudflare tunnel for browser GPS",
                        "One FastAPI service, 62 routes in 12 routers, JWT + bcrypt, device keys, roles user / engineer / admin",
                        "Ingest (idempotent by client_uuid), zone engine, complaint service, notifier, model registry, event stream (SSE)",
                        "SQLite with 10 tables; models loaded in-process: MLP, XGBoost, Gaussian process",
                        "React 18 + Vite dashboard: map, desk, analytics, model performance"],
                       (43, 178, 600, 494), (660, 200, 580, 440), 19)
    set_notes(s, "Architecture diagram docs/diagrams/01_system_architecture.png. MQTT, Spring Boot, PostgreSQL and an SMS gateway named in the batch documents were not built.")

    # 11 methodology
    s = S[10]
    put_picture(s, DIAG / "02_high_level_workflow.png", (57, 178, 1161, 424), remove_ids=(7,), name="High-level workflow")
    set_paras(shape(s, 8), "End-to-end workflow: measure, classify, group into zones, detect, register a complaint, resolve, verify automatically", 14)
    set_notes(s, "High-level workflow diagram docs/diagrams/02_high_level_workflow.png.")

    # 12 dataset, features, model
    s = S[11]
    set_paras(shape(s, 4), "Dataset, Features & Model")
    fill(s, 7, ["Data: 4G LTE Speed Dataset [10] (Zenodo [11], Kaggle copy), 135 drive-test traces, two Irish operators, one row per second: 174,523 raw rows, 173,366 after cleaning. Mobility: car 53, pedestrian 31, train 20, bus 16, static 15.",
                "Labels: 3GPP-style ranges [21], worst metric wins (LTE RSRP >= -100 dBm Strong, below -115 Dead). Shares: Strong 53.9 %, Weak 32.9 %, Dead 13.2 %. Rule-derived, not human-labelled.",
                "Split by trace, stratified by mobility (seed 42): train 95 traces, validation 20, test 20 (81,859 rows). Four device profiles by blanking metrics: all, no SINR/CQI, level only, RSSI only.",
                "Features: 24 (technology family, level, quality, SINR, RSSI, CQI, availability flags, 30 s rolling median / min / std, deviation, range bands).",
                "Model: PyTorch MLP 24-64-32-3 [14], dropout 0.1, AdamW [15], class-weighted loss, early stopping on validation macro-F1 (10 epochs), temperature scaling T = 0.776 [16]; compared with Random Forest [12], XGBoost [13], range rules and a tuned threshold; 5-fold CV grouped by trace.",
                "Also: XGBoost radio estimate from speed tests; Gaussian process [17] better-signal predictor; Patna dataset [34] for a consistency check only."], 16.5, bullet=True)
    set_notes(s, "Training data are Irish drive tests, so no Indian field data were used. The 'all metrics' profile scores 1.000 because the labels are a function of those metrics.")

    # 13 decision workflow
    s = S[12]
    set_paras(shape(s, 4), "Decision Workflow: Zone Engine")
    diagram_with_panel(s, DIAG / "10_algorithm_flowchart.png",
                       ["Group readings by (H3 cell, operator) and by reading time, not arrival time",
                        "Detect: at least 8 readings in 30 min with 70 % or more Weak or Dead, kept for 15 min",
                        "Register with frozen evidence; dismiss if no new readings for 24 h",
                        "Verify: 5 new readings with 70 % Strong (timeout 7 days); reopen at 50 % bad",
                        "Sweep every 30 s; phone readings over Wi-Fi are excluded"],
                       (43, 178, 560, 494), (630, 200, 610, 440), 19)
    set_notes(s, "Zone-engine flowchart docs/diagrams/10_algorithm_flowchart.png. The phone classification rules are drawn in diagram 11.")

    # 14 user-system interaction
    s = S[13]
    set_paras(shape(s, 4), "User\u2013System Interaction")
    diagram_with_panel(s, DIAG / "09_sequence_diagram.png",
                       ["The probe measures, queues readings in IndexedDB and uploads a batch when online",
                        "The API stores each reading once (client_uuid), classifies it and updates the zone",
                        "The zone engine registers a complaint; the desk sees it and the notifier queues messages",
                        "An engineer resolves it; fresh readings verify it; the same events stream to the dashboard"],
                       (43, 178, 560, 494), (630, 200, 610, 440), 19)
    set_notes(s, "Sequence diagram docs/diagrams/09_sequence_diagram.png.")

    # 15 database
    s = S[14]
    diagram_with_panel(s, DIAG / "06_er_diagram.png",
                       ["10 SQLite tables: users, devices, readings, zone_states, complaints, complaint_events, notifications, sync_batches, settings, cell_towers",
                        "readings has about 45 columns (radio, service, GPS, H3 cell, operator, class, confidence)",
                        "zone_states key: H3 cell + operator; complaints link to zone, readings evidence and events",
                        "Single-writer SQLite: enough for one PC, untested at scale"],
                       (43, 178, 560, 494), (630, 200, 610, 440), 19)
    set_notes(s, "ER diagram docs/diagrams/06_er_diagram.png. The batch documents name PostgreSQL; the build uses SQLite.")

    # 16 implementation highlights
    s = S[15]
    rows = [["Module", "Implementation"],
            ["Field probe", "React PWA: 3 round trips every 5-60 s, adaptive download / upload test, GPS, Wake Lock, IndexedDB queue, background sync in batches of up to 200"],
            ["Ingest and zones", "FastAPI [24]; idempotent by client_uuid; operator from IP (iptoasn); H3 resolution 9 [20]; zone engine and 30 s sweep on reading time"],
            ["Models", "PyTorch MLP [14] for radio readings, XGBoost radio estimate [13], Gaussian process [17] with a Matern kernel; scikit-learn [19]; all loaded in-process"],
            ["Complaints", "Lifecycle rules, timeline events, frozen evidence, CSV / JSON export; notifier queue with retry (Telegram, Gmail SMTP)"],
            ["Dashboard", "React 18, Vite, Tailwind, TanStack Query, Leaflet [31] map, Recharts; SSE live updates; model-performance page"],
            ["Security and tests", "bcrypt [26], JWT [25], device keys (SHA-256 hash), range checks; 61 backend tests; code: 59 backend, 85 frontend files"]]
    table(s, rows, [0.16, 0.84], 18, 640)
    set_notes(s, "Code size: backend 4,965 lines in 59 Python files; frontend 8,055 lines in 85 files; ML 1,213 lines; firmware 510 lines.")

    # 17 results
    s = S[16]
    set_paras(shape(s, 4), "Results \u2013 Measured Performance")
    cvm = CLS["test"]["PyTorch MLP"]
    rows = [["Measure", "Result", "Note"],
            ["Zone classifier, 20 held-out traces", f"accuracy {TEST['accuracy'] * 100:.1f} %, macro-F1 {TEST['macro_f1']:.3f}", "81,859 rows, four device profiles pooled; chosen by cross-validation"],
            ["Macro-F1 by device profile", "all 1.000, no SINR/CQI 0.861, level only 0.726, RSSI only 0.691", "mean 0.819; 'all' is 1.000 by construction (labels are a function of the metrics)"],
            ["Against baselines (test mean)", "MLP 0.819, XGBoost 0.811, Random Forest 0.809, tuned threshold 0.721, ranges 0.666", "learned models close to each other, far above rules"],
            ["Five different trace splits", f"MLP mean {summ['PyTorch MLP']['mean']:.3f} +/- {summ['PyTorch MLP']['std']:.3f}, min 0.742, max 0.820", "headline split is the best of five; MLP beats RF in 3 of 5"],
            ["Calibration (ECE)", f"{cal['ece_before']:.3f} -> {cal['ece_after']:.3f}", "after temperature scaling"],
            ["Better-signal predictor (GP)", "RSRP RMSE 6.34 dB vs 6.83 dB inverse distance; agreement 82.8 % vs 80.3 %", "spatial block CV, 812 points; for speed GP barely beats IDW"],
            ["Radio estimate from speed tests", "accuracy 49.3 %, macro-F1 0.498 per test", "weak: about 3 points above a tuned threshold"],
            ["Emulated phone session", "complaint registered 0.6 s after upload; verified 14.6 s after resolve", "loopback, one PC: not a field result"]]
    table(s, rows, [0.25, 0.42, 0.33], 16.5, 520)
    set_paras(shape(s, 8), "No field trial; training data are Irish drive tests with rule-derived labels. Phone-rule classes have no ground truth, so no accuracy is claimed for them.", 13)
    set_notes(s, "Sources: experiments/classifier_20260922_163745/metrics.json, experiments/study/seed_study.json, gp and radio_estimate metrics. The held-out mean is 0.819 in metrics.json and 0.820 in the seed-42 refit of the five-split study.")

    # 18 confusion matrix
    s = S[17]
    set_paras(shape(s, 4), "Confusion Matrix & Per-Class Results")
    remove(s, 7)
    remove(s, 9)
    labels = ["Strong", "Weak", "Dead"]
    confusion_table(s, (43, 190, 576, 330), cm, labels)
    add_chart(s, (657, 182, 576, 338), labels,
              [("Precision", [per[k]["precision"] for k in labels]), ("Recall", [per[k]["recall"] for k in labels]), ("F1", [per[k]["f1"] for k in labels])],
              "Per-class precision, recall and F1 (test)", [NAVY, BLUE, ORANGE], "0.00", label_pt=10, vmax=1.0)
    place_caption(s, 8, "MLP on 81,859 test rows (rows true, columns predicted): 93.7 % of the 13,544 errors are between neighbouring classes", 43, 530, 576, 100)
    place_caption(s, 10, "Costly error: 756 Dead rows read as Strong (4.9 % of Dead); Strong read as Dead only 102 (0.3 %). Weak is the hardest class (recall 0.760)", 657, 530, 576, 100)
    set_notes(s, "Matrix from experiments/classifier_20260922_163745/metrics.json (test_overall_chosen). The four device profiles are pooled; error rate rises from 0 % (all metrics) to 13.0 %, 25.3 % and 30.8 % as metrics are removed. By mobility: static 7.8 %, train 1.1 %, car 17.9 %, bus 22.0 %, pedestrian 25.2 %.")

    # 19 parameter analysis
    s = S[18]
    set_paras(shape(s, 4), "Parameter Analysis: Detection Rules & Splits")
    remove(s, 7)
    remove(s, 9)
    grid = THR["grid"]
    bad = [g for g in grid if g["param"] == "bad_share"]
    add_chart(s, (43, 182, 576, 330), [f"{g['value']:.1f}" + (" (std)" if g["value"] == 0.7 else "") for g in bad],
              [("Complaints registered", [g["registered"] for g in bad])], "Complaints registered vs bad-share threshold", [NAVY], "0", label_pt=11, axis_title="complaints on 15,601 replayed readings")
    add_chart(s, (657, 182, 576, 330), ["seed 42", "1", "2", "3", "4"],
              [("PyTorch MLP", [x["PyTorch MLP"]["mean_macro_f1"] for x in seeds]), ("Random Forest", [x["Random Forest"]["mean_macro_f1"] for x in seeds]),
               ("Ranges", [x["Ranges on reported metrics"]["mean_macro_f1"] for x in seeds])],
              "Mean macro-F1 over four profiles, five trace splits", [NAVY, BLUE, GREY], "0.00", label_pt=8, vmax=1.0)

    def reg(p, v):
        return [g["registered"] for g in grid if g["param"] == p and g["value"] == v][0]

    pe = "/".join(str(reg("persist_min", v)) for v in (5, 15, 30, 60))
    mr = "/".join(str(reg("min_readings", v)) for v in (4, 8, 12, 20))
    wi = "/".join(str(reg("window_min", v)) for v in (10, 30, 60))
    place_caption(s, 8, f"Offline replay of the zone rules: bad share 0.5-0.9 gives 15 / 9 / 6 / 3 / 2 complaints. Persistence 5/15/30/60 min: {pe}; min readings 4/8/12/20: {mr}; window 10/30/60 min: {wi}", 43, 520, 576, 120, 12)
    place_caption(s, 10, "The headline split (seed 42, 0.820) is the highest of five (mean 0.783 +/- 0.033). MLP beats Random Forest in 3 of 5; its mean edge (0.783 vs 0.779) is far below the spread between splits", 657, 520, 576, 120, 12)
    set_notes(s, "Left: experiments/study/threshold_study.json; at the standard settings the replay registers 6 complaints, the same as the 6 registered sample complaints of the live engine. Whether those are true dead zones is not measurable (no ground truth). Right: experiments/study/seed_study.json; test sets of 20 traces each, 77,572 to 112,745 rows.")

    # 20 performance & testing
    s = S[19]
    rows = [["Measurement", "Result (median / 95th percentile, ms)"],
            ["API latency, 127.0.0.1", "; ".join(f"{n} {lat(k)[0]:.1f} / {lat(k)[1]:.1f}" for n, k in
                                                [("health", "GET /api/health"), ("probe ping", "GET /api/probe/ping"), ("models", "GET /api/ml/models"), ("complaints", "GET /api/complaints"),
                                                 ("analytics", "GET /api/analytics/summary"), ("better-signal (GP)", "GET /api/suggest (GP fit)"), ("zones (about 95)", "GET /api/coverage/hex"),
                                                 ("login (bcrypt)", "POST /api/auth/login (bcrypt)")])],
            ["Ingest", f"1 reading {lat('POST /api/ingest/readings x1')[0]:.1f} / {lat('POST /api/ingest/readings x1')[1]:.1f}; 20 readings {lat('POST /api/ingest/readings x20')[0]:.1f} / {lat('POST /api/ingest/readings x20')[1]:.1f}; 200 readings {lat_in200[0]:.1f} / {lat_in200[1]:.1f} (0.37 ms per reading)"],
            ["Automated tests", "61 passed in 16.04 s (pytest, real trained models): auth 11, ingest 9, ML 21, coverage 4, complaints 6, suggest 2, analytics 4, OpenCelliD 3, export 1"],
            ["Emulated phone session", "28 queued Dead readings sent as one batch; complaint detected 0.03 s and registered 0.6 s after upload; verified 14.6 s after resolve"],
            ["Defect found", "Five seconds after verification a second complaint was registered: the window still held 28 pre-fix Dead readings (28 of 40 = 70 % bad). Not fixed"],
            ["Training cost (CPU)", "cross-validation 247.5 s, MLP 14.3 s, Random Forest 15.9 s, XGBoost 28.1 s, total 330 s; Gaussian process 16.3 s; Intel Core i5-12500, 15.7 GB, no GPU"],
            ["Not measured", "load or concurrency, a real mobile network, Telegram / Gmail delivery; web build, firmware compile and accessibility checks are from docs/09, not re-run"]]
    table(s, rows, [0.19, 0.81], 16.5, 560)
    set_notes(s, "Latencies: experiments/study/api_latency.json, 30 calls each (15 for the Gaussian process), loopback on the same PC as the server; Python HTTP clients to localhost add about 2 s here so 127.0.0.1 was used. Tests run 2026-10-31.")

    # 21 comparison
    s = S[20]
    rows = [["System", "Task and data", "Method", "Reported / measured", "Extras", "Comparable?"],
            ["Base paper [1]", "6-class intrusion detection; UNSW-NB15, 257,673 records, 44 features", "Random Forest; Pearson filter; resampling; random 80/20 split", "Accuracy 90.17 % (unbalanced), 98.83 % (oversampled); training 307 s", "Comparison with DT, AdaBoost, NB, KNN, LR", "-"],
            ["Wong et al. [8] (closest topic)", "Weak spots from crowdsourced phone data; synthetic set, 4,000+ towers", "One-class SVM per tower vs convex hull", "F1 0.01-0.22 (hull 0.01-0.14)", "Operator planning only", "No: other data and metric"],
            ["SignalScout", "3-class signal zone; Irish LTE drive tests, 173,366 rows; held-out traces", "MLP vs RF, XGBoost, rules; trace-grouped CV; GP; zone engine", f"accuracy {TEST['accuracy'] * 100:.1f} %, macro-F1 {TEST['macro_f1']:.3f}; 5-split mean 0.783 +/- 0.033; 61 tests", "Complaint lifecycle, offline sync, verification", "No: other task, data and split"]]
    table(s, rows, [0.12, 0.21, 0.20, 0.21, 0.14, 0.12], 15.5, 500)
    set_paras(shape(s, 4), "Comparison with Base Paper (different task, data and split)")
    set_paras(shape(s, 8), "Different task, data and split: the base paper's 90.17 % / 98.83 % and our 83.5 % must not be ranked against each other. No claim is made that SignalScout is more accurate.", 13)
    set_notes(s, "State plainly: the base paper detects attacks in IoT network traffic on a random 80/20 split; SignalScout classifies signal quality on whole held-out drive-test traces. Shared: IoT-style data collection, a learned classifier, several classifiers compared, class imbalance handled (class weights instead of resampling). The system around the model is not covered by the base paper.")

    # 22-24 outputs
    s = S[21]
    set_paras(shape(s, 4), "Output \u2013 Coverage Map & Zone Details")
    two_pics(s, SHOTS / "04_coverage_map_field_area.png", SHOTS / "06_map_zone_details.png",
             "Coverage map of the emulated phone session: Strong hexagons, one Dead hexagon and the complaint pin",
             "Zone details: 46 readings, 39 % Strong and 61 % Dead; Better signal and Report buttons; operator Airtel")
    set_notes(s, "Screens 04 and 06 from docs/screenshots. The phone is an emulated Android Chrome session on one PC with scripted GPS positions; this is not a field trial.")
    s = S[22]
    set_paras(shape(s, 4), "Output \u2013 Complaint Lifecycle, Verified")
    two_pics(s, SHOTS / "14_complaint_registered.png", SHOTS / "17_complaint_verified.png",
             "Complaint SS-2026-000043 registered automatically: 28 Dead readings, 2 minutes, nearest strong spot 529 m NE",
             "The same complaint after the fix: Detected, Registered, Acknowledged, In progress, Resolved, Verified (3 of 3 new readings Strong)")
    set_notes(s, "Screens 14 and 17 from docs/screenshots. Timeline: registered 0.6 s after upload; resolved 12:23:31; verified automatically 14.6 s later. Notification e-mails were queued and retried but not delivered (connection closed); Telegram not linked.")
    s = S[23]
    set_paras(shape(s, 4), "Output \u2013 Phone Probe: Dead Zone & Better Signal")
    remove(s, 7)
    remove(s, 9)
    put_picture(s, SHOTS / "22_probe_live_dead.png", (60, 176, 240, 404), name="Phone probe: Dead, offline, 28 waiting")
    put_picture(s, SHOTS / "25_probe_better_signal.png", (338, 176, 240, 404), name="Phone probe: better signal 81 m NE")
    place_caption(s, 8, "Left: Dead, offline, 28 readings waiting to sync. Right: Better-signal tab, nearest strong spot 81 m NE from saved spots", 43, 590, 576, 70, 13)
    bullets_panel(s, 10, ["Offline, the probe keeps measuring and queues readings; the arrow comes from the Gaussian-process spots saved before going offline",
                          "Back online, the queue syncs in one batch and the server judges readings by their own timestamps",
                          "Round trip and speed on these screens come from localhost (1-4 ms, 800-1,600 Mbps), not from a mobile network"],
                  (657, 200, 576, 420), 19)
    for p in shape(s, 10).text_frame.paragraphs:
        p.alignment = PP_ALIGN.LEFT
    set_notes(s, "Screens 22 and 25 from docs/screenshots (phone 390 x 844 at 2x). Emulated session: the connection was switched off in the browser; only the Strong / Dead logic and the lifecycle are demonstrated.")

    # 25 conclusion
    s = S[24]
    fill(s, 7, ["Built SignalScout: a probe, an ingest service, a zone engine, a complaint lifecycle with automatic verification, a classifier and a better-signal predictor, in one FastAPI + React system.",
                f"Measured: accuracy {TEST['accuracy'] * 100:.1f} % and macro-F1 {TEST['macro_f1']:.3f} on held-out Irish traces; five-split mean macro-F1 {summ['PyTorch MLP']['mean']:.3f} +/- {summ['PyTorch MLP']['std']:.3f}; 61 tests pass; GP RMSE 6.34 dB.",
                "Findings: learned models beat range rules only when metrics are missing; the bad-share threshold is the setting that matters most (15 to 2 complaints); 756 Dead rows read as Strong (4.9 %).",
                "Limits: no field trial; Irish data and rule-derived labels; alert delivery not demonstrated; a verified zone can re-complain from stale readings; no MQTT, PostgreSQL, SMS gateway or ESP32 hardware run.",
                "Objectives: classification, better-signal, lifecycle and offline sync met; collection and automatic registration partly met."], 20, bullet=True)
    set_notes(s, "Conclusion. The headline 0.82 is the best of five splits; the honest figure is 0.783 +/- 0.033.")

    # 26 future scope
    s = S[25]
    fill(s, 7, ["Run a field trial with real phones on Indian networks and compare readings with a drive test; retrain or validate on Indian data.",
                "Reset the detection window after a verified fix so a repaired zone does not re-complain from stale readings.",
                "Demonstrate real Telegram, Gmail and SMS delivery; add an operator API integration if one is available.",
                "Run the ESP32 firmware on hardware; add a native client that can read RSRP and SINR, which a browser cannot.",
                "Collect human-labelled or operator-confirmed dead zones to measure complaint correctness; load-test and move beyond single-writer SQLite."], 22, bullet=True)
    set_notes(s, "Future scope follows the honest gaps in the results.")

    # 27 references (two columns; long author lists shortened for display)
    s = S[26]
    cited = [1, 2, 3, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16, 17, 19, 20, 21, 24, 25, 26, 31, 34]
    items = [f"[{i}] {short_ref(REFERENCES[i - 1])}" for i in cited]
    import copy as _copy
    base = shape(s, 7)
    clone = _copy.deepcopy(base._element)
    base._element.addnext(clone)
    clone.nvSpPr.cNvPr.set("id", "30")
    clone.nvSpPr.cNvPr.set("name", "References right column")
    half = 11
    for sh_id, part, left in ((7, items[:half], 40), (30, items[half:], 650)):
        sh = shape(s, sh_id)
        sh.left, sh.top, sh.width, sh.height = px(left), px(178), px(590), px(490)
        set_paras(sh, part, 10)
        for sp in sh.text_frame._txBody.iter(qn("a:spcPts")):
            sp.set("val", "300")
        for p in sh.text_frame.paragraphs:
            ppr = p._p.get_or_add_pPr()
            ppr.set("marL", "0")
            ppr.set("indent", "0")
            for child in list(ppr):
                if child.tag.endswith("buChar") or child.tag.endswith("buAutoNum"):
                    ppr.remove(child)
            etree.SubElement(ppr, qn("a:buNone"))
    set_notes(s, "References cited in this deck; numbers follow the full IEEE list in the report.")

    # 28 thank you
    set_paras(shape(S[27], 5), "Questions are welcome")
    set_notes(S[27], "Thank you. Questions are welcome.")

    # drop template pictures that no shape references any more
    for sl in S:
        xml = sl._element.xml
        for rel in list(sl.part.rels.values()):
            if rel.reltype.endswith("/image") and f'"{rel.rId}"' not in xml:
                sl.part.drop_rel(rel.rId)
    prs.save(OUT)
    print("saved", OUT, len(prs.slides._sldIdLst), "slides")


if __name__ == "__main__":
    build()
