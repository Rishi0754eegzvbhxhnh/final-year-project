"""Chapter 8 content: output screens, measured results, comparison with the base paper, failure analysis, objectives (SignalScout).

Every figure is read from experiments/*/metrics.json and experiments/study/*.json (through doc_common) or from docs/REPORT_FACTS.md.
"""
from __future__ import annotations

from doc_common import CHARTS, CLASSIFIER_RUN, GP_RUN, RADIO_RUN, REF_IDS, SHOTS, exp, study

C = exp(CLASSIFIER_RUN)
R = exp(RADIO_RUN)
G = exp(GP_RUN)
SEEDS = study("seed_study.json")
ERR = study("error_analysis.json")
THR = study("threshold_study.json")
LAT = study("api_latency.json")["runs"]
CV = C["cross_validation"]["results"]
TEST = C["test"]
OVR = C["test_overall_chosen"]
PROFILES = [("full", "All metrics"), ("no_sinr_cqi", "No SINR / CQI"), ("level_only", "Level only"), ("rssi_only", "RSSI only")]
METHODS = ["Random Forest", "XGBoost", "PyTorch MLP", "Ranges on reported metrics", "Tuned single threshold"]


def pc(x, n=1):
    return f"{x * 100:.{n}f} %"


def ref(rid):
    return f"[{REF_IDS.index(rid) + 1}]"


def fig(d, name, caption, width=4.6):
    p = CHARTS / name
    if p.exists():
        d.figure(p, caption, width=width)
    else:
        print("MISSING FIGURE", p)


# --------------------------------------------------------------------------------------------------------- output screens
# (file, short caption, what it shows)
SCREENS = [
    ("01_landing.png", "Landing page", "The public home page. It explains the product in a few steps and shows live counters from this installation (readings, zones, complaints and the classifier's test accuracy) through `GET /api/public/stats`, which returns aggregates only. **Get started** creates an account and **Try a demo account** goes to sign-in."),
    ("02_login.png", "Sign-in", "The sign-in form. Three buttons fill in the demo accounts of the three roles (field user, engineer, administrator); all three share one demo password and demo passwords cannot be changed. The role decides which menu entries appear after sign-in."),
    ("03_dashboard.png", "Administrator dashboard", "Four tiles: 93 zones monitored from 16,006 readings, 46 weak or dead zones (50 %, 6 of them dead), 13 open complaints (9 waiting for action) and a median time to resolve of 1 minute from one verified fix. The 30-day chart has a bar only for the last day. The open-complaint list includes SS-2026-000044, the second complaint raised by the stale detection window (39 readings, 72 % weak), registered 53 seconds before the capture."),
    ("04_coverage_map_field_area.png", "Coverage map of the emulated phone session", "The map zoomed to the area of the emulated phone session near 17.38, 78.49 on OpenStreetMap tiles: Strong hexagons in green, the Dead hexagon in red where the phone lost its connection, and the pin of the open complaint. The Layers panel switches zones, problem heat, recent readings, sensor nodes, open complaints and the predicted coverage grid; the legend counts readings by class (Strong 7,654, Weak 6,465, Dead 1,884 for the filters in force)."),
    ("05_coverage_map_sample_city.png", "Coverage map of the replayed drive-test data", "The same map for the area of the replayed public drive-test data, 65 zones, tagged Sample in the product. The project calls this set the Cork traces; the publishers' pages name only Ireland, so the city is not independently confirmed. These zones are the basis of the sample complaints and of the detection-rule study."),
    ("06_map_zone_details.png", "Zone details", "The panel opened by clicking the Dead hexagon: 46 readings, 39 % Strong and 61 % Dead, the operator, the last reading and two buttons: **Better signal** (draws a line to the nearest predicted strong spot) and **Report** (opens the complaint form for this place)."),
    ("07_analytics.png", "Analytics", "The analytics page with its filters (operator, period, sample data): summary tiles, the daily share of Strong, Weak and Dead readings and the complaints registered and resolved per day."),
    ("07b_analytics_lower.png", "Analytics, lower part", "The weekday-by-hour grid of the share of weak or dead readings, the worst areas (zones with at least 15 readings), the operator comparison and the complaint funnel with the median time between stages."),
    ("08_model_performance.png", "Model performance", "The page that publishes the measured quality of the three models, here the zone-classifier tab: the chosen model (PyTorch MLP), test accuracy, macro-F1 and calibration error, and the cross-validation and test tables against the four baselines for each device profile."),
    ("08b_model_performance_1.png", "Model performance: baselines and confusion matrices", "The end of the test table (ranges on reported metrics, tuned single threshold) with the note that with every metric present the labels follow from the ranges, so every method reaches 1.00 by construction; the cross-validated macro-F1 bars; and the four confusion matrices of the MLP, one per device profile (macro-F1 1.000, 0.861, 0.726 and 0.691)."),
    ("08c_model_performance_2.png", "Model performance: calibration, importance, training", "The confidence-calibration plot before and after temperature scaling, the permutation importance of the features, the held-out macro-F1 by device profile and the training loss and validation macro-F1 over the ten epochs before early stopping."),
    ("08d_model_performance_3.png", "Model performance: labels and data", "The labelling ranges used to make the training labels (LTE / NR: RSRP -100 and -115 dBm, RSRQ -15 dB, SINR 5 and -3 dB; 3G: RSCP -95 and -105 dBm, Ec/No -14 dB; 2G: RSSI -85 and -100 dBm), the dataset and split description, and the Patna consistency note, which states that it is not a measure of accuracy."),
    ("09_connect_phone.png", "Connect a phone", "The page that makes a phone connect: a QR code with the HTTPS link of the Cloudflare quick tunnel (browsers allow GPS only on HTTPS pages; the link changes every time the service starts), a checklist (location on, mobile data instead of Wi-Fi, screen on) and the PC's local-network addresses for ESP32 nodes."),
    ("10_devices.png", "Devices", "The list of phones and sensor nodes with online state, last-seen time, reading count and key prefix, and the **Add ESP32 node** form. A device key is shown once and can be replaced, after which the old one stops working. The nodes listed are the simulated ones; no ESP32 hardware was attached."),
    ("11_complaints_list.png", "My complaints", "The complaint list with the Open, Closed and All tabs and the **Report a problem** button. A field user sees complaints from zones where their own phone measured weak or dead service, plus their own reports."),
    ("12_operator_desk_all.png", "Operator desk: queue", "The desk of an engineer with the queues Needs action, In progress, Awaiting verification, Detected and Closed, a search box, operator filter and a switch to hide sample data. The counts update live."),
    ("13_operator_desk.png", "Operator desk with the phone complaint", "The desk after the emulated phone's dead spot was uploaded: complaint SS-2026-000043 (Airtel, Dead) has appeared in the Needs action queue, with its severity, readings, share of weak or dead readings and age."),
    ("14_complaint_registered.png", "Complaint SS-2026-000043", "The complaint page. The stepper shows Detected at 05:50 PM and Registered at 05:52 PM local time (the detection time is the time of the first bad reading, so a batch uploaded after an offline spell is dated correctly). The generated text reads \"28 readings from 1 device(s) ... 28 Dead, 0 Weak, 0 Strong (100% Weak or Dead) ... Nearest predicted strong signal: about 529 m NE\". The evidence panel shows 100 % dead readings over 2 minutes, confidence 100 % and the map of the zone with the nearest strong spot."),
    ("15_complaint_resolve_dialog.png", "Mark as resolved", "The engineer's dialog for **Mark resolved**, with the note \"Antenna tilt corrected on sector 2 (demonstration entry)\". The note is part of the complaint history; the entry was typed for the demonstration, not by a real field engineer."),
    ("16_complaint_resolved_waiting.png", "Resolved, waiting for verification", "The complaint after the engineer's action: status Resolved and the automatic verification panel waiting for new readings (three are needed with the demo thresholds)."),
    ("17_complaint_verified.png", "Verified", "The complaint verified by the system: three of three new readings Strong, the stepper complete from Detected to Verified, and the history listing every transition with its time and actor."),
    ("17b_complaint_verified_full.png", "Verified complaint, full page", "The whole complaint page: complaint text, evidence, readings-over-time chart, map, the automatic verification result, the export buttons (evidence as JSON, readings as CSV, print to PDF) and the history from the first detection to the verification."),
    ("18_settings.png", "Settings", "The administrator's settings: the zone and complaint rules (readings needed, window, bad share, persistence, verification readings, reopen share, timeout) with their allowed ranges and the Demo and Standard presets, the notification channels and the sample-data switch. The recent-notifications list shows the e-mail rows still pending after failed attempts."),
    ("19_users.png", "Users", "The administrator's user list with role, status and creation date. A role can be changed and an account disabled; an administrator cannot demote or disable themselves."),
    ("20_probe_register.png", "Probe: register", "First step of the field probe on the phone: the signed-in user allows location and taps **Register and continue**, which gives the phone its own device key."),
    ("21_probe_live_strong.png", "Probe: Live, Strong", "The Live tab with good service: the meter reads Strong (provisional on the phone, then confirmed by the server with a confidence), with the operator (Airtel) and chips for connection, GPS accuracy and readings waiting. Latency and speed tiles show loopback values (1 to 4 ms, 800 to 1,600 Mbps) because the server was on the same PC."),
    ("22_probe_live_dead.png", "Probe: Live, Dead", "The phone offline in the dead spot: the meter reads Dead (provisional, syncing), the green card says **Better signal 81 m NE** (found from the phone's own saved strong spots, with no connection), the chips show Offline and **28 waiting to sync**. The 81 m on the phone and the 529 m in the complaint differ; the reason was not investigated."),
    ("23_probe_live_after_fix.png", "Probe: Live after the fix", "The Live tab after the connection came back and the engineer's fix: Strong with 100 % confidence, Online and All synced, latency 4 ms and download 1,600 Mbps (loopback values). Readings taken now are the ones that verified the complaint."),
    ("24_probe_readings.png", "Probe: Readings", "The Readings tab: the log of readings measured on this phone with class, time and whether each has been uploaded."),
    ("25_probe_better_signal.png", "Probe: Better signal", "The Better-signal tab: an arrow and distance to the nearest spot predicted strong for the phone's operator, the predicted value and the chance that it is strong, and a link to walking directions. Strong spots around the user are saved for offline use every 30 minutes or after moving 1 km."),
    ("26_probe_sync_queue.png", "Probe: Sync queue", "The Sync tab while offline: the readings waiting on the phone (28 in the demonstration) are kept in IndexedDB and listed with the last upload. They are uploaded automatically, with their original times, when the connection returns."),
    ("27_probe_settings.png", "Probe: Settings", "The Settings tab: mobile operator (detected automatically), reading interval (set to 5 seconds for the demonstration), speed-test interval, Data saver, and the buttons to unregister the phone, sign out and open the dashboard."),
    ("28_probe_sync_done.png", "Probe: sync done", "The Sync tab after the connection returned: 0 readings waiting, 49 uploaded and kept on the phone, the last upload accepted 1 reading with 0 duplicates and 0 rejected, and the list of uploads received by SignalScout."),
    ("29_api_docs.png", "API documentation", "The interactive Swagger UI generated by FastAPI at port 8202 under /docs, listing the 62 routes of the 12 routers with their request and response schemas, and an Authorize button for the demo accounts."),
    ("30_dashboard_field_user.png", "Field-user dashboard", "The dashboard of the field-user account: the same layout with tiles for the user's own readings and only the menu entries allowed to that role (no Operator desk, Settings or Users)."),
]
MAIN_FILES = ["03_dashboard.png", "04_coverage_map_field_area.png", "06_map_zone_details.png", "13_operator_desk.png",
              "14_complaint_registered.png", "17_complaint_verified.png", "21_probe_live_strong.png", "22_probe_live_dead.png", "23_probe_live_after_fix.png",
              "26_probe_sync_queue.png", "28_probe_sync_done.png"]
KEY_SINGLE = {"04_coverage_map_field_area.png", "14_complaint_registered.png"}
_BY_FILE = {s[0]: s for s in SCREENS}
MAIN = [_BY_FILE[f] for f in MAIN_FILES]
EXTRA = [s for s in SCREENS if s[0] not in MAIN_FILES]
assert len({s[0] for s in SCREENS}) == 35 and all((SHOTS / s[0]).exists() for s in SCREENS), "screenshot list does not match docs/screenshots"


def _kind(f):
    return "phone" if "_probe_" in f else ("tall" if f.startswith("17b") else "desk")


def _short(d, text):
    if getattr(d, "report", False):
        cut = text.find(". ", 110)
        return text[:cut + 1] if cut > 0 else text
    return text


def _emit(d, buf, full):
    """One row of screenshots (2 desktop or up to 3 phone screens side by side) followed by one paragraph per screen."""
    if not buf:
        return
    kind = _kind(buf[0][0])
    if len(buf) == 1 and kind == "desk":
        f, cap, text = buf[0]
        d.figure(SHOTS / f, cap, width=4.0)
    elif len(buf) == 1 and kind == "tall":
        f, cap, text = buf[0]
        d.figure(SHOTS / f, cap, width=3.0, max_h=3.6)
    elif len(buf) == 1:
        f, cap, text = buf[0]
        d.figure(SHOTS / f, cap, width=1.6, max_h=3.3)
    elif kind == "phone":
        d.figure_pair([(SHOTS / f, cap) for f, cap, _t in buf], width=1.8, max_h=2.9)
    else:
        d.figure_pair([(SHOTS / f, cap) for f, cap, _t in buf], width=3.0, max_h=2.0)
    for f, cap, text in buf:
        d.p(f"**{cap}.** {text if full else _short(d, text)}", size=10.5, line=1.25)
    buf.clear()


def _flow(d, items, full, single=()):
    buf = []
    for it in items:
        k = _kind(it[0])
        limit = 3 if k == "phone" else 2
        if buf and (_kind(buf[0][0]) != k or len(buf) >= limit or it[0] in single or k == "tall"):
            _emit(d, buf, full)
        buf.append(it)
        if it[0] in single or k == "tall":
            _emit(d, buf, full)
    _emit(d, buf, full)


def sec_screens(d, all_screens=False):
    d.h2("Output Screens")
    d.p("Every screen is a real capture of SignalScout running on 31 October 2026 with real data in it: the replayed public drive-test data (tagged Sample), three simulated ESP32 nodes, and one emulated phone session that was driven by a script "
        "(`scripts/docs/demo_scenario.py` and `capture_screens.py`, Playwright with Chrome). The phone is an emulated Android Chrome session on the same PC as the server, so its positions are scripted, its speed and round-trip values are loopback values "
        "and nothing was measured on a mobile network. Desktop screens are 1440 by 900 pixels; phone screens were captured at 390 by 844 with a scale factor of 2 and are shown side by side at phone size. "
        "In the product the three colours always come with the words Strong, Weak and Dead.")
    _flow(d, MAIN, full=False, single=KEY_SINGLE)
    if all_screens:
        d.h3("Additional screens")
        extra_block(d)
    elif getattr(d, "report", False):
        d.p("The remaining 24 captures (landing page, analytics, model-performance pages, devices, desk queue, settings, users, the other phone tabs and the API documentation) are in Appendix C.", size=10.5)


def extra_block(d):
    """The screens not shown in the body of the full report (chapter 8), side by side, one paragraph each (shortened inside the full report)."""
    report = getattr(d, "report", False)
    skip = {"02_login.png", "07b_analytics_lower.png", "08b_model_performance_1.png", "08c_model_performance_2.png", "08d_model_performance_3.png",
            "12_operator_desk_all.png", "17b_complaint_verified_full.png", "28_probe_sync_done.png", "30_dashboard_field_user.png"} if report else set()
    _flow(d, [s for s in EXTRA if s[0] not in skip], full=not report)


# --------------------------------------------------------------------------------------------------------- engine results
def sec_engine_results(d):
    d.h2("Model Performance")
    d.p("SignalScout contains three trained models and one rule set. The **zone classifier** (a PyTorch multilayer perceptron, MLP) labels a radio reading Strong, Weak or Dead. The **radio-condition estimate** (XGBoost) guesses the same label from phone speed tests. "
        "The **better-signal predictor** (a Gaussian Process, GP) interpolates signal level and speed in space. Phone readings themselves are classified by transparent rules on round trip, loss and speed, which have no ground truth and therefore no accuracy "
        "(Chapter 6). All numbers below were produced on this PC (Intel Core i5-12500, 6 cores, 15.7 GB, CPU only) from `experiments/*/metrics.json` and `experiments/study/*.json`. "
        "**The labels are derived by rules from the same metrics, the training data are Irish drive tests, and no field data were available**; those three facts frame every result.")

    d.h3("Zone Classifier")
    d.p(f"The 135 traces were split by trace file, stratified by mobility: 95 for training, 20 for validation and 20 held out (81,859 rows: 36,863 Strong, 29,583 Weak, 15,413 Dead). "
        f"Five-fold cross-validation grouped by trace compares the MLP with Random Forest {ref('R11')} and XGBoost {ref('R12')} and with two baselines: the documented ranges applied to the metrics a device reports, and one tuned speed-style threshold on the main level. "
        "The model is trained on four device profiles made by blanking metrics: all metrics, no SINR or CQI, level only, and RSSI only.")
    rows = [["Method"] + [n for _, n in PROFILES] + ["Mean"]]
    for m in METHODS:
        rows.append([m + (" (chosen)" if m == "PyTorch MLP" else "")] + [f"{CV[m][p]['mean']:.3f} +/- {CV[m][p]['std']:.3f}" for p, _ in PROFILES] + [f"{CV[m]['mean_macro_f1']['mean']:.3f}"])
    d.table(rows, "Cross-validated macro-F1 (mean +/- std over 5 folds, grouped by trace)", widths=[0.26, 0.17, 0.17, 0.17, 0.17, 0.06], font=8.5, align=["l", "c", "c", "c", "c", "c"])
    fig(d, "01_cv_macro_f1_by_profile.png", "Cross-validated macro-F1 by method and device profile", width=4.8)
    rows = [["Method"] + [n for _, n in PROFILES] + ["Mean"]]
    for m in METHODS:
        rows.append([m + (" (chosen)" if m == "PyTorch MLP" else "")] + [f"{TEST[m][p]['macro_f1']:.3f}" for p, _ in PROFILES] + [f"{TEST[m]['mean_macro_f1']:.3f}"])
    d.table(rows, "Macro-F1 on the 20 held-out test traces (one evaluation)", widths=[0.31, 0.15, 0.15, 0.15, 0.15, 0.09], font=9, align=["l", "c", "c", "c", "c", "c"])
    d.p(f"\"All metrics\" scores 1.000 for every faithful method because the labels are a function of those metrics; it only shows that nothing is broken. The model earns its place where metrics are missing. "
        f"Without SINR and CQI the MLP reaches {TEST['PyTorch MLP']['no_sinr_cqi']['macro_f1']:.3f} on the test traces against {TEST['Ranges on reported metrics']['no_sinr_cqi']['macro_f1']:.3f} for the ranges. With the level only it is on par with the ranges "
        f"({TEST['PyTorch MLP']['level_only']['macro_f1']:.3f} against {TEST['Ranges on reported metrics']['level_only']['macro_f1']:.3f}); there is no more information to use. With RSSI only the ranges collapse ({TEST['Ranges on reported metrics']['rssi_only']['macro_f1']:.3f}) because the RSSI ranges "
        f"do not match LTE labels, and the learned models stay near {TEST['PyTorch MLP']['rssi_only']['macro_f1']:.3f}. **The three learned models are within the fold spread of each other** (mean cross-validated macro-F1 0.781, 0.784 and 0.786), "
        f"so the choice of the MLP rests on a margin the data cannot separate; it was kept because it gave the best mean. "
        f"Over all {OVR['n']:,} test rows and all four profiles the MLP has accuracy {pc(OVR['accuracy'])} and macro-F1 {OVR['macro_f1']:.3f}.")
    fig(d, "03_confusion_matrix.png", "Confusion matrix of the MLP on the held-out test traces (rows true, columns predicted)", width=3.9)
    pcl = OVR["per_class"]
    if not getattr(d, "report", False):
        fig(d, "04_per_class_prf.png", "Precision, recall and F1 per class", width=4.2)
    d.p(f"Strong has precision {pcl['Strong']['precision']:.3f} and recall {pcl['Strong']['recall']:.3f} (F1 {pcl['Strong']['f1']:.3f}); Weak {pcl['Weak']['precision']:.3f} and {pcl['Weak']['recall']:.3f} (F1 {pcl['Weak']['f1']:.3f}); "
        f"Dead {pcl['Dead']['precision']:.3f} and {pcl['Dead']['recall']:.3f} (F1 {pcl['Dead']['f1']:.3f}). Weak is the hardest class because it is the band between the other two.")

    d.h3("Calibration")
    d.p(f"A confidence is shown with every label, so it should mean what it says. Temperature scaling {ref('R15')} with T = {C['temperature']:.4f}, fitted on the validation traces and kept only because it lowered the error, reduces the expected calibration error (ECE) on the test traces "
        f"from {C['calibration']['ece_before']:.3f} to **{C['calibration']['ece_after']:.3f}**. The curve in the figure stays close to the diagonal; the 0.3 to 0.4 bin is the only visibly off bin and holds 718 of 81,859 rows. "
        "The stored metrics keep only the curve after scaling, so the figure shows that curve and states both ECE values.")
    fig(d, "05_calibration.png", "Reliability diagram after temperature scaling (ECE 0.034 before, 0.008 after)", width=3.6)

    d.h3("Consistency Check on the Patna Data, and Feature Importance")
    d.p(f"The Cellular Network Analysis set from Patna {ref('R33')} has 16,829 rows with only a signal level per reading. The classifier agrees with the documented ranges on **{pc(C['consistency_check_patna']['accuracy'], 0)}** of them (3G, 4G, 5G and LTE each 100 %). "
        "This is a consistency check on level-only input from another region and unseen network-type strings; because the labels come from the same ranges, it is **not** a measure of accuracy. "
        "(The record of the dataset's author, licence and size could not be verified; see the references.)")
    top = C["feature_importance"][:6]
    d.table([["Feature", "Drop in macro-F1 when shuffled"]] + [[t["feature"], f"{t['macro_f1_drop']:.3f}"] for t in top],
            "Permutation importance, six largest features", widths=[0.5, 0.5], font=9.5, align=["l", "c"])
    d.p("`band_worst`, the worst range band over the metrics present, dominates (0.283), which is expected from labels that follow the worst metric. The model does not need all 24 features: after the six above the drops are small.")

    d.h3("Where the Classifier Is Wrong")
    ep = ERR["error_rate_by_profile"]
    em = ERR["error_rate_by_mobility"]
    fam = ERR["error_rate_by_family"]
    d.p(f"On the 81,859 test rows, {pc(ep['no_sinr_cqi'])} of the \"no SINR / CQI\" rows, {pc(ep['level_only'])} of the level-only rows and {pc(ep['rssi_only'])} of the RSSI-only rows are wrong; the all-metrics rows have no errors. "
        f"By mode of travel the error rate is {pc(em['train'])} on trains and {pc(em['static'])} when static, but {pc(em['car'])} in cars, {pc(em['bus'])} on buses and {pc(em['pedestrian'])} for pedestrians. By technology, {pc(fam['lte_nr']['rate'])} of the {fam['lte_nr']['rows']:,} LTE / NR rows are wrong "
        f"against {pc(fam['3g']['rate'], 2)} of the {fam['3g']['rows']:,} 3G rows. Of the {ERR['errors_adjacent_classes'] + ERR['errors_strong_vs_dead']:,} errors, {ERR['errors_adjacent_classes']:,} ({pc(ERR['share_adjacent'])}) are between neighbouring classes (Strong and Weak, or Weak and Dead). "
        f"The costly error for a complaint system, a Dead reading called Strong, happened {ERR['dead_predicted_as_strong']} times (**{pc(ERR['dead_predicted_as_strong'] / 15413)} of the Dead rows**); a Strong reading called Dead happened {ERR['strong_predicted_as_dead']} times (0.3 %).")
    if not getattr(d, "report", False):
        fig(d, "11_error_by_profile_and_mobility.png", "Error rate of the MLP by device profile and by mode of travel", width=4.8)

    d.h3("Robustness over Five Splits")
    s = SEEDS["seeds"]
    sm = SEEDS["summary"]
    rows = [["Split (seed)", "Test rows", "MLP", "Random Forest", "Ranges"]]
    for e in s:
        rows.append([str(e["seed"]) + (" (headline)" if e["seed"] == 42 else ""), f"{e['test_rows']:,}", f"{e['PyTorch MLP']['mean_macro_f1']:.3f}", f"{e['Random Forest']['mean_macro_f1']:.3f}", f"{e['Ranges on reported metrics']['mean_macro_f1']:.3f}"])
    rows.append(["**Mean +/- std**", "", f"**{sm['PyTorch MLP']['mean']:.3f} +/- {sm['PyTorch MLP']['std']:.3f}**", f"{sm['Random Forest']['mean']:.3f} +/- {sm['Random Forest']['std']:.3f}", f"{sm['Ranges on reported metrics']['mean']:.3f} +/- {sm['Ranges on reported metrics']['std']:.3f}"])
    d.table(rows, "Mean macro-F1 over the four device profiles, each on a different random split of the 135 traces (20 test traces each)", widths=[0.24, 0.16, 0.2, 0.22, 0.18], font=9, align=["l", "c", "c", "c", "c"])
    fig(d, "02_seed_study.png", "Mean macro-F1 of the zone classifier on five re-splits of the traces", width=4.6)
    d.p(f"Re-splitting the traces with seeds 42, 1, 2, 3 and 4 and refitting gives a mean of {sm['PyTorch MLP']['mean']:.3f} with a standard deviation of {sm['PyTorch MLP']['std']:.3f} (minimum {sm['PyTorch MLP']['min']:.3f}, maximum {sm['PyTorch MLP']['max']:.3f}). "
        f"**The headline split, seed 42, is the highest of the five ({sm['PyTorch MLP']['max']:.3f}; a re-fit gives 0.820 against 0.819 for the stored model); seed 4 gives 0.818 and the other three 0.742 to 0.788.** "
        f"The MLP beats the Random Forest in 3 of 5 splits and its mean advantage ({sm['PyTorch MLP']['mean']:.3f} against {sm['Random Forest']['mean']:.3f}) is far smaller than the spread between splits. Both learned models beat the ranges baseline in every split. "
        f"Per profile (MLP, mean over splits): no SINR / CQI {sm['PyTorch MLP']['per_profile_mean']['no_sinr_cqi']:.3f}, level only {sm['PyTorch MLP']['per_profile_mean']['level_only']:.3f}, RSSI only {sm['PyTorch MLP']['per_profile_mean']['rssi_only']:.3f}. "
        "Test sets differ in size (77,572 to 112,745 rows), so the splits also differ in mode-of-travel mix.")

    d.h3("Radio Condition Estimated from Phone Speed Tests")
    pt, pz, bl = R["test_per_speed_test"], R["test_per_zone"], R["baselines"]
    d.table([["Method", "Accuracy", "Macro-F1"],
             ["XGBoost, per speed test (1,200 tests)", pc(pt["accuracy"]), f"{pt['macro_f1']:.3f}"],
             ["XGBoost, per zone (52 zones with 3 or more tests, majority vote)", pc(pz["accuracy"]), f"{pz['macro_f1']:.3f}"],
             ["Tuned speed threshold (7.6 and 2.26 Mbps)", pc(bl["tuned_speed_threshold"]["accuracy"]), f"{bl['tuned_speed_threshold']['macro_f1']:.3f}"],
             ["Always the majority class (Strong)", pc(bl["always_majority"]["accuracy"]), f"{bl['always_majority']['macro_f1']:.3f}"]],
            "Radio-condition estimate on the 1,200 simulated speed tests of the 20 test traces", widths=[0.6, 0.2, 0.2], font=9.5, align=["l", "c", "c"])
    fig(d, "08_radio_estimate_baselines.png", "Radio-condition estimate against two baselines", width=4.2)
    d.p(f"The speed tests were simulated from the traces (a 5 s mean once a minute for three interleaved virtual devices). The estimate is **weak**: per test it is right {pc(pt['accuracy'])} of the time, only about 3 points above a tuned speed threshold and 3 points above always answering Strong; "
        f"the calibration error is {R['calibration']['ece']:.3f}; and bad-zone detection (zones with at least 70 % Weak or Dead tests) has an F1 of 0.45 at a prevalence of 25 %. A speed test mixes radio quality with network load, so it carries little information about signal strength. "
        "The product shows it only as supporting evidence, labelled as an estimate, and never lets it override the measured class.")

    d.h3("Better-Signal Predictor")
    sr = G["targets"]["rsrp"]["block_cv_summary"]
    sd_ = G["targets"]["log_dl"]["block_cv_summary"]
    rows = [["Method", "RSRP RMSE (dB)", "RSRP MAE (dB)", "Strong / not agreement", "Speed RMSE (log10 Mbps)"]]
    for m in ("Gaussian Process", "Inverse distance", "Nearest neighbours", "Local mean", "Area mean"):
        rows.append([("**" + m + "**") if m == "Gaussian Process" else m, f"{sr[m]['rmse']:.2f}", f"{sr[m]['mae']:.2f}", pc(sr[m]["strong_agreement"]), f"{sd_[m]['rmse']:.3f}"])
    d.table(rows, "Five-fold spatial block cross-validation, 200 m blocks, 812 evaluated points in 2 areas of Operator A", widths=[0.24, 0.17, 0.17, 0.2, 0.22], font=9, align=["l", "c", "c", "c", "c"])
    fig(d, "06_gp_rmse_comparison.png", "Held-out error of the Gaussian Process against four simpler predictors", width=4.8)
    cov = G["targets"]["rsrp"]["gp_interval_coverage"]
    d.p(f"Whole 200 m blocks of readings are held out at a time, which tests prediction in unseen places and is harder than predicting randomly held-out points (RMSE {G['targets']['rsrp']['random_holdout_gp_rmse']:.2f} dB for the same GP). The GP has the lowest signal-level error ({sr['Gaussian Process']['rmse']:.2f} dB) "
        f"against {sr['Inverse distance']['rmse']:.2f} dB for inverse-distance weighting, a gain of about 0.5 dB. Its 50 %, 68 %, 80 %, 90 % and 95 % bands hold {pc(cov['50%'])}, {pc(cov['68%'])}, {pc(cov['80%'])}, {pc(cov['90%'])} and {pc(cov['95%'])} of the held-out points: slightly conservative, never over-confident. "
        f"**For download speed the GP is barely better than inverse distance** (strong / not agreement {pc(sd_['Gaussian Process']['strong_agreement'])} against {pc(sd_['Inverse distance']['strong_agreement'])}). The learned length scales are 33 m and 341 m for signal level. "
        "The GP was fitted on one operator's data in two areas only, and training took 16.3 s in total.")
    if not getattr(d, "report", False):
        fig(d, "07_gp_interval_coverage.png", "Empirical coverage of the predictive intervals against their nominal level", width=3.9)


# --------------------------------------------------------------------------------------------------------- product results
def sec_product_results(d):
    d.h2("Complaint Lifecycle Run")
    d.p("The complaint lifecycle was run once, end to end, by the scripted scenario of 31 October 2026 with the **demo thresholds** (4 readings, 10-minute window, 2 minutes of persistence, 3 readings to verify). The table gives the times from the database (UTC). "
        "It is an emulated phone session and **not a field trial**; only the logic and the timing of the pipeline are demonstrated.")
    d.table([["Time (UTC)", "Event"],
             ["12:19:09", "First phone reading: Strong, Airtel (operator found from the request address), 100 % confidence; 18 readings online in the strong area"],
             ["12:20:39", "Connection switched off about 480 m south-west; the phone queues one Dead reading every 5 seconds (28 readings in about 2 min 15 s)"],
             ["12:22:58.93", "Connection back: one batch of 28 readings accepted (oldest reading time 12:20:39.9, 0 duplicates, 0 rejected)"],
             ["12:22:58.96", "Complaint SS-2026-000043 **detected**: 28 of 29 readings Weak or Dead within 10 minutes (0.03 s after the batch)"],
             ["12:22:59.52", "**Registered**: persistence judged on the readings' own times; evidence frozen with 28 readings, 100 % Dead, \"nearest measured strong spot is 529 m NE\" (0.6 s after the upload)"],
             ["12:23:24.7", "Engineer **acknowledged** the complaint"],
             ["12:23:27.8", "**In progress**"],
             ["12:23:31.1", "**Resolved**, note \"Antenna tilt corrected on sector 2 (demonstration entry)\""],
             ["12:23:45.7", "**Verified** automatically: 3 of 3 new readings Strong, 14.6 s after the resolve"],
             ["12:23:50", "**Second complaint, SS-2026-000044, detected and registered for the same zone** (see below)"]],
            "Timeline of the demonstration complaint", widths=[0.2, 0.8], font=9)
    d.p("Registration took 0.6 s after the upload, not two minutes, because the persistence rule is judged on the **reading times**, not on the clock: a phone that was offline for two minutes uploads readings that already span the persistence period. "
        "The phone browser reported no console errors. Five e-mail notification rows were queued and stayed **pending**: each was retried 3 to 4 times and failed with \"Connection unexpectedly closed\" (Gmail SMTP is configured); the Telegram bot is ready but was not linked to a chat, so no Telegram row was created. **Delivery to Telegram or Gmail was therefore not demonstrated.**")
    d.h3("Observed defect: the stale window")
    d.p("Five seconds after the fix was verified, the engine detected and registered a second complaint for the same zone. The 10-minute window still held the 28 pre-fix Dead readings next to 11 new Strong ones (28 of 40 = 70 % bad, the threshold), "
        "so `evaluate()` in `zone_engine.py` opened a new complaint. The window is not reset after a verified fix, so a freshly fixed zone can complain again from stale readings until they age out of the window (30 minutes at the standard settings). "
        "The administrator dashboard capture shows the second complaint 53 seconds after it was registered. **The defect was not fixed** in this documentation run. The remedy is to count only readings newer than the last verification when a zone has a verified complaint (Chapter 10).")
    d.h3("Database after the run")
    d.p("The database held 16,078 readings (15,601 sample, 408 from the simulated nodes, 69 from phones, 6 of them from an earlier test device), 95 zone states and 46 complaints: sample 6 registered, 28 dismissed and 4 detected; "
        "simulator 2 registered, 2 dismissed and 2 detected (SS-2026-000041 and 000042, from the \"Bus stand Wi-Fi\" and \"Health centre Wi-Fi\" nodes under the demo thresholds); phone 1 verified and 1 registered.")

    d.h3("Sensitivity of the Detection Rules")
    grid = THR["grid"]
    rows = [["Parameter varied (others standard)", "Value: complaints registered"]]
    STD = {"bad_share": 0.7, "persist_min": 15, "min_readings": 8, "window_min": 30}
    labels = {"bad_share": "Bad-share threshold", "persist_min": "Persistence (minutes)", "min_readings": "Minimum readings", "window_min": "Window (minutes)"}
    for par in ("bad_share", "persist_min", "min_readings", "window_min"):
        pts = [g for g in grid if g["param"] == par]
        rows.append([labels[par], "; ".join((f"**{g['value']:g} -> {g['registered']}**" if g["value"] == STD[par] else f"{g['value']:g} -> {g['registered']}") for g in pts)])
    d.table(rows, "Complaints registered by an offline replay of the zone rules on the 15,601 sample readings", widths=[0.34, 0.66], font=9)
    fig(d, "09_threshold_sensitivity.png", "Complaints registered as the bad-share threshold and the persistence time change", width=4.8)
    d.p("At the standard settings the replay registers 6 complaints, the same as the 6 registered sample complaints the live engine produced (the replay's dismissed and detected counts are not comparable: it restarts after each dismissal and has no 24-hour timeout). "
        "**The bad-share threshold is by far the most sensitive setting**: 0.5 gives 15 complaints and 0.9 gives 2. Persistence, window and minimum readings change the count by at most five. "
        "What was **not measured** is how many of these complaints are true dead zones, because no ground truth for complaints exists.")
    d.h3("Response Time")
    d.p(f"Response times are tabulated under Performance Testing. In short, a sign-in takes {LAT['POST /api/auth/login (bcrypt)']['median_ms']:.0f} ms (bcrypt), the map's zone call {LAT['GET /api/coverage/hex']['median_ms']:.0f} ms, a better-signal suggestion {LAT['GET /api/suggest (GP fit)']['median_ms']:.0f} ms, "
        f"and an upload of 200 readings {LAT['POST /api/ingest/readings x200']['median_ms']:.0f} ms, all over loopback with one client.")


# --------------------------------------------------------------------------------------------------------- comparison
def sec_comparison(d):
    d.h2("Comparison with the Base Paper")
    d.p(f"The base paper {ref('R6')} (Maghrabi, IEEE Access 2024) detects network intrusions in Internet-of-Things traffic with a Random Forest on the UNSW-NB15 data (257,673 records, 44 features, six classes kept: Normal, Generic, Exploits, Fuzzers, DoS and Reconnaissance). "
        "It uses min-max scaling, label encoding, a Pearson correlation filter at 0.98, random over- and under-sampling and an 80/20 split, and compares the Random Forest with decision tree, AdaBoost, Bernoulli naive Bayes, K-nearest neighbours and logistic regression. "
        "It reports accuracy 90.17 % without resampling and 98.83 % in the abstract (98.77 % in Section IV) with random oversampling. SignalScout adopts the same overall shape, an IoT data source, a feature pipeline and a learned classifier that is compared with other classifiers and baselines, "
        "and the same reporting of accuracy, precision, recall and F1. **The problem, the data, the classes and the evaluation differ, so the accuracies must not be ranked against each other.**")
    d.table([["Aspect", "Base paper [1]", "SignalScout"],
             ["Task", "Six-class intrusion detection on IoT network traffic", "Three-class signal-zone quality (Strong, Weak, Dead), plus complaint automation"],
             ["Data", "UNSW-NB15 (257,673 records, 44 features)", "Irish 4G drive tests (135 traces, 173,366 rows after cleaning); phone readings from an emulated session"],
             ["Labels", "Attack category supplied with the data", "Derived by documented signal ranges from the same metrics (rule-derived)"],
             ["Main model", "Random Forest", "PyTorch MLP chosen; Random Forest and XGBoost compared and within the fold spread"],
             ["Imbalance", "Random over- or under-sampling (oversampling before the split is not stated)", "Class-weighted loss; no resampling"],
             ["Evaluation", "Random 80/20 split", "Cross-validation grouped by trace, held-out traces, five re-splits"],
             ["Reported result", "Accuracy 90.17 % (no resampling), 98.83 % (oversampling)", "Test accuracy 83.5 %, macro-F1 0.827 on 81,859 rows; headline 0.820 is the best of five splits (mean 0.783)"],
             ["Beyond the model", "Not covered; real-time detection is listed as future work", "Complaint lifecycle, offline-first phone probe, automatic verification, better-signal suggestion"]],
            "SignalScout and the base paper, side by side (no ranking implied)", widths=[0.16, 0.42, 0.42], font=8.5)
    d.p(f"Closest topical work, from the literature notes, gives context rather than comparable numbers. Wong et al. {ref('R8')} study weak-spot detection from crowdsourced coverage data and report F1 scores of 0.01 to 0.22 on a synthetic set; "
        f"Jorgensen {ref('R7')} finds that a Gaussian Process reduces throughput error by about two thirds in a private 5G hall; Fauzi et al. {ref('R5')} find Gaussian-process regression the most accurate of several learners and recommend Random Forest; "
        f"Tarhuni et al. {ref('R2')} report 97 % accuracy for four coverage grades (taken from a web summary and to be re-checked before it is quoted). SignalScout's own gain of the GP over inverse distance (0.5 dB) is small by comparison, on different data and a different task. "
        "The traces themselves come from the dataset providers' paper " + ref("R10") + ".")


# --------------------------------------------------------------------------------------------------------- samples
def sec_samples(d):
    d.h2("Sample Inputs and Outputs")
    d.p("The first three exchanges are real responses from a running installation, copied from `docs/06_API_REFERENCE.md` (22 September 2026; long lists shortened, tokens masked). The last is the text generated for the demonstration complaint, as shown in the screenshot of 31 October 2026.")
    d.code('POST /api/ingest/readings        (header X-Device-Key: <phone key>)\n'
           '{"readings": [{"client_uuid": "docs-1790084035-0",\n'
           '   "ts": "2026-09-22T13:31:26.039860+00:00", "lat": 18.5207, "lon": 73.8563,\n'
           '   "accuracy_m": 9, "connection_type": "cellular", "effective_type": "4g",\n'
           '   "latency_ms": 62, "jitter_ms": 8, "packet_loss": 0,\n'
           '   "probes_sent": 3, "probes_ok": 3, "dl_mbps": 18.4, "ul_mbps": 6.1}]}\n'
           '200 {"received": 2, "accepted": 2, "duplicates": 0, "rejected": 0,\n'
           '      "operator": "Jio", "link": "cellular",\n'
           '      "results": [{"client_uuid": "docs-1790084035-0", "status": "accepted",\n'
           '        "zone_label": "Strong", "zone_confidence": 1.0, "label_method": "service-bands",\n'
           '        "radio_estimate": "Strong", "radio_estimate_conf": 0.487,\n'
           '        "reasons": ["Latency and speed within the Strong band"], "error": null}, ...]}',
           "A phone batch is accepted and each reading gets a class, a confidence and its reasons")
    d.code('GET /api/suggest?lat=51.8975&lon=-8.473\n'
           '200 {"found": true, "status": "already_strong",\n'
           '      "message": "You are already in a strong area (predicted -85 dBm).",\n'
           '      "target": "rsrp", "method": "gaussian-process", "distance_m": 0.0,\n'
           '      "predicted": -85.436, "predicted_sd": 6.503, "probability": 0.987,\n'
           '      "supporting_readings": 2481, "operator": "Operator A",\n'
           '      "model_version": "gp_20260922_164328"}',
           "The better-signal predictor answers with a prediction, its uncertainty and the model version")
    d.code('POST /api/complaints        (a person reports a problem; role: any signed-in user)\n'
           '{"lat": 18.484, "lon": 73.8566, "note": "Calls drop every evening near the bus stand"}\n'
           '201 {"id": 50, "ref_code": "SS-2026-000050", "h3_cell": "89608852a8fffff",\n'
           '      "status": "registered", "severity": "weak", "origin": "user", "source": "phone",\n'
           '      "readings": 0, "reopen_count": 0,\n'
           '      "summary": "Complaint SS-2026-000050: user report for Unknown in zone 89608852a8fffff.\n'
           '                  User note: Calls drop every evening near the bus stand",\n'
           '      "events": [{"kind": "status", "to_status": "detected", ...}, ...]}',
           "A user report is registered at once; with no readings in the zone the evidence is empty")
    d.code('Complaint SS-2026-000043: poor Airtel coverage in zone 8960a25b0afffff\n'
           '(around 17.38052, 78.48375). 28 readings from 1 device(s) between\n'
           '2026-10-31 12:20 and 2026-10-31 12:22 UTC: 28 Dead, 0 Weak, 0 Strong\n'
           '(100% Weak or Dead). Measured service: no connection in 100% of phone\n'
           'readings. Nearest predicted strong signal: about 529 m NE.',
           "The complaint text generated for the demonstration complaint (ready to paste into an e-mail or ticket)")


# --------------------------------------------------------------------------------------------------------- success and failure
def sec_success_failure(d):
    d.h2("Success and Failure Analysis")
    d.h3("Where It Works")
    d.bullets([
        "**The whole chain runs.** In the scripted scenario a phone reading became a classified, mapped, registered, worked and verified complaint in under five minutes of scenario time, with a registration 0.6 s after the upload of the queued readings and an automatic verification 14.6 s after the engineer's resolve.",
        "**Offline-first works on the phone.** 28 readings taken with no connection were kept, uploaded in one batch with their original times, and none was lost or duplicated; the phone showed a better-signal direction without a connection.",
        f"**With full information the labels are reproduced exactly**, and with partial information the MLP is clearly better than the ranges for devices without SINR and CQI (0.861 against 0.742 on the test traces) and keeps working on RSSI-only devices (0.691 against 0.184).",
        f"**The confidence can be trusted** to within 0.8 percentage points of calibration error (ECE {C['calibration']['ece_after']:.3f}), and the GP's uncertainty bands are slightly conservative.",
        f"**The service is quick on this machine**: 200 readings upload in {LAT['POST /api/ingest/readings x200']['median_ms']:.0f} ms, and all 61 tests pass in 16.04 s.",
    ])
    d.h3("Where It Fails or Is Weak")
    d.table([["Observation", "Cause", "Effect or handling"],
             ["A Dead reading is called Strong in 4.9 % of Dead test rows (756 of 15,413)", "All 756 come from the three profiles that hide metrics (99 no SINR / CQI, 316 level only, 341 RSSI only); none from the all-metrics profile", "A real dead zone can be missed; the zone rule needs at least 70 % bad readings in a window, so a few single mistakes do not decide a zone"],
             ["Level-only and RSSI-only devices: mean macro-F1 0.667 and 0.624 over five splits (error 25.3 % and 30.8 % on the test traces)", "One metric carries too little information", "No model change can fix it; the dashboard shows the device profile and the confidence"],
             ["A re-complaint appears five seconds after a verified fix", "The detection window is not reset after verification (stale window)", "Not fixed; remedy proposed in Chapter 10"],
             ["The speed-to-radio estimate is right 49.3 % of the time", "Download speed reflects network load as well as signal", "Shown only as supporting evidence"],
             ["Errors are larger when moving (pedestrian 25.2 %, bus 22.0 %, car 17.9 %) than on trains (1.1 %)", "Fast changes of position and signal within the 30 s window", "Accuracy numbers depend on the mix of mobility in the test traces"],
             ["The headline score of 0.820 is the best of five splits", "Only 20 test traces per split", "Report the mean 0.783 +/- 0.033; do not quote 0.820 alone"],
             ["The GP is barely better than inverse distance for download speed (74.6 % against 74.4 %)", "Speed depends on load and time, not only on place", "The suggestion uses the signal-level target where a radio level exists"],
             ["Telegram and e-mail delivery was not demonstrated; 5 e-mail rows stayed pending after 3 to 4 attempts", "Gmail SMTP attempts failed (\"Connection unexpectedly closed\"); the Telegram bot is not linked to a chat", "The queue retries every 15 s; delivery must be shown before deployment"],
             ["A phone browser cannot read RSSI or SINR", "Browser APIs do not expose them", "Phone readings are classified on round trip, loss and speed, which also reflect load and Wi-Fi; Wi-Fi readings are excluded from mobile coverage"],
             ["Rule sensitivity: 0.5 bad share gives 15 complaints, 0.9 gives 2", "The bad-share threshold sets the alarm level", "The default 0.7 is a judgement; no ground truth exists to tune it"]],
            "Failure and weakness analysis", widths=[0.36, 0.3, 0.34], font=8.5)


def sec_results_limits(d):
    d.h2("Limits of the Results")
    d.bullets([
        "**No field trial.** The phone evidence is one emulated session on one PC. Speeds and round trips are loopback values, no real mobile network was measured, and no complaint was sent to a real operator.",
        "**Foreign data, rule-derived labels.** The models were trained on Irish drive tests with labels made by documented ranges. They have not been validated on Indian field data, and the \"Field validation\" tab shows no result because fewer than 30 measured 10 m cells exist on this installation.",
        "**One headline split.** 0.820 is the highest of five splits; the mean is 0.783 +/- 0.033, and the MLP and the Random Forest cannot be told apart.",
        "**The Patna check is a consistency check**, not an accuracy measure.",
        "**Complaint correctness is unknown.** Whether a registered complaint is a true dead zone has no ground truth; the rule-sensitivity study counts complaints, not correct ones.",
        "**A known defect remains**: the stale-window re-complaint. Notification delivery by Telegram and e-mail was not demonstrated.",
        "**ESP32 hardware was not used.** The firmware was compiled (per docs/09_TESTING.md) but never run on a board; the Python simulator posts in the same format.",
        "**Single-machine scale.** SQLite, loopback timings, one client; no load or concurrency test.",
        "**No numeric ranking against the base paper** is possible (different task, data and evaluation).",
    ])


def sec_objectives(d):
    d.h2("Objectives Against Outcomes")
    d.p("The six objectives of the batch documents are listed with a status of achieved, partly achieved or not achieved, and the reason.")
    d.table([["Objective (batch file 6)", "Status", "Outcome and evidence"],
             ["1. Collect RSSI, SINR, latency and GPS continuously with ESP32 and smartphone APIs", "Partly achieved", "The phone probe collects round trip, jitter, loss, speed and GPS every 5 to 60 s; a browser cannot read RSSI or SINR, which exist only in the replayed drive-test data. The ESP32 firmware (Wi-Fi and BLE signal strength) compiles but was never run on hardware; a simulator stands in. No Raspberry Pi."],
             ["2. Classify signal zones as Strong, Weak or Dead using machine learning", "Partly achieved", "A PyTorch MLP classifies radio readings (test accuracy 83.5 %, macro-F1 0.827; mean 0.783 over five splits) but on Irish data with rule-derived labels, and phone readings are classified by rules, because the ML estimate from speed tests is weak (49.3 %)."],
             ["3. Recommend nearby locations with better signal", "Achieved, with a small model gain", "Gaussian Process predictor with 6.34 dB error on unseen 200 m blocks against 6.83 dB for inverse distance; works offline from the phone's saved strong spots (\"Better signal 81 m NE\"). Validated on one operator in two areas only."],
             ["4. Register complaints automatically for weak or dead zones via SMS gateway or REST API", "Partly achieved", "Complaints are detected and registered automatically in the system's own database (0.6 s after the upload in the scenario) and the desk is notified by Telegram and Gmail through a retrying queue. No SMS gateway and no operator REST API exist; notification delivery was not demonstrated."],
             ["5. Track complaints from detection to resolution on a dashboard", "Achieved, with one defect", "Detected, registered, acknowledged, in progress, resolved, verified, dismissed and reopened, with timeline, evidence and automatic verification; shown end to end. The stale window re-opens a verified zone."],
             ["6. Support offline-first operation during power or internet outages", "Partly achieved", "Demonstrated for the phone (28 queued readings uploaded with original times; offline better-signal). The ESP32 buffer is tested only with the simulator and pytest, and a power outage of a node and the dashboard's offline cache were not tested here."]],
            "Objectives against outcomes", widths=[0.28, 0.14, 0.58], font=8.5)
    d.p("No objective is wholly unmet, but none of the objectives is proven in the field, and two items of the batch documents (the SMS gateway and the Raspberry Pi) were not built.")
