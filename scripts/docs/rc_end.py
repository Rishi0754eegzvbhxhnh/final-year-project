"""Implementation decisions, conclusion, future scope, references and appendices for SignalScout."""
from __future__ import annotations

from docx.shared import Inches

from doc_common import REF_IDS, REFERENCES, ROOT, exp, study, CLASSIFIER_RUN
from rc_results import ERR, LAT, SEEDS, extra_block, pc, ref

C = exp(CLASSIFIER_RUN)
SM = SEEDS["summary"]["PyTorch MLP"]
# Entries that docs/LITERATURE_NOTES.md marks as only partly verified, not verified, or known from an abstract summary only.
PARTLY = ["R3", "R9", "R17", "R21", "R23", "R25", "R38"]
NOT_VERIFIED = ["R33"]
ABSTRACT_ONLY = ["R1", "R2", "R4", "R5"]


def _num(ids):
    return ", ".join(f"[{REF_IDS.index(i) + 1}]" for i in ids)


def _grab(rel: str, marker: str, n: int) -> str:
    """n lines of a real source file (path relative to the project root), starting at the first line that contains `marker`."""
    lines = (ROOT / rel).read_text(encoding="utf-8").splitlines()
    i = next(k for k, ln in enumerate(lines) if marker in ln)
    return "\n".join(lines[i:i + n])


def sec_decisions(d):
    d.h2("Implementation Decisions and Reasoning")
    d.p("The table lists the main implementation decisions and the reason for each. Most follow from four constraints: the product had to run on one ordinary Windows PC with no paid service, a phone browser exposes no radio metrics, "
        "no labelled call-quality data for India were available, and the batch documents named several components (MQTT, Spring Boot, PostgreSQL, an SMS gateway, a Raspberry Pi) that were deliberately not built.")
    d.table([["Decision", "Why"],
             ["One FastAPI service and SQLite instead of Spring Boot, MQTT and PostgreSQL " + f"{ref('R23')}", "Phones and nodes send small batches every 5 to 60 seconds, so HTTP(S) is enough and no broker is needed; one process with ten tables installs with two double-clicks. The costs are one writer at a time and no tested concurrency (Chapter 9)"],
             ["A phone web app (PWA in Chrome) instead of a native app", "Nothing to install and one code base for phone and desktop. The price is that a browser cannot read RSSI, RSRP or SINR, so phone readings measure service quality (round trip, loss, speed) instead of radio strength"],
             ["Phone readings classified by rules, not by the learned model", "No ground-truth labels exist for service quality, so a model could only copy its own rules. The bands use the ITU-T G.114 interactive-voice limit of 400 ms " + f"{ref('R22')}" + " and a 2 Mbps download floor, and every reading carries its reasons"],
             ["Zone classifier trained on blanked-metric device profiles", "Real devices report different metrics; blanking metrics in training teaches one model to work on all four profiles. The labels use documented 3GPP-style ranges " + f"{ref('R20')}, {ref('R21')}" + " with the worst metric winning, so \"all metrics\" is 1.000 by construction"],
             ["Splits and folds grouped by trace, stratified by mobility", "Neighbouring seconds of a trace are almost identical, so a random split would leak. Grouping by trace gives honest folds; the five-split study shows how much the test set still matters"],
             ["Class-weighted loss and macro-F1 instead of resampling", f"Dead is 13.2 % of the rows and the rare, costly class. Weighting avoids duplicating rows before the split, and macro-F1 stops the majority class hiding errors. AdamW {ref('R14')} and early stopping on validation macro-F1 (stopped after 10 epochs)"],
             ["MLP kept although Random Forest and XGBoost score within the fold spread " + f"{ref('R11')}, {ref('R12')}", "It had the best mean cross-validated macro-F1 (0.786 against 0.781 and 0.784) and exports to the same in-process registry; the difference is not significant and the report says so"],
             ["Temperature scaling kept only if it lowers calibration error " + f"{ref('R15')}", "A confidence is shown with every label. T = 0.7756 lowered the test ECE from 0.034 to 0.008, so it was kept; it is checked, not assumed"],
             ["Gaussian Process on 10 m cells, local within 1.5 km, two Matern scales " + f"{ref('R16')}, {ref('R17')}", "A GP gives an uncertainty as well as a value, so a suggestion can require a probability of at least 80 %. A global GP would not scale, so the service fits at most 1,500 cell means near the user; two length scales (33 m and 341 m learned) capture street-level and area-level change"],
             ["Hexagonal zones (H3 resolution 9, about 0.1 km2) per operator " + f"{ref('R19')}", "Uniform neighbours and area; one zone per operator because one operator's dead spot is another's strong one"],
             ["Detection rules on reading time, with a sliding window, persistence and automatic verification", "A phone that was offline uploads old readings; judging persistence on the readings' own times registers a complaint at once instead of after another wait. The window is not cleared on verification, which caused the stale-window defect"],
             ["Operator found from the request IP (iptoasn) " + f"{ref('R32')}", "A browser cannot read the SIM operator; the autonomous-system number of the mobile network is a workable stand-in. Forwarded addresses are trusted only from the local machine, so a remote client cannot fake its operator"],
             ["Idempotent upload by `client_uuid`; IndexedDB queue and background sync", "Retries after a lost response must not duplicate readings; the queue lets a phone measure with no connection and upload with the original times"],
             ["Saved strong spots for an offline better-signal hint", "In a dead spot the server cannot be asked; the phone keeps strong spots refreshed every 30 minutes or 1 km and points to the nearest"],
             ["Cloudflare quick tunnel for the phone link " + f"{ref('R28')}", "Browser GPS needs HTTPS; the tunnel gives it with no certificate or domain. The address changes at each start, so the QR code page refreshes every 5 seconds"],
             ["bcrypt " + f"{ref('R25')}" + ", signed tokens " + f"{ref('R24')}" + ", hashed device keys, three roles", "Standard, small and testable; a stolen database does not reveal passwords or device keys, and a field user sees only their own readings"],
             ["Telegram and Gmail for the desk through a retrying queue; no SMS gateway", "Both are free and need only a token or an app password; every message is a database row with attempts and an error, so failure is visible. An SMS gateway or operator API needs an external account outside the project's single-PC, no-paid-service limits"],
             ["Replay of public drive-test data as sample data, tagged Sample, never notifying", "A new installation shows a working map and desk at once; tagging and the notification switch stop sample data being mistaken for field data"]],
            "Implementation decisions", widths=[0.38, 0.62], font=8.5)


def sec_conclusion_summary(d):
    d.h2("Summary of the Work")
    d.paras(
        "This project built SignalScout, an IoT-style system that finds mobile-network dead zones, turns each persistent one into a complaint with its evidence, follows the complaint to a verified fix and works with no connection. "
        "A phone (a web app in Chrome) or an ESP32 node measures and uploads readings in batches. The service classifies each reading Strong, Weak or Dead (a PyTorch MLP for radio readings, transparent rules for phone service quality), groups readings into hexagonal zones per operator, "
        "and a zone engine registers a complaint when a zone stays bad, notifies the desk, lets an engineer acknowledge, work and resolve it, and verifies the fix from new readings. A Gaussian Process points a user to a nearby spot with better signal, also offline. "
        "The system has 62 routes in 12 routers, ten database tables, a React dashboard with a phone probe and a back-end test suite of 61 tests.",
        f"On the measured side: the zone classifier scores macro-F1 {C['test_overall_chosen']['macro_f1']:.3f} and accuracy {pc(C['test_overall_chosen']['accuracy'])} on 20 held-out traces, but the headline split (0.820) is the best of five and the mean is {SM['mean']:.3f} +/- {SM['std']:.3f}; "
        f"the confidence is well calibrated (ECE {C['calibration']['ece_after']:.3f}); the better-signal predictor beats inverse distance by about 0.5 dB on unseen blocks; and in a scripted scenario a complaint was registered 0.6 s after the upload and verified 14.6 s after the fix. "
        "Not shown: any field measurement on a mobile network, delivery of a Telegram or e-mail notification, and the ESP32 firmware on a board. One defect was found and left in place: a freshly verified zone can re-complain from stale readings.")


def sec_conclusion_objectives(d):
    d.h2("Objectives Achieved")
    d.p("Of the six objectives of the batch documents, two are achieved as far as they could be tested (better-signal recommendation, and tracking a complaint from detection to resolution, the latter with one defect) and four are achieved in part. "
        "Data collection (objective 1) works with a phone and a simulator but not with real ESP32 hardware and cannot read RSSI or SINR from a browser. Machine-learning classification (objective 2) works on Irish drive-test data with rule-derived labels and not yet on Indian field data. "
        "Automatic complaint registration (objective 4) is complete inside the system but has no SMS gateway or operator interface, and notification delivery was not demonstrated. Offline-first operation (objective 6) is shown for the phone. "
        "Chapter 8 gives the evidence for each objective.")


def sec_conclusion_findings(d):
    d.h2("Key Findings")
    ep = ERR["error_rate_by_profile"]
    d.numbered([
        "**The learned classifier earns its place only where metrics are missing.** With every metric present the labels follow from the ranges and all methods score 1.000. Without SINR and CQI the MLP scores 0.861 on the test traces against 0.742 for the ranges; with the level alone it is on par with them.",
        f"**The headline score depends on the split.** 0.820 is the best of five re-splits; the mean is {SM['mean']:.3f} +/- {SM['std']:.3f}, the MLP wins in 3 of 5 splits and its mean advantage over the Random Forest (0.783 against 0.779) is smaller than the spread between splits.",
        f"**Devices that report one metric are the weak spot.** Level-only and RSSI-only devices have error rates of {pc(ep['level_only'])} and {pc(ep['rssi_only'])} on the test traces, and every one of the 756 Dead rows called Strong (4.9 % of Dead rows) comes from a partial-metric profile.",
        "**The confidence can be read as a probability.** Temperature scaling cut the expected calibration error from 0.034 to 0.008.",
        "**The speed-to-radio estimate is weak** (49.3 % per test, 3 points above a tuned threshold) and is shown only as supporting evidence; a phone browser cannot measure signal strength, only service quality.",
        "**The Gaussian Process helps, but little.** It beats inverse distance by about 0.5 dB on signal level and its uncertainty bands are slightly conservative; for download speed it is barely better (74.6 % against 74.4 % agreement).",
        "**The pipeline is fast and offline-safe**: 28 queued readings were uploaded with their original times, none lost or duplicated, a complaint was registered 0.6 s after the upload and verified 14.6 s after the fix, and a 200-reading batch takes about 75 ms on this PC.",
        "**The bad-share threshold is the setting that matters most**: 0.5 registers 15 complaints on the replayed data and 0.9 registers 2, with no ground truth to say which is right.",
        "**Testing found a real defect**: the detection window is not cleared after a verified fix, so a second complaint was registered five seconds after the first was verified.",
    ])


def sec_conclusion_applications(d):
    d.h2("Practical Applications")
    d.p("In its present form SignalScout is a working prototype and a teaching platform for crowd-sourced network monitoring; it should not be used to file real complaints before a field trial. With field data from the target region, a native phone app for radio metrics, "
        "working notification channels and an interface to an operator or regulator, the same structure could support four uses: a municipal or institutional monitor of dead spots (campus, bus stand, health centre) with a desk that tracks fixes; "
        "an evidence pack for a complaint to an operator, with readings, times, positions and the nearest measured strong spot; a map that shows where service fails by time of day; and a hint for a person in a weak spot of where to walk to find better signal, even with no connection.")


def sec_conclusion_limits(d):
    d.h2("Known Limitations")
    d.bullets([
        "No field trial: all phone evidence is one emulated session on the same PC as the server; speeds and round trips are loopback values.",
        "Training data are Irish drive tests and the labels are rule-derived; the models are unvalidated on Indian data, and the field-validation tab needs at least 30 measured 10 m cells that the installation does not have.",
        "A phone browser cannot read RSSI or SINR; phone readings measure service quality, which also reflects load and the Wi-Fi or mobile choice. The speed-to-radio estimate is weak (49.3 %).",
        f"Dead predicted as Strong in 4.9 % of Dead test rows; level-only and RSSI-only devices score 0.667 and 0.624 macro-F1 on average over five splits; the headline 0.820 is the best of five splits.",
        "The stale-window re-complaint after a verified fix is not fixed. Notification delivery (Telegram, Gmail) was not demonstrated; no SMS gateway or operator interface exists.",
        "The ESP32 firmware was compiled but never run on hardware; the batch documents mention MQTT, Spring Boot, PostgreSQL and a Raspberry Pi, none of which was built.",
        "SQLite, one writer; no load or concurrency test; latencies are loopback values. Whether a registered complaint is a true dead zone has no ground truth.",
        "`.env` is tracked in this repository's history and must be rotated before any real deployment; the web build, accessibility and firmware checks were quoted from earlier runs, not repeated.",
    ])


def sec_future_improvements(d):
    d.h2("Improvements")
    d.bullets([
        "**Fix the stale window.** Store the time of the last verification or dismissal on the zone state and let `evaluate()` count only readings newer than it, then add a regression test that resolves, verifies and checks that no complaint opens within the window. Chapter 7 shows exactly where the scenario fails.",
        "**Run a field trial.** Measure with real phones on real mobile networks (walking and driving routes, several operators), compare the service-quality class with a modem's radio metrics where available, and fill the Field-validation tab, which needs 30 measured cells.",
        "**Reduce the costly error.** Dead predicted Strong is 4.9 % of Dead rows and arises only on devices with fewer metrics. Try a cost-sensitive loss or a lower decision threshold on Dead, measure the trade against Strong-called-Dead (0.3 %), and report it with several seeds.",
        "**Make the evaluation firmer.** Repeat the five-split study with more splits and a paired test between the MLP and the Random Forest, and report intervals, so that the choice of model rests on more than a 0.004 difference.",
        "**Replace or drop the speed estimate.** It is 3 points above a threshold; add latency and jitter features, test it on real phone data, or remove it from the interface.",
        "**Tune the detection rules against labelled complaints.** The bad-share threshold changes the count from 15 to 2; collect engineer verdicts (true or false complaint) and choose the threshold, possibly per operator, from them.",
        "**Show that notifications arrive.** Find why the Gmail connection is closed, link the Telegram bot to a chat, measure delivery time and failure, and add a test that fails if the queue stops draining.",
    ])


def sec_future_features(d):
    d.h2("Additional Features")
    d.bullets([
        "A native Android app that reads RSRP, RSRQ, SINR and the serving cell through the telephony API, which moves phones from the service-quality profile to the full-metric profile where the classifier is exact.",
        "An outgoing adapter that posts a complaint to an operator's ticketing interface or sends it by SMS, the two routes the batch documents name; the complaint text and evidence export already exist.",
        "ESP32 nodes with a cellular modem (the firmware has an optional AT command path) running on battery, with a power-cut test of the LittleFS buffer.",
        "Push messages to the person who reported a problem when the complaint is resolved or reopened, and a public status page per area.",
        "Active measurement: use the Gaussian Process variance to ask volunteers to measure where the map is least certain.",
        "Interface in Telugu and Hindi, and a data-saver default for pre-paid users.",
    ])


def sec_future_deploy(d):
    d.h2("Scalability and Deployment")
    d.p("A real deployment needs a hosted service with a fixed HTTPS domain in place of the quick tunnel, PostgreSQL in place of SQLite with the zone engine moved to a background worker, a worker for the notification queue, rate limiting on sign-in and upload, secrets kept outside the repository "
        "(`.env` is tracked in this repository and must be rotated) and backups. The first measurements to take are the ones missing here: a load test with many phones uploading at once (the upload of 200 readings takes about 75 ms on this PC, but only for one client), "
        "the size of the zone and readings tables after months of data, the cost of the map's zone call (259 ms median for about 95 zones, which would grow with the number of zones), and the data and battery cost of continuous measuring on a phone. "
        "A continuous-integration run of the 61 tests, the web build and the firmware compile would keep these checks repeatable.")


def sec_future_research(d):
    d.h2("Further Research")
    d.bullets([
        "Domain shift: how much accuracy a classifier trained on Irish traces loses on Indian traces, and whether a few hundred local readings are enough to recover it.",
        "Label noise: replace rule-derived labels by call-quality ground truth (drop rate, mean opinion score, user ratings such as the regulator's MyCall app " + f"{ref('R35')}" + ") and ask whether the signal ranges predict what users experience.",
        "What a phone can know without radio metrics: how well latency, loss, speed and their time pattern predict radio class, and whether the weak 49.3 % result is a limit of the speed signal or of the model.",
        "Sparse or non-stationary Gaussian Processes for citywide prediction, and whether a spatial model that includes time of day and operator predicts better than the stationary kernel used here.",
        "Complaint correctness: the share of automatic complaints that a field engineer confirms, and how the confirmation rate changes with the bad-share threshold.",
        "Privacy of crowd-sourced location: consent, differential privacy for exported field samples (the current export rounds positions and times and uses pseudonyms), and what a complaint reveals about a person.",
    ])


def sec_references(d, heading=True):
    if heading:
        d.h2("References")
    for i, ref_text in enumerate(REFERENCES, 1):
        p = d.p(f"[{i}]\t{ref_text}", align="left", size=11, line=1.2, space_after=4)
        p.paragraph_format.left_indent = Inches(0.45)
        p.paragraph_format.first_line_indent = Inches(-0.45)
    d.p(f"All {len(REFERENCES)} entries were checked against `docs/LITERATURE_NOTES.md`; [1] was read in full. Entries {_num(PARTLY)} were only partly verified (bibliographic fields confirmed, but not every field such as page range, volume, DOI, subtitle or reporting range), "
        f"and entry {_num(NOT_VERIFIED)} (the Patna dataset's author, size and licence on its Kaggle page) could not be confirmed. For entries {_num(ABSTRACT_ONLY)} only the metadata and a paraphrased abstract were seen, not the full text, so no result from them is relied on except where the text says it was taken from a summary. "
        "Web entries were accessed on 31 October 2026.", italic=True, size=10.5)


def appendix_a(d):
    d.p("The listings are extracted from the source files when this report is built, so they match the code that produced the results.")
    d.h2("Zone Engine: Detect, Register and Verify")
    d.code(_grab("backend/app/services/zone_engine.py", "def evaluate", 14) + "\n    ...\n" + _grab("backend/app/services/zone_engine.py", 'if open_c.status == "detected":', 13),
           "evaluate() in backend/app/services/zone_engine.py: the window is taken back from the latest reading (the cause of the stale-window defect)")
    d.code(_grab("backend/app/services/zone_engine.py", "def verify", 19), "verify() in backend/app/services/zone_engine.py: automatic verification after the engineer resolves")
    d.h2("Phone Service-Quality Rules")
    d.code(_grab("backend/app/ml/service_quality.py", "def classify_probe", 12) + "\n    ...\n" + _grab("backend/app/ml/service_quality.py", "if rtt_ms is not None:", 16),
           "classify_probe() in backend/app/ml/service_quality.py (trimmed)")
    if getattr(d, "report", False):
        d.p("The listings of temperature scaling (`backend/app/ml/calibration.py`), the idempotent ingest (`backend/app/services/ingest.py`), the zone-classifier training script, the Gaussian Process suggestion and the notification queue are in the code folders `ml/`, `backend/app/ml/` and `backend/app/services/` and are not repeated here.")
        return
    d.h2("Temperature Scaling")
    d.code(_grab("backend/app/ml/calibration.py", "def apply_temperature", 7) + "\n\n" + _grab("backend/app/ml/calibration.py", "def fit_temperature", 9),
           "apply_temperature() and fit_temperature() in backend/app/ml/calibration.py")
    d.h2("Idempotent Ingest")
    d.code(_grab("backend/app/services/ingest.py", "def ingest(", 28), "Start of ingest() in backend/app/services/ingest.py: duplicates and rejected readings")
    d.h2("Notification Queue")
    d.code(_grab("backend/app/services/notifier.py", "def send_pending", 27), "send_pending() in backend/app/services/notifier.py")


def appendix_b(d):
    d.h2("Installation Guide")
    d.p("SignalScout runs on one Windows 10 or 11 PC with Python 3.11 and Node.js (LTS, 20.19 or newer). About 3 GB of disk space and an internet connection for the first set-up (about 500 MB of packages) are needed. The steps are those of `docs/03_HOW_TO_RUN.md`; the ports 8202 and 5202 are fixed.")
    d.numbered([
        "Put the `8.ProjectCode` folder outside cloud-synced folders and double-click **`setup.bat`**. It finds Python and Node, creates `venv` and installs `backend\\requirements.txt`, creates `.env` from `.env.example` with a random `JWT_SECRET`, checks the datasets in `data\\raw`, downloads `cloudflared.exe` into `tools`, installs and builds the web app, and trains the models only if `models\\` is empty (about 6 minutes). It can be run again safely.",
        "Optionally add Telegram and e-mail details to `.env` (see `docs/08_CONFIGURATION.md`) and check them with `venv\\Scripts\\python scripts\\check_env.py`.",
        "Double-click **`run.bat`**. One window starts the API (port 8202), the dashboard (5202), the tunnel and three simulated ESP32 nodes and prints the addresses. Options: `--no-tunnel`, `--no-simulator`, `--no-build`, `--no-browser`; `run.bat --stop` stops everything.",
        "Open http://localhost:5202 and sign in as `user@`, `engineer@` or `admin@signalscout.demo` (the demo password is in the guide and cannot be changed). The map, analytics and desk already show the replayed sample data. As administrator choose **Settings, Demo thresholds** to see a complaint registered after about two minutes.",
        "Connect a phone: **Connect a phone** shows a QR code. On an Android phone turn location on and Wi-Fi off, scan the code, open the link in Chrome, sign in, allow location and tap **Register and continue**, then **Start measuring** and keep the screen on. The link changes at every start.",
        "ESP32 node (optional): **Devices, Add ESP32 node**, copy the key, follow `firmware/esp32_node/README.md` and set `API_BASE` to the address shown under Connect a phone. Without hardware the built-in simulator provides the nodes.",
        "Reset and retrain: delete `data\\app.db` (and its `-wal` and `-shm` files) to start empty; `venv\\Scripts\\python ml\\train_all.py` retrains the models (about 6 minutes); `venv\\Scripts\\python -m pytest` runs the 61 tests.",
        "Reproduce this report's measurements: `scripts\\docs\\extra_experiments.py` (the seed, threshold, error and latency studies, `latency` needs the app running), `scripts\\docs\\demo_scenario.py` and `capture_screens.py` (the scenario and the screens), and `scripts\\docs\\make_charts.py` (the charts).",
    ])
    d.h2("User Guide")
    d.table([["Task", "How"],
             ["Create an account", "Register on the landing page; new accounts are field users, and an administrator can promote them"],
             ["See where service fails", "Coverage map: hexagons are coloured Strong, Weak or Dead per operator; filters for operator, period, time of day, source and Wi-Fi; click a zone for its readings, **Better signal** and **Report**"],
             ["Measure with a phone", "Probe, **Start measuring**; tabs Live, Better signal, Readings, Sync and Settings; with no connection readings are kept and uploaded automatically with their original times"],
             ["Find better signal", "In a Weak or Dead spot the Live tab shows a green card with the distance and direction; **Better signal** tab gives the arrow, the predicted value and the chance that it is strong"],
             ["Report a problem", "My complaints, **Report a problem**: place, operator and a description; it is registered at once with the zone's evidence"],
             ["Work a complaint (engineer)", "Operator desk, open a complaint, **Acknowledge**, **Start work**, **Mark resolved** with a note; the system verifies the fix from new readings or reopens it"],
             ["Export evidence", "Complaint page: evidence as JSON, readings as CSV, or print to PDF"],
             ["Change the rules (administrator)", "Settings: readings needed, window, bad share, persistence, verification and reopen shares, presets Demo and Standard; Notifications, Sample data"],
             ["Manage users and devices", "Users: roles and disable; Devices: add or rename a node, replace its key, see its sync history"]],
            "User guide", widths=[0.26, 0.74], font=9.5)
    d.p("SignalScout is a prototype: it has not been trialled in the field, notification delivery and the ESP32 firmware on hardware were not demonstrated, and complaints are registered only in its own database.")


def appendix_c(d):
    d.p("Additional captures of the running application (31 October 2026): desktop screens at 1440 by 900 pixels and phone screens at phone size, side by side.")
    extra_block(d)
