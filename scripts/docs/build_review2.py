"""Build 13.Review_2_PPT.pptx from D:\\abstracts\\Templates\\Review_2_PPT.pptx (20 slides) for SignalScout.

Every number is from docs/REPORT_FACTS.md and experiments/**/*.json. Two small images are made here (an MLP block diagram and a
three-phone screenshot strip) into scripts/docs/_deck_assets. Run with system python:
    python scripts/docs/build_review2.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from deckkit import (fill, put_picture, replace_chart, replace_everywhere, set_notes, set_paras, set_table, shape, style_chart, table_size)  # noqa: E402
from doc_common import (BATCH, BATCH_NAME, BATCH_TAG, CLASSIFIER_RUN, COLLEGE, DEPT, DIAG, EXPDIR, GUIDE, GUIDE_DESIG, PRODUCT, SHOTS,  # noqa: E402
                        STUDENTS, SUBTITLE, TITLE, YEAR)
from pptx import Presentation  # noqa: E402
from pptx.util import Emu  # noqa: E402

SRC = r"D:\abstracts\Templates\Review_2_PPT.pptx"
OUT = BATCH / "13.Review_2_PPT.pptx"
ASSETS = Path(__file__).resolve().parent / "_deck_assets"
KEYWORDS = "mobile network, dead zone, signal classification, complaint automation, IoT, offline-first"


def px(v):
    return Emu(int(v * 9525))


def cards(s, items, size=15):
    for tid, bid, ttl, body in items:
        set_paras(shape(s, tid), ttl)
        fill(s, bid, body, size, min_pt=10)


def frame_to(pic, frame):
    frame.left, frame.top, frame.width, frame.height = pic.left, pic.top, pic.width, pic.height


def make_assets():
    """MLP block diagram and a strip of three phone screenshots (real captures)."""
    ASSETS.mkdir(exist_ok=True)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch

    fig = plt.figure(figsize=(6.94, 5.18), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    boxes = [("Input: 24 features per reading", "technology family, level, quality, SINR, RSSI, CQI,\navailability flags, 30 s rolling statistics, range bands", "#E8EEF7"),
             ("Linear 24 to 64  +  ReLU  +  Dropout 0.1", "1,600 parameters", "#D6E4F5"),
             ("Linear 64 to 32  +  ReLU  +  Dropout 0.1", "2,080 parameters", "#D6E4F5"),
             ("Linear 32 to 3", "99 parameters", "#D6E4F5"),
             ("Softmax after dividing by T = 0.7756", "Strong  /  Weak  /  Dead  with a confidence", "#DDF0E4")]
    h, gap, top = 1.5, 0.45, 9.9
    for i, (t, sub, col) in enumerate(boxes):
        y = top - h - i * (h + gap)
        ax.add_patch(FancyBboxPatch((0.4, y), 9.2, h, boxstyle="round,pad=0.02,rounding_size=0.18", fc=col, ec="#1B2A41", lw=1.4))
        ax.text(5, y + h * 0.70, t, ha="center", va="center", fontsize=11.5, fontweight="bold", color="#1B2A41")
        ax.text(5, y + h * 0.30, sub, ha="center", va="center", fontsize=8.6, color="#3A4658")
        if i < len(boxes) - 1:
            ax.annotate("", xy=(5, y - gap + 0.04), xytext=(5, y - 0.02), arrowprops=dict(arrowstyle="-|>", color="#1B2A41", lw=1.5))
    fig.savefig(ASSETS / "mlp_architecture.png", facecolor="white")
    plt.close(fig)

    from PIL import Image, ImageDraw, ImageFont
    names = [("21_probe_live_strong.png", "1. Online: Strong"), ("22_probe_live_dead.png", "2. Offline: Dead, 28 queued"), ("23_probe_live_after_fix.png", "3. After the fix")]
    ph = 1100
    ims = []
    for f, _ in names:
        im = Image.open(SHOTS / f).convert("RGB")
        ims.append(im.resize((round(im.width * ph / im.height), ph), Image.LANCZOS))
    gap, lab = 30, 70
    W = sum(i.width for i in ims) + gap * (len(ims) + 1)
    sheet = Image.new("RGB", (W, ph + lab + gap), "white")
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 34)
    x = gap
    for im, (_, cap) in zip(ims, names):
        d.text((x, 14), cap, fill="#1B2A41", font=font)
        sheet.paste(im, (x, lab))
        d.rectangle((x - 1, lab - 1, x + im.width, lab + ph), outline="#9AA5B1", width=2)
        x += im.width + gap
    sheet.save(ASSETS / "phone_strip.png")
    desk = Image.open(SHOTS / "14_complaint_registered.png").convert("RGB")
    desk.crop((256, 64, desk.width, desk.height)).save(ASSETS / "complaint_crop.png")


def drop_orphan_images(prs):
    """Removing a picture shape leaves its image part (the template's diagram) attached to the slide: drop unused image relationships."""
    for slide in prs.slides:
        xml = slide.part._element.xml if hasattr(slide.part, "_element") else ""
        for rid, rel in list(slide.part.rels.items()):
            if rel.reltype.endswith("/image") and f'"{rid}"' not in xml:
                slide.part.drop_rel(rid)


def build():
    make_assets()
    prs = Presentation(SRC)
    S = list(prs.slides)
    replace_everywhere(prs, {"The Hidden Risk of Social Media": PRODUCT})
    cp = prs.core_properties
    cp.title, cp.subject, cp.author, cp.keywords = f"{PRODUCT}: Review 2", TITLE, BATCH_TAG, KEYWORDS
    cp.category = cp.comments = cp.content_status = ""
    cp.last_modified_by = BATCH_TAG

    # 1 title
    s = S[0]
    set_paras(shape(s, 2), PRODUCT)
    set_paras(shape(s, 3), SUBTITLE)
    set_paras(shape(s, 6), [f"{n}  {r}" for n, r in STUDENTS], 15)
    set_paras(shape(s, 8), f"{GUIDE}, {GUIDE_DESIG}")
    set_paras(shape(s, 9), [DEPT, f"{COLLEGE}  \u00b7  {BATCH_NAME}  \u00b7  {YEAR}"], 13)
    set_notes(s, "Review 2 covers the design, methodology and progress of SignalScout.")

    # 2 contents
    set_notes(S[1], "Twelve parts: recap, architecture, methodology, dataset, preprocessing, model and training, decision logic, data flow with modules and database, technology stack, progress, preliminary results and screens, and testing with challenges and next steps.")

    # 3 recap
    s = S[2]
    fill(s, 8, "Weak signals and call drops persist, mostly in rural and semi-urban areas. Users must notice and report a problem by hand, reports lack technical and location detail, and ML studies stop at predicting coverage.", 16)
    fill(s, 13, "A phone probe and optional ESP32 nodes feed one FastAPI service. A PyTorch MLP classifies zones, a Gaussian Process suggests better signal, and a zone engine registers and verifies complaints.", 16)
    for sid, t in zip((15, 18, 21, 24, 27), ["Phone or ESP32 readings", "Zone class and confidence", "Zone engine per H3 cell", "Complaint with frozen evidence", "Desk fixes, system verifies"]):
        fill(s, sid, t, 15)
    set_notes(s, "Recap of Review 1. The base paper [1] (Maghrabi, IEEE Access 2024) is an IoT intrusion-detection study with a Random Forest; we reuse its idea of an IoT data pipeline feeding a learned classifier compared with baselines, for a different task and different data.")

    # 4 architecture
    s = S[3]
    put_picture(s, DIAG / "01_system_architecture.png", (57, 124, 720, 518), remove_ids=(4,), name="System architecture diagram")
    fill(s, 5, ["Clients: React 18 + TypeScript dashboard (Vite, port 5202) and a phone field probe (PWA) with an offline IndexedDB queue.",
                "Service: one FastAPI app (port 8202), 62 routes in 12 routers: ingest, zone engine, complaints, notifier, live Server-Sent Events.",
                "Models: PyTorch MLP, XGBoost and Gaussian Process loaded at start-up.",
                "Data: SQLite with 10 tables.",
                "ESP32 nodes post batches with a device key; phones reach the server through a Cloudflare tunnel (HTTPS is needed for GPS)."], 16, bullet=True)
    set_notes(s, "Phones and nodes post to /api/ingest; the zone engine and complaint service run in the same process; a notifier queue retries Telegram and Gmail messages. The batch documents mention MQTT, Spring Boot and PostgreSQL; none was used.")

    # 5 methodology
    s = S[4]
    for sid, t in zip((5, 8, 11, 14, 17, 20, 23), ["Drive-test traces (135 files)", "prepare_data: clean, label, split by trace", "Train MLP, Random Forest, XGBoost; 5-fold CV", "Fit radio estimate and Gaussian Process", "Evaluate: held-out traces, 5 splits", "Load models at API start-up", "Ingest, classify, detect, verify"]):
        fill(s, sid, t, 14, min_pt=9)
    set_paras(shape(s, 25), "Labels from ranges")
    fill(s, 26, "Class labels come from documented 3GPP-style ranges, worst metric wins. The model's value lies in readings with missing metrics.", 15)
    set_paras(shape(s, 28), "Grouped by trace")
    fill(s, 29, "Splits and folds keep whole traces together, so neighbouring seconds of one drive never sit in both train and test.", 15)
    set_paras(shape(s, 31), "Reproducible")
    fill(s, 32, "Seed 42; a metrics.json per run; extra studies (error analysis, 5 splits, rule sensitivity) in experiments/study.", 15)
    set_notes(s, "Seven-step workflow from public drive-test traces to a running service. Offline training takes 330 s in total on the CPU.")

    # 6 dataset
    s = S[5]
    set_paras(shape(s, 2), "Dataset and input sources")
    ch = replace_chart(s, 4, ["Strong", "Weak", "Dead"], [("Share of cleaned rows (%)", [53.9, 32.9, 13.2])], number_format="0.0")
    style_chart(ch, "Class shares of the 173,366 cleaned rows", ["2F6FB0"], number_format="0.0", legend=False, label_pt=12, axis_title="percent of rows")
    rows = [["Source", "Size", "Use"],
            ["4G LTE drive tests, Ireland [10]", "135 traces, 173,366 rows", "Train, validate, test"],
            ["Patna cellular dataset [34]", "16,829 rows", "Consistency check only"],
            ["iptoasn table", "IPv4 ranges", "Operator from IP"],
            ["Sample data in the app", "15,601 readings, about 90 zones", "Demo replay, tagged Sample"],
            ["OpenStreetMap tiles", "Online tiles", "Dashboard map"]]
    sz = table_size(rows, 530, 400, [0.38, 0.36, 0.26], 12, 9)
    set_table(shape(s, 7), rows, sz, widths=[0.38, 0.36, 0.26], header_size=sz)
    set_notes(s, "The drive-test traces are from two Irish operators (Nov 2017 to Feb 2018, one row per second; bus 16, car 53, pedestrian 31, static 15, train 20 traces), a Kaggle copy under CC BY-SA 4.0. The Patna set holds signal level only and is a consistency check, not an accuracy test. Training data come from another country and the labels are derived from rules; the base paper used UNSW-NB15 network-traffic records instead.")

    # 7 preprocessing
    s = S[6]
    set_paras(shape(s, 2), "Data preprocessing")
    set_paras(shape(s, 7), "Cleaning and labels")
    fill(s, 8, "174,523 raw rows to 173,366: keep Operator A and B, set 69 sentinel values to missing, drop 10 unlabellable rows, drop exact duplicates. Labels come from range thresholds, worst metric wins. Shares: Strong 53.9 %, Weak 32.9 %, Dead 13.2 %.", 15)
    set_paras(shape(s, 12), "Features and profiles")
    fill(s, 13, "24 features: technology family, level, quality, SINR, RSSI, CQI, availability flags, 30 s rolling median, minimum and spread, deviation and range bands. Four device profiles are made by blanking metrics: all metrics, no SINR or CQI, level only, RSSI only.", 15)
    set_paras(shape(s, 17), "Splits and phone input")
    fill(s, 18, "By trace, stratified by mobility, seed 42: train 95 traces, validation 20, test 20 (81,859 rows). Phone readings carry round trip, loss, speed and GPS; readings over Wi-Fi are excluded from mobile coverage.", 15)
    set_notes(s, "Cleaning removes rows that cannot be labelled and exact duplicates; blanking metrics imitates cheap devices that report fewer fields. The speed-test set for the radio estimate is derived from the same traces: 6,288 train, 1,224 validation and 1,200 test tests.")

    # 8 model
    s = S[7]
    set_paras(shape(s, 2), "Model architecture")
    put_picture(s, ASSETS / "mlp_architecture.png", (75, 124, 693, 518), remove_ids=(4,), name="MLP architecture diagram")
    rows = [["Component", "Detail"], ["Zone classifier", "PyTorch MLP, 3,779 parameters"], ["Compared with", "Random Forest, XGBoost, ranges"], ["Radio estimate", "XGBoost, 9 speed features"], ["Better signal", "Gaussian Process, Matern kernels"], ["Phone rules", "thresholds, no learning"]]
    set_table(shape(s, 9), rows, 12, header_size=12)
    cap = shape(s, 6)
    cap.top = px(590)
    set_paras(cap, "Parameter count computed from the layer shapes (24x64+64, 64x32+32, 32x3+3).", 11)
    set_notes(s, "The batch documents name Gaussian Process Regression and Random Forest. Here a three-layer MLP is the zone classifier because it had the best mean cross-validated score, although Random Forest scored within the fold spread. The Gaussian Process predicts the better-signal spot; XGBoost estimates radio condition from phone speed tests and is weak (49.3 % per test).")

    # 9 training configuration
    s = S[8]
    set_paras(shape(s, 2), "Training configuration")
    rows = [["Setting", "Value"], ["Optimiser", "AdamW, lr 2e-3, weight decay 1e-4"], ["Loss", "Class-weighted cross-entropy"], ["Batch size", "1,024"],
            ["Early stopping", "Validation macro-F1, patience 4"], ["Training length", "10 epochs, best validation about 0.78"],
            ["Calibration", "Temperature T = 0.7756; ECE 0.034 to 0.008"], ["Seed and hardware", "42; CPU only"], ["Time", "MLP 14.3 s; whole run 330.1 s"]]
    set_table(shape(s, 10), rows, 13, header_size=13, row_h=38)
    pic = put_picture(s, EXPDIR / CLASSIFIER_RUN / "mlp_training.png", (672, 230, 550, 270), remove_ids=(5,), name="MLP training curves")
    frame_to(pic, shape(s, 6))
    set_paras(shape(s, 7), "Training loss and validation macro-F1 per epoch; validation peaks at epoch 6", 11)
    shape(s, 7).top = Emu(pic.top + pic.height + px(10))
    set_notes(s, "Hyper-parameters are read from the saved run (experiments/classifier_20260922_163745). Validation macro-F1 moves only between 0.773 and 0.783, so early stopping stops at epoch 10 without a clear peak. Temperature scaling was kept only because it lowered the calibration error on the test set.")

    # 10 decision logic
    s = S[9]
    put_picture(s, DIAG / "10_algorithm_flowchart.png", (45, 124, 620, 520), remove_ids=(4,), name="Zone engine flowchart")
    items = [(5, 6, 7, "Zone detection", "Per (H3 cell, operator): at least 8 readings in 30 min, 70 % or more Weak or Dead, for 15 min registers a complaint. Demo preset: 4 readings, 10 min, 2 min."),
             (8, 9, 10, "Phone probe rules", "Dead: offline or 2 of 3 round trips lost. Weak: 1 lost, median over 400 ms, or under 2 Mbps. Strong otherwise. The rules define the class; no accuracy is claimed."),
             (11, 12, 13, "Verify and reopen", "5 new readings with 70 % or more Strong verify a fix (3 in the demo); 50 % Weak or Dead reopens. Known defect: stale readings can re-complain.")]
    for card, tid, bid, ttl, body in items:
        c = shape(s, card)
        t, b = shape(s, tid), shape(s, bid)
        c.left, c.width = px(690), px(531)
        t.left, t.width = px(714), px(490)
        b.left, b.width = px(714), px(490)
        set_paras(t, ttl)
        t.top, t.height = c.top + px(10), px(40)
        b.top, b.height = c.top + px(50), px(92)
        fill(s, bid, body, 15, min_pt=10)
    set_notes(s, "Decision logic. Standard thresholds are in the admin settings: n at least 8, window 30 min, bad share 70 %, persistence 15 min; verification needs 5 new readings with 70 % Strong; unconfirmed detections are dismissed after 24 h. In the end-to-end run the window still held 28 pre-fix Dead readings 5 s after the fix was verified, so a second complaint was registered (SS-2026-000044). The code was not changed.")

    # 11 data flow
    s = S[10]
    set_paras(shape(s, 2), "Data flow and modules")
    put_picture(s, DIAG / "04_dfd_level1.png", (57, 118, 470, 340), remove_ids=(4,), name="DFD level 1")
    put_picture(s, DIAG / "05_dfd_level2.png", (545, 118, 676, 340), name="DFD level 2")
    set_paras(shape(s, 5), "DFD level 1 (left) and level 2 expansion of process 2.0 (right)", 11)
    shape(s, 5).left, shape(s, 5).top = px(57), px(462)
    rows = [["Module", "Responsibility"], ["Ingest", "idempotent by client_uuid, range checks, operator from IP, H3 cell, classify, publish"],
            ["Zone engine", "sliding window per cell and operator: detect, register, dismiss, verify, reopen; sweep every 30 s"],
            ["Complaints, notifier", "lifecycle and timeline, frozen evidence, Telegram and Gmail queue with retry"]]
    set_table(shape(s, 12), rows, 12, widths=[0.22, 0.78], header_size=12, row_h=34)
    shape(s, 12).top = px(492)
    set_notes(s, "Level 1 splits the system into processes and data stores; level 2 opens the process that turns readings into zone state. Level 0, the use case and the sequence diagram are in the report.")

    # 12 database and UML
    s = S[11]
    set_paras(shape(s, 2), "Database design and UML")
    put_picture(s, DIAG / "06_er_diagram.png", (57, 118, 385, 400), remove_ids=(5,), name="ER diagram")
    put_picture(s, DIAG / "07_uml_class_diagram.png", (455, 118, 370, 400), name="UML class diagram")
    set_paras(shape(s, 6), "ER diagram, 10 tables (left) and UML class diagram (right)", 11)
    shape(s, 6).left, shape(s, 6).top, shape(s, 6).width = px(57), px(524), px(768)
    rows = [["Table", "Key fields", "Role"],
            ["users, devices", "role; device key hash", "accounts, phones, nodes"],
            ["readings", "client_uuid, h3_cell, about 45 columns", "every measurement"],
            ["zone_states", "key h3_cell + operator", "window state"],
            ["complaints, events", "status, evidence, timeline", "lifecycle"],
            ["notifications, others", "queue, sync_batches, settings, cell_towers", "delivery, config"]]
    set_table(shape(s, 13), rows, 10, widths=[0.30, 0.42, 0.28], header_size=10, row_h=30, total_px=371)
    t = shape(s, 13)
    t.left, t.top, t.width = px(850), px(150), px(371)
    set_notes(s, "Ten SQLite tables created by SQLAlchemy; readings is the large one (about 45 columns, idempotent by client_uuid). zone_states has the primary key (h3_cell, operator).")

    # 13 technology
    s = S[12]
    cards(s, [(7, 8, "Language", "Python 3.11.9, TypeScript 5.9, Node 24"),
              (12, 13, "Machine learning", "PyTorch 2.14 (CPU), scikit-learn 1.9, XGBoost 3.2, NumPy 2.4, pandas 3.0"),
              (17, 18, "Maps and zones", "H3 4.5 hexagon cells, Leaflet 1.9, OpenStreetMap tiles, iptoasn"),
              (22, 23, "Backend", "FastAPI 0.141, SQLAlchemy 2.0, Pydantic 2.13, JWT, bcrypt, Server-Sent Events"),
              (27, 28, "Frontend", "React 18.3, Vite 8, Tailwind 3.4, TanStack Query 5, Recharts 3.10, PWA service worker"),
              (32, 33, "Storage, devices, tests", "SQLite; ESP32 firmware (arduino-cli build) and Python simulator; pytest")], 17)
    set_notes(s, "Versions measured in the project virtual environment. The batch documents mention Spring Boot, PostgreSQL, MQTT and a Raspberry Pi; none of these was used.")

    # 14 progress
    s = S[13]
    rows = [["Item (batch documents)", "What was built"],
            ["Phone probe with offline queue", "Built; only an emulated session on one PC"],
            ["RSSI and SINR from devices", "Browsers cannot read them; present only in replayed drive tests"],
            ["MQTT, Spring Boot, PostgreSQL", "Not built: HTTP, one FastAPI service, SQLite"],
            ["SMS gateway or operator API", "Not built; Telegram and Gmail queued, delivery not shown"],
            ["Raspberry Pi, GSM sensors", "Not built; ESP32 firmware compiled, not run on a board"],
            ["Gaussian Process and Random Forest", "MLP classifier; Gaussian Process for better signal"],
            ["Complaint lifecycle dashboard", "Built; stale-window defect found, not fixed"],
            ["Field trial", "Not done"]]
    sz = table_size(rows, 787, 470, [0.38, 0.62], 13, 9)
    set_table(shape(s, 15), rows, sz, widths=[0.38, 0.62], header_size=sz)
    for vid, lid, v, lab in [(6, 7, "62", "API routes in 12 routers"), (9, 10, "10", "database tables"), (12, 13, "61 / 61", "backend tests passing")]:
        set_paras(shape(s, vid), v)
        set_paras(shape(s, lid), lab)
    set_notes(s, "Progress against the batch documents. The core chain works end to end on one PC: probe, ingest, classifier, zone engine, complaint, desk, automatic verification. Differences from the batch documents are listed rather than hidden.")

    # 15 preliminary results
    s = S[14]
    set_paras(shape(s, 2), "Preliminary results: held-out test traces")
    ch = replace_chart(s, 4, ["All metrics", "No SINR / CQI", "Level only", "RSSI only"],
                       [("PyTorch MLP", [1.000, 0.861, 0.726, 0.691]), ("Random Forest", [1.000, 0.859, 0.712, 0.664]), ("Ranges on reported metrics", [1.000, 0.742, 0.739, 0.184])], number_format="0.00")
    style_chart(ch, "Macro-F1 on the 20 held-out test traces, by metrics available", ["1E8E5A", "2F6FB0", "9AA5B1"], number_format="0.00", legend=True, label_pt=10, axis_title="macro-F1")
    ch.value_axis.maximum_scale = 1.1
    for vid, lid, v, lab in [(6, 7, "0.820", "headline macro-F1 (seed 42): the best of five splits"), (9, 10, "0.783", "mean of five splits, std 0.033 (range 0.742 to 0.820)"), (12, 13, "4.9 %", "of Dead test rows predicted Strong")]:
        set_paras(shape(s, vid), v)
        set_paras(shape(s, lid), lab)
    set_notes(s, "MLP on all 81,859 test rows: accuracy 83.5 %, macro-F1 0.827; per class F1 Strong 0.881, Weak 0.780, Dead 0.820. All-metrics 1.000 holds by construction because the labels are a function of those metrics. The MLP beats Random Forest in 3 of 5 splits and its mean advantage (0.783 vs 0.779) is far smaller than the spread between splits. 93.7 % of errors are between adjacent classes. The accuracies of the base paper (90.17 %, 98.83 %) are for another task and must not be compared with these.")

    # 16 output screens
    s = S[15]
    p1 = put_picture(s, ASSETS / "complaint_crop.png", (45, 128, 590, 476), remove_ids=(4,), name="Complaint screenshot")
    p2 = put_picture(s, ASSETS / "phone_strip.png", (645, 128, 590, 476), remove_ids=(7,), name="Phone probe screenshots")
    frame_to(p1, shape(s, 5))
    frame_to(p2, shape(s, 8))
    set_paras(shape(s, 6), "Complaint SS-2026-000043: timeline, evidence and map (emulated session)", 11)
    set_paras(shape(s, 9), "Phone probe: online, offline with a better-signal hint, after the fix", 11)
    for cap_id, p in ((6, p1), (9, p2)):
        shape(s, cap_id).top = Emu(max(p.top + p.height + px(12), px(500)))
    set_notes(s, "Real captures of the running application. The phone is an emulated Chrome session on the same PC as the server, so the speeds on screen are loopback values, not mobile-network values. Other screens (dashboard, coverage map, analytics, model performance, desk, settings) are in the report.")

    # 17 testing
    s = S[16]
    set_paras(shape(s, 2), "Initial testing and observations")
    rows = [["Test file", "Tests", "Result"], ["test_ml", "21", "passed"], ["test_auth", "11", "passed"], ["test_ingest", "9", "passed"], ["test_complaints", "6", "passed"],
            ["test_coverage, analytics", "4 + 4", "passed"], ["test_opencellid", "3", "passed"], ["test_suggest", "2", "passed"], ["test_field_export", "1", "passed"], ["Total", "61", "16.04 s"]]
    set_table(shape(s, 18), rows, 14, widths=[0.5, 0.2, 0.3], header_size=14, row_h=40)
    fill(s, 5, ["61 backend tests pass in 16.04 s with the real trained models and a temporary database.",
                "They cover idempotent ingest, range rejection, device keys, roles, MLP loading, Gaussian Process suggestions, the complaint lifecycle and anonymised export.",
                "Loopback latency (same PC): 200 readings in 74.5 ms median, map zones 259 ms, login 209 ms (bcrypt).",
                "Emulated phone run: complaint registered 0.6 s after the offline batch arrived, verified 14.6 s after the fix.",
                "Not done: load test, field trial, real hardware; web build and accessibility checks were not repeated for this review."], 17, bullet=True)
    set_notes(s, "Per-file counts from docs/09_TESTING.md sum to 61. The latency figures are medians of 30 calls on 127.0.0.1; they say nothing about a mobile network or concurrent users. Web build, firmware compile and axe-core accessibility results are reported in docs/09_TESTING.md and were not re-run.")

    # 18 challenges
    s = S[17]
    cards(s, [(7, 8, "No radio metrics in a browser", "A phone browser cannot read RSSI or SINR; the probe measures round trip, loss and speed instead."),
              (12, 13, "Loopback measurements", "Phone and server shared one PC: 1-4 ms and 800-1,600 Mbps describe localhost, not a network."),
              (17, 18, "Stale-window defect", "After a verified fix, old readings caused a second complaint 5 s later. Not fixed."),
              (22, 23, "Irish training data", "Drive tests from Ireland with rule-derived labels; not validated on Indian data."),
              (27, 28, "Result variance", "The headline 0.820 is the best of five splits; the mean is 0.783 +/- 0.033."),
              (32, 33, "Delivery not shown", "Telegram and Gmail alerts were queued, not delivered; ESP32 firmware not run on hardware.")], 16)
    set_notes(s, "Six real challenges and findings, each backed by a number in docs/REPORT_FACTS.md. The speed-to-radio estimate is also weak (49.3 % per test, about 3 points above a tuned threshold) and is shown only as supporting evidence.")

    # 19 next steps
    s = S[18]
    for sid, t in zip((5, 8, 11, 14), ["Field trial", "Fix the findings", "Local training data", "Final report and demo"]):
        fill(s, sid, t, 16)
    fill(s, 15, ["Run a field trial with real phones on mobile networks; so far there is one emulated session on one PC.",
                 "Reset the zone window after a verified fix; test Telegram and Gmail delivery with credentials configured.",
                 "Collect local drive-test data and check the classifier and Gaussian Process on it, per operator.",
                 "Run the firmware on an ESP32 board; complete the report and the final demonstration."], 17, bullet=True)
    set_notes(s, "Remaining work: real-world measurement, the defect fixes found in testing, validation on local data, then the report and final demonstration.")

    set_notes(S[19], "Thank you. Questions are welcome.")
    # template leftovers in shape names and picture descriptions (slide 18 cards)
    for n, sid in enumerate((4, 9, 14, 19, 24, 29), 1):
        shape(S[17], sid).name = f"Challenge card {n}"
    for sh in S[17].shapes:
        if sh.shape_type == 13:
            sh._element.nvPicPr.cNvPr.set("descr", "icon")
    from pptx.opc.constants import RELATIONSHIP_TYPE as RT
    for m in prs.slide_masters:
        th = m.part.part_related_by(RT.THEME)
        th._blob = th.blob.replace(b"Hidden Risk", PRODUCT.encode())
    drop_orphan_images(prs)
    prs.save(OUT)
    print("saved", OUT, len(prs.slides._sldIdLst), "slides")


if __name__ == "__main__":
    build()
