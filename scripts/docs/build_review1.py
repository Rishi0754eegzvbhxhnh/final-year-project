"""Build 7.Review_1_PPT.pptx from D:\\abstracts\\Templates\\Review_1_PPT.pptx (16 slides) for SignalScout.

Every number comes from docs/REPORT_FACTS.md (or the base-paper figures quoted there). Run with system python:
    python scripts/docs/build_review1.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from deckkit import (fill, put_picture, replace_chart, set_notes, set_paras, set_table, shape, style_chart, table_size)  # noqa: E402
from doc_common import (BASE_PAPER, BATCH, BATCH_NAME, BATCH_TAG, COLLEGE, DEPT, DIAG, GUIDE, GUIDE_DESIG, PRODUCT,  # noqa: E402
                        REFERENCES, STUDENTS, SUBTITLE, TITLE, YEAR)
from pptx import Presentation  # noqa: E402

SRC = r"D:\abstracts\Templates\Review_1_PPT.pptx"
OUT = BATCH / "7.Review_1_PPT.pptx"
KEYWORDS = "mobile network, dead zone, signal classification, complaint automation, IoT, offline-first"


def scrub_theme(path):
    """The template's theme is named after another project: rename it."""
    import shutil
    import zipfile
    tmp = Path(str(path) + ".tmp")
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename.startswith("ppt/theme/") and item.filename.endswith(".xml"):
                data = data.decode("utf-8").replace("Hidden Risk", PRODUCT).encode("utf-8")
            zout.writestr(item, data)
    shutil.move(tmp, path)


def drop_orphan_images(prs):
    """Removing a picture shape leaves its image part (the template's diagram) attached to the slide: drop unused image relationships."""
    for slide in prs.slides:
        xml = slide.part._element.xml if hasattr(slide.part, "_element") else ""
        for rid, rel in list(slide.part.rels.items()):
            if rel.reltype.endswith("/image") and f'"{rid}"' not in xml:
                slide.part.drop_rel(rid)


def build():
    prs = Presentation(SRC)
    S = list(prs.slides)
    cp = prs.core_properties
    cp.title, cp.subject, cp.author, cp.keywords = f"{PRODUCT}: Review 1", TITLE, BATCH_TAG, KEYWORDS
    cp.category = cp.comments = cp.content_status = ""
    cp.last_modified_by = BATCH_TAG
    footer = f"{PRODUCT}  \u00b7  Review 1  \u00b7  {BATCH_TAG}"
    for lay in prs.slide_layouts:  # footer text lives on the layout
        for sh in lay.shapes:
            if sh.has_text_frame and sh.text_frame.text.startswith("The Hidden Risk"):
                set_paras(sh, footer)
    for sl in S:
        for sh in sl.shapes:
            if sh.has_text_frame and sh.text_frame.text.startswith("The Hidden Risk"):
                set_paras(sh, footer)

    # 1 title
    s = S[0]
    set_paras(shape(s, 2), PRODUCT)
    set_paras(shape(s, 3), SUBTITLE)
    set_paras(shape(s, 6), [f"{n}  {r}" for n, r in STUDENTS], 15)
    set_paras(shape(s, 8), f"{GUIDE}, {GUIDE_DESIG}")
    set_paras(shape(s, 9), [DEPT, f"{COLLEGE}  \u00b7  {BATCH_NAME}  \u00b7  {YEAR}"], 13)
    set_notes(s, "Review 1 covers problem identification and research for SignalScout, which finds weak and dead mobile-network zones from phone and ESP32 readings, suggests a nearby better-signal spot and registers and tracks a complaint automatically.")

    # 2 contents
    set_notes(S[1], "Nine parts: the abstract, the base paper, the literature survey, existing approaches and their limits, the research gap, the problem statement and objectives, the approach and architecture, expected outcomes and references.")

    # 3 abstract
    s = S[2]
    set_paras(shape(s, 2), "Abstract: from detection to a tracked complaint")
    fill(s, 8, "Weak signals and call drops persist, especially in rural and semi-urban areas. Users must notice a problem and report it by hand, and the complaint lacks technical and location detail. Coverage studies predict signal strength but stop at the prediction.", 16)
    fill(s, 13, "Collect readings from phones and low-cost ESP32 nodes, label each zone Strong, Weak or Dead with a neural network, suggest a nearby better-signal spot with a Gaussian Process, and register and follow a complaint automatically from detection to a verified fix.", 16)
    fill(s, 18, "A working prototype: one FastAPI service with SQLite, a React dashboard and a phone field probe that queues readings offline. No field trial yet; the models are trained on Irish drive-test data.", 16)
    set_notes(s, "Abstract in one slide. The batch abstract also names Raspberry Pi, GSM sensors, SMS gateways and MQTT; those were not built. The implemented system is a phone web probe plus optional ESP32 nodes, one HTTP service and complaints registered in the system's own database.")

    # 4 base paper
    s = S[3]
    fill(s, 5, BASE_PAPER, 14)
    set_paras(shape(s, 7), "Method")
    fill(s, 8, "Random Forest classifier for IoT network traffic. Min-max scaling, label encoding, a Pearson correlation filter (threshold 0.98) and random over- or under-sampling, with an 80/20 split. Compared with decision tree, AdaBoost, Bernoulli NB, KNN and logistic regression.", 15)
    set_paras(shape(s, 10), "Data and reported results")
    fill(s, 11, "UNSW-NB15: 257,673 records, 44 features, six classes kept. Accuracy 90.17 % unbalanced; 98.83 % with random oversampling; 81.66 % with undersampling. Training time 307.3 s with the filter, 321.6 s without.", 15)
    set_paras(shape(s, 13), "Stated limits and our adaptation")
    fill(s, 14, "Six classes and one dataset; a real-time model for IoT is listed as future work. We keep the pipeline idea (IoT data, features, several classifiers against baselines) for a different task: three signal-zone classes, with a complaint workflow around the model.", 15)
    set_notes(s, "Base paper: Maghrabi, IEEE Access 2024. It is an intrusion-detection study, so the task, the data and the labels all differ from ours. Its accuracy figures (90.17 %, 98.83 %) must not be compared with ours (83.5 %): different classes, data and split. It does not state whether oversampling happened before the split.")

    # 5 literature survey
    s = S[4]
    rows = [["Work", "Approach", "Data", "Reported result and our check"],
            ["Maghrabi 2024 [1] (base)", "Random Forest intrusion detection, correlation filter", "UNSW-NB15, 257,673 records", "90.17 % unbalanced, 98.83 % oversampled. Full text read"],
            ["Zaboub et al. 2023 [2]", "GAN to interpolate missing signal-strength values", "Public outdoor signal data", "No number seen. Metadata and abstract summary only"],
            ["Tarhuni et al. 2023 [3]", "Neural network from drone measurements; four coverage grades", "12 campus sites, Oman", "97 % accuracy as summarised by others; abstract page not opened"],
            ["Benisha, Thulasi Bai 2024 [4]", "Linear regression for received signal strength, multiband antenna", "Simulated + Wi-Fi RSS", "No error figure seen. Abstract not opened; weak relevance"],
            ["Yang et al. 2024 [5]", "Random Forest 5G RSRP estimator, online tool", "Drive tests, Putrajaya and UKM", "No number in the abstract. Summary only"],
            ["Fauzi et al. 2022 [6]", "Six model families compared for signal strength", "Drive tests, Malaysia", "Gaussian Process most accurate; tree ensemble advised. No numbers verified"],
            ["Jorgensen 2026 [7]", "Gaussian Process vs ray-tracing simulator, private 5G", "Robot campaign, KTH hall", "Gaussian Process cut throughput error by about two thirds. Full text read"],
            ["Wong et al. 2025 [8]", "One-class SVM per tower on crowdsourced data", "Synthetic, Vodafone-based", "F1 0.01 to 0.22 by band. Full text read"]]
    sz = table_size(rows, 1164, 560, [0.20, 0.30, 0.19, 0.31], 15, 9)
    set_table(shape(s, 6), rows, sz, widths=[0.20, 0.30, 0.19, 0.31], header_size=sz, row_h=40)
    set_notes(s, "Only [1], [7] and [8] were read as full text. For [2] to [6] only bibliographic records and paraphrased abstracts were checked, so no result is claimed beyond what the summaries say; the 97 % for [3] and the ranking for [6] should be re-checked before they are quoted. [8] reports low F1 (0.01 to 0.22) on a synthetic Vodafone-based set. None of these papers registers complaints or works offline.")

    # 6 supporting evidence
    s = S[5]
    set_paras(shape(s, 2), "Supporting evidence: learned models vs fixed ranges")
    ch = replace_chart(s, 4, ["All metrics", "No SINR / CQI", "Level only", "RSSI only"],
                       [("Ranges on reported metrics", [1.000, 0.698, 0.692, 0.185]),
                        ("Tuned single threshold", [0.674, 0.674, 0.674, 0.635]),
                        ("Random Forest", [1.000, 0.836, 0.678, 0.609]),
                        ("PyTorch MLP", [1.000, 0.838, 0.688, 0.619])], number_format="0.00")
    style_chart(ch, "Our pilot experiment: macro-F1 by metrics available (5-fold, grouped by trace)", ["9AA5B1", "D9A441", "2F6FB0", "1E8E5A"],
                number_format="0.00", legend=True, label_pt=9, axis_title="macro-F1")
    ch.value_axis.maximum_scale = 1.1
    set_paras(shape(s, 8), "Takeaway")
    fill(s, 9, "With SINR and CQI missing, learned models reach 0.84 against 0.70 for fixed ranges; with RSSI only, 0.62 against 0.19. Random Forest and the MLP are within the fold spread.", 14)
    set_paras(shape(s, 13), "Caveat")
    fill(s, 14, "Labels are rule-derived, so 1.000 with all metrics holds by construction. Data are Irish drive tests, not field data. This is our own prototype result, not a published figure.", 14)
    set_notes(s, "The chart is our own cross-validation result from docs/REPORT_FACTS.md section 4.1 (95 / 20 / 20 trace split, folds grouped by trace). It supports the idea of learning a classifier for devices that report only some metrics. It does not show that the model is accurate on Indian networks.")

    # 7 existing system
    s = S[6]
    set_paras(shape(s, 2), "Existing system and current approaches")
    steps = ["User notices poor signal", "Calls care or uses an app", "Types details by hand", "Complaint kept apart from measurements", "Operator drive tests, periodic", "Status often unclear"]
    for sid, t in zip((5, 8, 11, 14, 17, 20), steps):
        fill(s, sid, t, 14)
    set_paras(shape(s, 24), "Manual reporting, periodic drive tests")
    fill(s, 25, "Users report poor signal through customer-care calls, apps or portals. Operators run periodic drive tests. Complaints are tracked separately from the actual network measurements.", 16)
    set_paras(shape(s, 29), "Prediction-only studies")
    fill(s, 30, "ML studies predict signal strength with models such as Gaussian Process Regression and Random Forest [6], but stop at the prediction.", 16)
    set_notes(s, "Existing system as described in the batch literature survey (file 5).")

    # 8 limitations
    s = S[7]
    set_paras(shape(s, 2), "Limitations of existing methods")
    for tid, bid, ttl, body in [
        (7, 8, "No continuous monitoring", "Quality is checked at periodic drive tests, not in real time."),
        (12, 13, "Manual, incomplete reports", "Users must spot and report weak or dead zones; details may be incomplete or inaccurate."),
        (17, 18, "No zone class or advice", "No automatic Strong / Weak / Dead label and no pointer to a nearby better-signal area."),
        (22, 23, "Little visibility", "Limited end-to-end view of complaint status and coverage conditions.")]:
        set_paras(shape(s, tid), ttl)
        fill(s, bid, body, 18)
    set_notes(s, "The six limitations of the batch survey grouped into four.")

    # 9 research gap
    s = S[8]
    gaps = [("Prediction only", "Coverage studies predict signal strength with ML [2]-[6] and stop there."),
            ("Detection to complaint", "None of the surveyed papers turns a detected weak spot into a registered complaint; [8] finds weak spots for operator planning only."),
            ("Offline operation", "None of the surveyed papers describes offline-first collection for power or internet outages."),
            ("Follow-up", "Nothing links a complaint to later measurements that show whether the fix worked."),
            ("Base paper", "[1] detects intrusions in IoT traffic, not signal quality: its pipeline is reused, not its task.")]
    for (lid, tid), (lab, txt) in zip([(5, 6), (8, 9), (11, 12), (14, 15), (17, 18)], gaps):
        set_paras(shape(s, lid), lab)
        fill(s, tid, txt, 18)
    set_notes(s, "Research gap from the batch survey: studies predict coverage but have no real-time detection, offline support or automated complaint lifecycle. The statements about the surveyed papers apply to the papers we could check; [2] to [6] were read only as abstract summaries.")

    # 10 problem statement
    s = S[9]
    fill(s, 5, "Weak signals and call drops persist, especially in rural and semi-urban areas, because users must notice a problem and file a complaint by hand, and the complaint lacks accurate technical and location detail. Existing ML studies only predict coverage. Needed: an IoT and AI system that monitors signal quality continuously, classifies zones as Strong, Weak or Dead, and registers and tracks complaints automatically.", 24)
    set_paras(shape(s, 8), "Phone and ESP32 readings with GPS")
    set_paras(shape(s, 11), "Zone class, better spot, tracked complaint")
    set_paras(shape(s, 14), "Offline-first operation")
    set_notes(s, "Problem statement from the batch file (6). Inputs are the readings, outputs are the zone class, the better-signal suggestion and the complaint; the extra property is that collection continues during outages.")

    # 11 objectives
    s = S[10]
    fill(s, 4, ["Collect signal and service-quality data continuously from ESP32 nodes and smartphone APIs (phones give round trip, loss, speed and GPS).",
                "Classify signal zones as Strong, Weak or Dead using machine learning.",
                "Recommend nearby locations with better signal.",
                "Register complaints automatically for weak or dead zones (inside the system's own database; no SMS gateway).",
                "Track complaints from detection to resolution on a dashboard.",
                "Support offline-first operation during power or internet outages."], 22, bullet=True)
    set_notes(s, "The six objectives of the batch file (6). Two are worded for what was built: the batch text names RSSI and SINR, which a phone browser cannot read, and an SMS gateway or REST API, which was not integrated.")

    # 12 proposed approach
    s = S[11]
    for tid, bid, ttl, body in [
        (7, 8, "Field probe", "A phone web app measures round trip, loss, speed and GPS every 5-60 s and queues offline; ESP32 nodes post Wi-Fi and BLE data."),
        (12, 13, "Zone classifier", "A PyTorch MLP (24-64-32-3) labels readings Strong, Weak or Dead; Random Forest and XGBoost are the comparison."),
        (17, 18, "Zone engine", "Readings fall into H3 hexagon cells per operator; a sliding window finds a bad zone and registers a complaint."),
        (22, 23, "Better signal", "A Gaussian Process predicts the nearest spot with at least 80 % chance of Strong signal, with distance and bearing.")]:
        set_paras(shape(s, tid), ttl)
        fill(s, bid, body, 16)
    set_paras(shape(s, 27), "Web application and complaint lifecycle")
    fill(s, 28, "FastAPI + SQLite, React dashboard with live map, desk and automatic verification of the fix; roles user, engineer, admin.", 15)
    set_notes(s, "Four technical parts and the application around them. The batch abstract names Gaussian Process Regression and Random Forest: here the Gaussian Process is the better-signal predictor and the classifier is an MLP, with Random Forest as a compared model.")

    # 13 architecture
    s = S[12]
    put_picture(s, DIAG / "01_system_architecture.png", (215, 112, 790, 516), remove_ids=(4,), name="System architecture diagram")
    shape(s, 5).top = 632 * 9525
    set_paras(shape(s, 5), "Proposed architecture: field devices, one FastAPI service (ingest, zone engine, complaints, notifier, models), SQLite and optional external services")
    set_notes(s, "Phones and ESP32 nodes post readings to one FastAPI service on port 8202. The service classifies, groups readings by H3 cell and operator, runs the zone engine and complaint lifecycle, and pushes live updates to the dashboard. Map tiles, Telegram, Gmail, OpenCelliD and Gemini are optional external services.")

    # 14 expected outcomes
    s = S[13]
    for tid, bid, ttl, body in [
        (7, 8, "Continuous detection", "Weak and dead zones found from live readings without a user complaint."),
        (12, 13, "Zone classes", "Each reading and zone labelled Strong, Weak or Dead, with a confidence."),
        (17, 18, "Better-signal advice", "Nearest stronger spot suggested with distance and bearing."),
        (22, 23, "Automatic complaints", "A complaint with frozen evidence when a zone stays bad."),
        (27, 28, "Lifecycle tracking", "Detected to verified, with a timeline and automatic verification."),
        (32, 33, "Offline-first", "Readings queue during outages and sync when the link returns.")]:
        set_paras(shape(s, tid), ttl)
        fill(s, bid, body, 18)
    set_notes(s, "Expected outcomes are targets at this stage. The later reviews report what was measured, including that no field trial has been done.")

    # 15 references
    s = S[14]
    fill(s, 4, [f"[{i}] {r}" for i, r in enumerate(REFERENCES[:8], 1)], 16, min_pt=8, bullet=True, gap_pt=4)
    set_notes(s, "References [1] to [8], the ones cited on the slides; the full numbered list is in the report. [2] to [6] were checked as bibliographic records and abstract summaries, not read in full.")

    set_notes(S[15], "Thank you. Questions are welcome.")
    drop_orphan_images(prs)
    prs.save(OUT)
    scrub_theme(OUT)
    print("saved", OUT, len(prs.slides._sldIdLst), "slides")


if __name__ == "__main__":
    build()
