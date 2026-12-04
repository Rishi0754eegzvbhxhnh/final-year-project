"""Build 19.IEEE_Paper.docx: a six-page, two-column IEEE conference paper on SignalScout.

    python scripts/docs/make_paper_figures.py ; python scripts/docs/build_paper.py ; python scripts/docs/paper_finish.py

Every number comes from docs/REPORT_FACTS.md and experiments/study/*.json. References are a 20-entry subset of doc_common.REFERENCES,
numbered in order of first citation; every entry is cited and every citation is listed.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paper_kit as K  # noqa: E402
from docx.enum.section import WD_SECTION  # noqa: E402
from docx.enum.table import WD_TABLE_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Inches, Pt  # noqa: E402
from doc_common import BATCH, GUIDE, GUIDE_DESIG, REFERENCES, ROOT, STUDENTS  # noqa: E402

OUT = BATCH / "19.IEEE_Paper.docx"
FIG = ROOT / "docs" / "paper_figs"

# key -> index into doc_common.REFERENCES (0 = base paper)
KEYS = {"base": 0, "fauzi": 5, "jorg": 6, "wong": 7, "li": 8, "raca": 9, "rf": 11, "xgb": 12, "torch": 13, "adamw": 14, "calib": 15,
        "gp": 16, "sklearn": 18, "h3": 19, "ts36214": 20, "g114": 22, "traicp": 34, "traiapps": 35, "sommers": 36, "mobilyzer": 37}
ORDER: list[str] = []


def C(text: str) -> str:
    """Replace [@a,b] by [n], [m] numbered in order of first citation."""
    def sub(m):
        out = []
        for k in m.group(1).split(","):
            assert k in KEYS, k
            if k not in ORDER:
                ORDER.append(k)
            out.append(ORDER.index(k) + 1)
        out.sort()
        return "[" + ", ".join(str(n) for n in out) + "]"
    return re.sub(r"\[@([a-z0-9,]+)\]", sub, text)


class Paper(K.Paper):
    def front(self):
        p = self.d.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(K.TITLE)
        K.font(r, 24)
        p.paragraph_format.space_after = Pt(6)
        authors = [(n, f"Roll No. {rn}") for n, rn in STUDENTS] + [(GUIDE, f"{GUIDE_DESIG}, Project Guide")]
        t = self.d.add_table(rows=1, cols=len(authors))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        w = 7.12 / len(authors)
        for ci, (name, sub) in enumerate(authors):
            cell = t.rows[0].cells[ci]
            cell.width = Inches(w)
            first = True
            for line, bold in ((name, True), (sub, False), ("Dept. of CSE (Data Science)", False), ("[COLLEGE NAME]", False), ("[CITY]", False), ("[EMAIL]", False)):
                p = cell.paragraphs[0] if first else cell.add_paragraph()
                first = False
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = p.add_run(line)
                K.font(run, 9, bold=bold)
        sp = self.d.add_paragraph()
        sp.paragraph_format.space_after = Pt(2)
        sec = self.d.add_section(WD_SECTION.CONTINUOUS)
        sectpr = sec._sectPr
        cols = sectpr.find(qn("w:cols"))
        if cols is None:
            cols = OxmlElement("w:cols")
            sectpr.append(cols)
        cols.set(qn("w:num"), "2")
        cols.set(qn("w:space"), "360")

    def table(self, rows, caption, widths, size=7):
        return super().table([[C(c) for c in r] for r in rows], caption, widths, size)

    def references(self):
        self.h1("References")
        for i, key in enumerate(ORDER, 1):
            p = self.d.add_paragraph()
            r = p.add_run(f"[{i}]\t{REFERENCES[KEYS[key]]}")
            K.font(r, 8)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.left_indent = Inches(0.3)
            p.paragraph_format.first_line_indent = Inches(-0.3)
            p.paragraph_format.tab_stops.add_tab_stop(Inches(0.3))
            p.paragraph_format.space_after = Pt(1.5)


K.TITLE = "SignalScout: IoT-Driven Mobile Network Detection and Complaint Automation System"
K.ABSTRACT = (
    "Complaints about poor mobile coverage usually begin with a subscriber's phone call, long after the problem started, and rarely come "
    "with evidence. SignalScout is a working prototype that measures service quality from phones and ESP32 nodes, classifies each reading "
    "as Strong, Weak or Dead, groups readings into hexagonal zones per operator, and registers, tracks and automatically verifies a "
    "complaint when a zone stays bad. A PyTorch multilayer perceptron trained on 135 Irish LTE drive-test traces reaches 83.5 % accuracy on "
    "20 held-out traces; its macro-F1 averaged over four device profiles is 0.820 on the headline split, the best of five re-splits "
    "(mean 0.783 ± 0.033). A Gaussian process suggests a stronger spot nearby with a 6.34 dB signal-power error against 6.83 dB for "
    "inverse-distance weighting. In an emulated phone session on one PC, a complaint was registered 0.6 s after offline readings synced and "
    "verified 14.6 s after the fix; the same run exposed a defect that re-opened it on stale readings. No field trial was carried out."
)
K.KEYWORDS = ("complaint automation, crowdsourced measurement, Gaussian process, Internet of Things, mobile coverage, offline-first sensing, "
              "signal-quality classification")


def build():
    P = Paper()
    P.front()
    P.abstract()
    para = lambda t, **k: P.para(C(t), **k)

    # ---------------------------------------------------------------- I
    P.h1("I. Introduction")
    para("Learning-based Internet of Things (IoT) systems already classify network events, for example the Random Forest (RF) intrusion detector "
         "of the base paper [@base], but a classifier alone does not file, track or close a complaint. Mobile coverage shows the gap. A "
         "subscriber who stands in a dead zone has one way to be heard: call the operator, if the call connects, and describe the place. "
         "Operators and regulators in turn depend on drive tests and on averages. India's regulator (TRAI) has noted that call-drop figures "
         "averaged on a pan-service-area basis may not give the full picture [@traicp], and its citizen apps let users run speed tests "
         "and rate calls [@traiapps]. The cost is late detection, weak evidence, no precise location, and no record of whether a repair "
         "worked.")
    para("The gap is a system that notices a bad place from many small measurements, files the case itself with the evidence attached, "
         "lets an engineer work it, and then checks from new readings whether the repair held. Phones are the obvious sensors, but a "
         "phone in a dead zone cannot upload, so the readings must be kept and sent later without losing when they were taken; and a "
         "browser app cannot read radio signal strength, so what it can measure has to be stated honestly. Fixed low-cost ESP32 nodes "
         "can watch places such as a bus stand or a health centre.")
    para("This paper reports SignalScout, which connects measurement to complaint and to verification, as a working prototype on one PC "
         "and not a deployed service. Its contributions are:")
    P.numbered([
        "an offline-first field probe (a phone web app) and an ESP32 node format that feed one ingest service;",
        "a three-class zone classifier (Strong, Weak, Dead) evaluated by whole drive-test traces, a rule-based classifier for phone "
        "readings, and a Gaussian-process predictor of a stronger spot nearby;",
        "a zone engine and complaint lifecycle (detected, registered, worked, resolved, verified or reopened) with frozen evidence and "
        "automatic verification from new readings;",
        "an evaluation that reports cross-validation, five re-splits, error slices, a rule-sensitivity replay, latency, tests and one "
        "defect found in the end-to-end run.",
    ])
    para("Section II surveys related work, Section III describes the method, Section IV reports the results and Section V concludes.")
    P.h2("A. System Hardware")
    para("Every measurement was taken on one Windows 11 Pro PC with an Intel Core i5-12500 (6 cores), 15.7 GB of RAM and no GPU; all "
         "training ran on the CPU and the server, browser and emulated phone shared the machine.")
    P.h2("B. Software Requirements")
    para("Python 3.11.9 with PyTorch 2.14.0 (CPU) [@torch], scikit-learn 1.9.1 [@sklearn], XGBoost 3.2.0 [@xgb], NumPy 2.4.6, pandas 3.0.6, "
         "h3 4.5.0 [@h3], FastAPI 0.141.1, SQLAlchemy 2.0.54 and Pydantic 2.13.5; SQLite for storage; Node 24.19.0 with React 18.3.1, Vite 8.3, "
         "TypeScript 5.9, Tailwind 3.4, TanStack Query 5, Leaflet 1.9.4 and Recharts 3.10 for the web app; Chrome for the field probe, which "
         "needs HTTPS (a Cloudflare quick tunnel) to read GPS.")

    # ---------------------------------------------------------------- II
    P.h1("II. Literature Survey")
    para("**Base paper.** Maghrabi [@base] builds an RF intrusion detector for IoT networks on the UNSW-NB15 data (257,673 "
         "records, 44 features, six kept classes: Normal, Generic, Exploits, Fuzzers, DoS and Reconnaissance). The pipeline is min-max "
         "scaling, label encoding, a Pearson correlation filter at 0.98 that removes two features, random over- or under-sampling and an 80/20 "
         "split. The reported accuracy is 90.17 % on the unbalanced data, 98.83 % with random oversampling and 81.66 % with undersampling, "
         "against decision tree, AdaBoost, Bernoulli naive Bayes, k-nearest-neighbour and logistic-regression baselines; the filter cuts "
         "training time from 321.6 s to 307.3 s. The paper names six classes, one dataset and no real-time system as limits, and it does not "
         "state whether oversampling preceded the split.")
    para("**Coverage prediction.** Fauzi et al. compare more than 20 supervised learners on drive-test signal power and find Gaussian process "
         "regression most accurate and a Random Forest the best practical choice [@fauzi]. Jorgensen shows in a private-5G hall that a Gaussian process (GP) "
         "Gaussian processes cut the throughput error of a ray-tracing simulator by about two thirds, and that radio metrics alone do not "
         "predict end-to-end speed [@jorg]. Li et al. predict aerial coverage from base-station parameters with about 5 dB error on "
         "drone-collected data [@li]. All three predict a surface; none files a complaint.")
    para("**Crowdsourced measurement.** Sommers and Barford analysed more than three million crowd-sourced speed tests in 15 metro areas and "
         "found sub-regions with consistently better service [@sommers]. Mobilyzer offers apps a shared library for controlled measurements "
         "[@mobilyzer]. Wong et al. treat crowdsourced weak-spot detection as a one-class support vector machine (SVM) per cell tower; on a synthetic set "
         "derived from UK data their F1 stays below 0.23, modestly above a convex-hull baseline [@wong]. These works measure or map; they stop "
         "before a case is opened and followed up.")
    para("**Learning tools.** Random Forests [@rf] and gradient-boosted trees [@xgb] are the standard tabular baselines, a Gaussian process "
         "[@gp] gives a predictive interval, and temperature scaling repairs the over-confidence of neural networks [@calib]. SignalScout "
         "uses all four.")
    P.table([["Work", "Approach / data", "Reported result", "Limit"],
             ["Maghrabi [@base]", "Random Forest, UNSW-NB15 intrusions", "90.17 %; 98.83 % oversampled", "Other task; one dataset"],
             ["Fauzi [@fauzi]", ">20 learners, drive tests", "GPR best; RF advised", "Prediction only"],
             ["Jorgensen [@jorg]", "GP vs ray tracing, 5G hall", "Error down about 2/3", "One indoor site"],
             ["Sommers [@sommers]", "3 M+ crowd speed tests", "Local variation found", "No action step"],
             ["Wong [@wong]", "One-class SVM, synthetic", "F1 0.01-0.22", "Synthetic; low F1"],
             ["Li [@li]", "Deep model, UAV tests", "About 5 dB error", "Aerial; needs cell data"],
             ["Mobilyzer [@mobilyzer]", "Shared measurement library", "Design, no accuracy", "Measures only"],
             ["TRAI apps [@traiapps]", "Citizen speed tests, call ratings", "None given", "Follow-up not described"],
             ["This work", "Neural net + GP + rules, complaints", "Table II", "Emulated; Irish data"]],
            "Related work and this work", [0.25, 0.30, 0.24, 0.21], size=6.5)
    para("**Reading across the works.** Three points shape the design. First, results are not comparable across the table: each work "
         "has its own task, data and split, and the base paper's 90.17 % and 98.83 % describe six intrusion classes, not signal zones. "
         "Second, the coverage papers report errors in dB or throughput, which suit planning, while a complaint needs a decision per "
         "place, so SignalScout predicts a class per reading and aggregates by zone. Third, none of the surveyed works keeps the "
         "evidence of a bad place, hands it to a person, or tests whether the repair worked.")
    para("The gap is the step after detection: turning repeated bad readings into a complaint with evidence, following it to a fix and "
         "checking the fix with new readings. SignalScout adds that step and is evaluated openly on its limits.")

    # ---------------------------------------------------------------- III
    P.h1("III. Methodology")
    P.h2("A. Architecture and Main Flow")
    para("One FastAPI service (port 8202) exposes an application programming interface (API) of 62 routes in 12 routers and holds ingest, zone engine, complaint service, notifier and the three models, "
         "backed by SQLite with 10 tables (Fig. 1). The React web app has two faces: the dashboard (map, analytics, operator desk) and the "
         "field probe. A phone reaches the service through an HTTPS tunnel; ESP32 nodes post compact batches with a device key. Ingest is "
         "idempotent by a client-generated identifier, resolves the operator from the source address with a public IP-to-AS table, assigns an "
         "H3 hexagon at resolution 9, about 0.1 km² [@h3], classifies the reading and publishes it to a Server-Sent Events stream.")
    para("The main flow (Fig. 2) is measure, sync, classify, zone, register, work and verify. A reading is stored on the device first, so a "
         "lost connection becomes Dead readings that sync later and still count at the time they were taken.")
    P.h2("B. Field Probe and ESP32 Nodes")
    para("The field probe is a progressive web app opened in Chrome. Every 5 to 60 s it sends three timed round trips to the server, from "
         "which it takes the round-trip time, jitter and loss, and runs an adaptive download and upload test. Each reading carries the GPS "
         "position and a client identifier and is written to an IndexedDB queue first; the queue is sent in batches of up to 200 when "
         "the connection returns, and a Wake Lock keeps the screen on while the probe runs. Readings taken over Wi-Fi are excluded from "
         "mobile coverage. The probe also saves the places where service was Strong, so that the better-signal suggestion works offline. "
         "ESP32 nodes post compact Wi-Fi readings (received signal strength indicator, RSSI; latency; loss; GPS) with a device key and buffer them in flash while offline; "
         "their rules are Strong at RSSI of −67 dBm or better, Weak between −80 and −67 dBm or above 300 ms or 20 % loss, and "
         "Dead below −80 dBm or when disconnected. The firmware was compiled but not run on hardware here; a Python simulator posts "
         "the same format. Incoming values are range-checked against 3GPP-style limits and rejected outside them.")
    P.h2("C. Data")
    para("The zone classifier is trained on the 4G Long-Term Evolution (LTE) drive-test data of Raca et al. [@raca]: 135 one-hertz traces from two Irish "
         "operators, recorded from November 2017 to February 2018 with car, train, walking, static and other mobility, 174,523 raw rows. "
         "After keeping the two operators, setting 69 sentinel values to missing, dropping unlabellable rows and exact duplicates, 173,366 "
         "rows remain (LTE/NR 69.4 %, 3G 29.9 %, 2G 0.7 %). No Indian measurement is used for training. Each row is labelled by "
         "documented ranges, and the worst metric decides (LTE rule shown, with reference signal received power, RSRP, reference signal received quality, RSRQ, and signal-to-interference-plus-noise ratio, SINR):")
    P.eq("c = min_{m ∈ {RSRP, RSRQ, SINR}} b_{m}(x_{m}),  Dead < Weak < Strong", 1)
    para("with RSRP at least −100 dBm Strong and below −115 dBm Dead, RSRQ at −15 dB and SINR at 5 and −3 dB; the quantities "
         "are those of 3GPP TS 36.214 [@ts36214], but the cut-offs are the project's documented 3GPP-style ranges, not values from the "
         "standard. 3G and 2G use their own metrics. The shares are Strong 53.9 %, Weak 32.9 %, Dead "
         "13.2 %. The labels are therefore rule-derived, not human-labelled. Traces are split whole and stratified by mobility (seed 42): 95 "
         "for training, 20 for validation and 20 for test (81,859 rows). Row-level splits would put neighbouring seconds of one trace on "
         "both sides, so none is used. The validation traces choose the stopping epoch and the temperature; the test traces are scored once. "
         "Training uses the four device profiles together (467,354 training rows in all), so the availability flags tell the network which "
         "metrics a device could report.")
    P.figure(FIG / "p_arch.png", "System architecture of SignalScout.", width=3.3)
    P.figure(FIG / "p_flow.png", "Main flow from a phone reading to a verified fix.", width=3.2)
    P.h2("D. Zone Classifier")
    para("Inputs are 24 features: technology family, signal level and quality, SINR, RSSI, channel quality indicator (CQI), five availability flags, 30 s rolling "
         "median, minimum and standard deviation of level, and range bands. Devices differ in what they can report, so the model is trained and tested "
         "on four profiles made by blanking metrics: all metrics, no SINR/CQI, level only and RSSI only. The network is 24-64-32-3 with ReLU "
         "and dropout 0.1, trained with AdamW [@adamw] (learning rate 2e-3, weight decay 1e-4), class-weighted cross-entropy and early "
         "stopping on validation macro-F1 (it stopped after 10 epochs). Class weights handle the imbalance instead of the resampling used in "
         "the base paper. Temperature scaling [@calib] fits one value T on validation and is kept only because it lowered the calibration error:")
    P.eq("p = softmax(z / T),  T = 0.7756", 2)
    para("A Random Forest [@rf], XGBoost [@xgb], the documented ranges applied to whatever metrics a device reports, and a single tuned "
         "threshold serve as comparisons. The MLP is chosen because it scores highest on the cross-validation mean, but its lead is "
         "smaller than the fold spread (Section IV). On the CPU, cross-validation of all methods took 247.5 s and the final fits 15.9 s "
         "(Random Forest), 28.1 s (XGBoost) and 14.3 s (MLP), 330.1 s in all, so retraining on new data is cheap.")
    P.h2("E. Phone Rules, Radio Estimate and Better Signal")
    para("A browser cannot read signal strength, so a phone reading is classified from service quality, not by a trained model. "
         "Dead means offline or at least two of three round trips lost; Weak means one lost, a median round trip above 400 ms (the planning "
         "limit of ITU-T G.114 [@g114]) or a download below 2 Mbps; Strong otherwise. These rules define the class, so no accuracy is "
         "claimed for them. A gradient-boosted XGBoost model estimates the radio class from nine speed-test features and is shown only as "
         "supporting evidence.")
    para("To suggest a better place, readings are averaged into 10 m cells and a local Gaussian process [@gp] with a sum of two Matérn "
         "(ν = 1.5) kernels (length scales 33 m and 341 m for signal power) is fitted on cells within 1.5 km (at most 1,500). The nearest "
         "point on a 25 m grid with P(Strong) ≥ 80 % is returned with distance and bearing.")
    P.h2("F. Zone Engine and Complaint Lifecycle")
    para("For each (hexagon, operator) the engine keeps a sliding window of readings, ordered by reading time so that late uploads count "
         "correctly. With bad share s as the fraction of Weak or Dead readings:")
    P.eq("s = |{i ∈ w : c_{i} ∈ {Weak, Dead}}| / |w| ≥ 0.7", 3)
    para("with at least 8 readings in a 30 min window, a complaint is detected; if it persists for 15 min it is registered with frozen "
         "evidence and a generated summary, and the desk is notified by Telegram or e-mail through a retry queue. An engineer acknowledges, "
         "starts and resolves it with a note; five new readings, at least 70 % Strong, verify it, and 50 % Weak or Dead reopens it. A "
         "detected case without new readings is dismissed after 24 h. A demonstration preset (4 readings, 10 min, 2 min persistence) is used "
         "for the end-to-end run. A registered complaint freezes an evidence bundle: the readings that triggered it, the share by class, the "
         "most common reasons, the nearest measured strong spot and a generated summary text, exportable as JSON or CSV; every change of "
         "state is recorded with its actor in a timeline. An optional language-model rewrite of the summary is not configured here. "
         "Passwords are hashed with bcrypt, sessions use JSON Web Tokens with user, engineer and admin roles, and devices "
         "authenticate with a hashed key.")

    # ---------------------------------------------------------------- IV
    P.h1("IV. Results")
    P.h2("A. Test Conditions")
    para("Macro-F1 is the unweighted mean of the per-class F1 scores, so the smaller Dead class counts as much as Strong; calibration error "
         "(ECE) is the gap between stated confidence and accuracy over confidence bins. Classifier numbers come from 20 held-out traces scored once; cross-validation is 5-fold grouped by trace; the spatial "
         "cross-validation of the Gaussian process holds out whole 200 m blocks. Latency was measured on 127.0.0.1 on the same PC, so it "
         "excludes any real network. The end-to-end run used an emulated Android Chrome session driven by Playwright: scripted GPS near 17.385, 78.487, the "
         "connection switched off and on, and an Airtel-range address; the probe, API, models, zone engine and desk are the real code. "
         "Phone and server share one PC, so the 1-4 ms round trips and 800-1,600 Mbps downloads describe loopback, not a mobile network.")
    P.table([["Component / measure", "Result"],
             ["Zone MLP, 81,859 test rows: accuracy; macro-F1", "83.5 %; 0.827"],
             ["F1 Strong / Weak / Dead", "0.881 / 0.780 / 0.820"],
             ["Macro-F1 all / no SINR-CQI / level / RSSI", "1.000 / 0.861 / 0.726 / 0.691"],
             ["Mean over four profiles: MLP / RF / XGBoost", "0.820 / 0.809 / 0.811"],
             ["Mean: ranges / tuned threshold", "0.666 / 0.721"],
             ["Five re-splits, MLP mean ± std (range)", "0.783 ± 0.033 (0.742-0.820)"],
             ["Calibration error before / after scaling", "0.034 / 0.008"],
             ["Radio estimate, XGBoost: accuracy; macro-F1", "49.3 %; 0.498"],
             ["Tuned speed threshold: accuracy; macro-F1", "48.9 %; 0.466"],
             ["Better signal RSRP RMSE: GP / IDW / k-NN", "6.34 / 6.83 / 7.43 dB"],
             ["Strong/not agreement: GP / IDW", "82.8 % / 80.3 %"],
             ["Complaints registered at share 0.5 / 0.7 / 0.9", "15 / 6 / 2"],
             ["API median: health; hex map; suggest", "14.7; 259.2; 34.2 ms"],
             ["Ingest 200 readings, median", "74.5 ms (0.37 ms each)"],
             ["Backend tests (pytest)", "61 passed in 16.04 s"]],
            "Measured results", [0.62, 0.38], size=6.5)
    P.h2("B. Zone Classifier")
    para("On the held-out traces the MLP reaches 83.5 % accuracy and 0.827 macro-F1 (Table II). With all metrics every faithful method scores "
         "1.000, which only shows that nothing is broken because the labels are a function of those metrics. The value lies in the "
         "incomplete profiles: with level only the MLP scores 0.726 against 0.739 for the documented ranges, and with RSSI only it scores "
         "0.691 against 0.184. By class, precision is 0.844, 0.801 and 0.877 and recall 0.921, 0.760 and 0.770 for Strong, Weak and Dead; "
         "of 15,413 Dead rows 11,863 are found, 2,794 are called Weak and 756 Strong. "
         "Cross-validation (Fig. 3a) shows the same pattern, and the three learners "
         "differ by less than their fold spread (std 0.034 to 0.056 for the MLP in the three incomplete profiles).")
    para("The headline split is the most favourable of five. Re-splitting the 135 traces with seeds 42, 1, 2, 3 and 4 gives 0.820, 0.788, "
         "0.747, 0.742 and 0.818 for the MLP (mean 0.783 ± 0.033) and 0.779 ± 0.027 for the Random Forest; the MLP wins in three of five "
         "splits and its mean lead is far smaller than the spread between splits (Fig. 3b). Both learners beat the ranges baseline "
         "(0.626) in every split. Temperature scaling lowers the expected calibration error from 0.034 to 0.008. Of 13,544 errors, "
         "93.7 % are between neighbouring classes; 4.9 % of Dead rows are predicted Strong, the costly error for a complaint system. "
         "Error rises as metrics disappear (0.0 %, 13.0 %, 25.3 % and 30.8 % by profile) and differs by mobility: 1.1 % on train, 7.8 % "
         "static and 25.2 % walking. By technology the errors sit in the LTE/NR rows (18.8 % of 72,184) and almost not at all in 3G "
         "(0.03 % of 9,579), so the score is an LTE score. The most important feature by permutation is the worst-metric band (macro-F1 "
         "drop 0.283), which suggests that the network mostly re-learns the labelling rule and earns its keep when a metric is missing. "
         "A level-only check on a public Indian signal table of 16,829 rows agrees with the ranges on every row, "
         "which is a consistency check, not accuracy. In practice, a device that reports only RSSI should be expected to misclassify "
         "about three readings in ten, and one that reports only the signal level about one in four; such readings are weak "
         "evidence; the zone engine therefore acts on the share of bad readings over a window, not on any single reading.")
    P.figure(FIG / "p_results.png", "Cross-validated macro-F1 by device profile (a), mean macro-F1 on five re-splits (b) and signal-power RMSE of the better-signal map (c).", width=3.4)
    P.h2("C. Estimate, Better Signal and Rule Sensitivity")
    para("The speed-test radio estimate is weak: 49.3 % per test, three points above a tuned threshold, and 55.8 % per zone by majority "
         "vote, so it only supports the measured class. In five-fold spatial block cross-validation (812 points) the Gaussian process "
         "has the lowest signal-power error (6.34 dB, 82.8 % Strong/not agreement), followed by inverse-distance weighting (IDW, 6.83 dB) and "
         "k-nearest neighbours (k-NN, 7.43 dB). Its predictive bands are slightly conservative: the 50 %, 80 % and 95 % bands hold 62.1 %, 87.1 % and 96.2 % of the held-out "
         "points. A random hold-out of points gives a lower error of 5.23 dB, which shows how much easier a test without spatial blocks "
         "is. For download speed the gain over inverse-distance weighting is "
         "small (74.6 % against 74.4 % agreement). Replaying the zone rules on the 15,601 sample readings registers 6 complaints at the "
         "standard settings, equal to the live engine; the bad-share threshold is the sensitive setting (15 at 0.5, 2 at 0.9), while "
         "persistence, window and minimum readings change the count by at most 1-5. How many of these are true dead zones is not known. "
         "After the end-to-end run the database held 46 complaints; 38 came from the replayed sample data (6 registered, 28 dismissed and 4 "
         "still detected), so most detected cases never become complaints, which is what the persistence rule is for.")
    P.h2("D. End-to-End Scenario")
    para("In the emulated session the phone sent 18 readings online, was taken offline for about 2 min 15 s and queued 28 Dead readings. "
         "When the connection returned, one batch of 28 was accepted with no duplicate or rejection. The complaint was detected 0.03 s "
         "later and registered 0.6 s after the upload, with the evidence frozen at 28 readings, 100 % Dead, and the nearest measured strong "
         "spot 529 m away (Fig. 4). The desk acknowledged, started and resolved it, and 14.6 s after the resolution three new Strong readings "
         "verified it (Fig. 5). These times are for loopback and "
         "the demonstration preset, not for a real network or the standard settings.")
    P.figure(FIG / "p_zone.png", "Zone details on the coverage map: 46 readings, 61 % Dead, with Better signal and Report actions.", width=3.4)
    P.figure(FIG / "p_verified.png", "Complaint SS-2026-000043 after automatic verification (last four of six timeline steps shown).", width=3.4)
    P.h2("E. Service Speed and Tests")
    para("The service answers quickly on this PC. Medians over 30 calls on 127.0.0.1 are 14.7 ms for the health check, "
         "259.2 ms for the zone map of about 95 hexagons, 34.2 ms for a better-signal suggestion that fits a Gaussian process on the "
         "spot, and 74.5 ms for a batch of 200 readings (0.37 ms each); a login takes 208.6 ms because bcrypt is slow on purpose. The "
         "backend suite of 61 tests, which uses the real trained models and covers idempotent ingest, range rejection, device keys, "
         "roles and the complaint lifecycle, passed in 16.04 s. No test with concurrent users was run, and the web build, firmware "
         "compile and accessibility checks are reported in the project's test document but were not repeated for this paper.")
    P.h2("F. Comparison with the Base Paper")
    para("The base paper reports 90.17 % and 98.83 % for six intrusion classes on UNSW-NB15 with a random 80/20 split and resampling [@base]. "
         "SignalScout reports 83.5 % for three signal classes on Irish drive tests with whole traces held out and no resampling. The task, "
         "classes, data and split differ, so these figures must not be ranked. What is shared is the approach: IoT measurements, a feature "
         "pipeline, several classifiers against baselines, and accuracy and F1 reporting. What is added is the evaluation by trace and the "
         "system around the model. The base paper's future work, a real-time detector, is closest to the live ingest and zone engine here.")
    P.h2("G. Failure Cases and Limits")
    para("Five seconds after the fix was verified the engine registered a second complaint (SS-2026-000044) for the same zone, because the "
         "10 min window still held the 28 pre-fix Dead readings next to 11 new Strong ones (70 % bad). The window is not reset after a verified "
         "fix, so a repaired zone can re-complain from stale readings until they age out (30 min at standard settings). It was recorded, "
         "not fixed; starting a new window at the moment of verification would be the obvious remedy. Other limits: there was no field trial and no real complaint was sent; training data are Irish, not Indian; the labels "
         "are rule-derived; a browser cannot read signal strength; no notification was delivered (five e-mail "
         "rows were queued and retried but the mail connection closed, and Telegram was not linked to a chat); the ESP32 firmware was compiled but not run on hardware; SQLite and the single PC were not load-tested; "
         "and the batch documents' MQTT, Spring Boot, PostgreSQL, SMS gateway and Raspberry Pi were not built.")

    P.h2("H. Threats to Validity")
    para("Four things limit what the numbers mean. The labels are computed from the same metrics the model sees, so the classifier "
         "learns a rule, not an opinion of a person. The training traces come from two Irish operators in 2017-2018, whose coverage and "
         "traffic differ from Indian networks today. The headline score depends on which traces fall in the test set, as the five "
         "re-splits show. And the phone path never met a real radio network, so the strength of its Strong/Weak/Dead rules against "
         "what a subscriber feels is untested.")

    # ---------------------------------------------------------------- V
    P.h1("V. Conclusion and Future Scope")
    para("SignalScout covers the path from a phone or ESP32 reading to a classified zone, a registered complaint with evidence, work by an "
         "engineer and verification from new readings, and it runs on one ordinary PC. The classifier is well calibrated and useful when a "
         "device reports few metrics, but it is not clearly better than a Random Forest, and its headline score is the best of five splits "
         "(0.783 on average). The Gaussian process gives the lowest signal-power error for the better-signal suggestion, with a small "
         "margin for speed. The defects found, stale readings after a verified fix and an unproven notification path, are known and "
         "documented. Nothing here is a field result.")
    para("Against the objectives of the batch, detection from phone and ESP32 readings, classification, automatic complaint registration "
         "with a full lifecycle, a dashboard and offline-first operation are implemented and demonstrated on one PC. MQTT, Spring Boot, "
         "PostgreSQL, an SMS gateway and a Raspberry Pi, which the batch documents mention, were not built; HTTP, one FastAPI service and "
         "SQLite took their place. The main lesson is that a model score is the smaller part of such a system: the stale-window defect "
         "was found by running the whole loop, not by any metric in Table II.")
    para("Future work: (1) reset the detection window after a verified fix; (2) run a field trial with real phones on Indian networks "
         "and validate the models on local data; (3) add a calibrated ground truth for complaints and a load test of the ingest path; "
         "(4) deliver and measure notifications to a real operator desk, and run the ESP32 firmware on hardware; (5) tune the Strong/Weak/Dead "
         "limits for the phone rules against what subscribers report; and (6) label a sample of zones by hand, so that the complaint count "
         "can be turned into a precision figure and the rule-derived labels checked against people.")
    P.references()
    P.d.core_properties.title = K.TITLE
    P.d.core_properties.author = "Batch B2"
    P.d.save(OUT)
    unused = [k for k in KEYS if k not in ORDER]
    print("saved", OUT, "refs:", len(ORDER), ORDER, "unused:", unused)


if __name__ == "__main__":
    build()
