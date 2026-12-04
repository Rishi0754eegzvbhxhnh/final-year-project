"""Chapter 6 content: methodology and software implementation (SignalScout).

Every number comes from docs/REPORT_FACTS.md; code listings are cut from the real source files at build time; API examples are
copied from docs/06_API_REFERENCE.md (shortened where that file shortens them).
"""
from __future__ import annotations

import rc_design as D
from doc_common import DIAG, ROOT


def src(path: str, start: int, end: int) -> str:
    """Real source lines (1-based, inclusive) from the project."""
    lines = (ROOT / path).read_text(encoding="utf-8").splitlines()
    return "\n".join(lines[start - 1:end])


def grab(path: str, marker: str, n: int) -> str:
    """`n` real source lines starting at the first line that contains `marker`."""
    lines = (ROOT / path).read_text(encoding="utf-8").splitlines()
    i = next(k for k, line in enumerate(lines) if marker in line)
    return "\n".join(lines[i:i + n])


# ---------------------------------------------------------------------------------------------------------------- 6.1
def sec_method_overview(d):
    d.h2("Overall Methodology")
    d.paras(
        "SignalScout turns raw measurements into a closed complaint in seven steps. A **device** (the phone probe, an ESP32 node or a replayed drive-test file) measures and "
        "stores each reading with its time and GPS position. The **ingest service** receives readings in batches, drops duplicates, finds the mobile operator from the sender's IP "
        "address and classifies every reading as Strong, Weak or Dead. Each reading is placed in an **H3 hexagon** (resolution 9, about 0.1 km2). The **zone engine** looks at the readings of each "
        "(hexagon, operator) pair in a sliding time window and calls the zone bad when enough of them are bad. A bad zone that stays bad becomes a **complaint** with frozen evidence, "
        "and the desk is notified. An engineer works the complaint, and **new readings** from the zone verify the fix or reopen the complaint.",
        "Three learned models support this chain and none of them decides a complaint alone. The zone classifier (a PyTorch MLP) labels readings that carry radio metrics; the radio-condition "
        "estimate (XGBoost) adds a weak supporting hint to phone readings; the Gaussian Process proposes a stronger spot nearby. The complaint rules are explicit thresholds that an administrator can see and change.")
    if not getattr(d, "report", False):
        d.figure(DIAG / "02_high_level_workflow.png", "High-level workflow of SignalScout", width=6.2)
    d.table([["Stage", "Method", "Output"],
             ["1 Measure", "Phone probe: 3 round trips every 5-60 s plus an adaptive download and upload test, GPS, Wake Lock; ESP32: Wi-Fi/BLE RSSI, latency, loss", "Readings queued on the device (IndexedDB or LittleFS)"],
             ["2 Ingest", "Batches of up to 500 readings; idempotent by `client_uuid`; carrier from the IP address (iptoasn); H3 cell at resolution 9", "Stored reading, result per reading"],
             ["3 Classify", "Radio metrics: MLP. Phone: service-quality rules. ESP32: Wi-Fi ranges. Each verdict has a confidence and reasons", "Strong / Weak / Dead"],
             ["4 Zone", "Sliding window per (cell, operator), by reading time: bad when n >= 8 and bad share >= 70 %", "Zone state, Detected complaint"],
             ["5 Register", "Still bad 15 min after the first bad reading: evidence frozen, text written, Telegram and e-mail queued", "Registered complaint (SS-year-number)"],
             ["6 Work", "Engineer acknowledges, works and resolves with a note; allowed moves are a fixed table", "Resolved complaint, audit trail"],
             ["7 Verify", "At least 5 new readings: >= 70 % Strong verifies, >= 50 % Weak or Dead reopens", "Verified or reopened"]],
            "Pipeline of SignalScout", widths=[0.12, 0.58, 0.30], font=9)
    d.p("The base paper [1] detects network intrusions in IoT traffic with a Random Forest; SignalScout shares its outline (IoT data, feature pipeline, learned classifier compared with other classifiers, "
        "imbalance handling, accuracy and F1 reporting) but has a different task, different data and a larger system around the model. The comparison is in the base-paper section.")


# ---------------------------------------------------------------------------------------------------------------- 6.2
def sec_dataset(d):
    d.h2("Dataset")
    d.p("The learned components are trained on public data; no field measurement from this project's own network was used for training. The table lists what was used.")
    d.table([["Dataset", "Use", "Licence and size"],
             ["4G LTE Speed Dataset: 135 drive-test CSV traces from two Irish operators (\"Operator A\" and \"Operator B\"), Nov 2017 to Feb 2018, one row per second; modes bus 16, car 53, pedestrian 31, static 15, train 20 (Raca, Quinlan, Zahran, Sreenan, ACM MMSys 2018)",
              "Zone classifier, radio estimate, Gaussian Process, sample data in the app", "Kaggle copy aeryss/lte-dataset (CC BY-SA 4.0 per the project's manifest); original on Zenodo, CC BY 4.0; 19.5 MB, 174,523 raw rows"],
             ["Cellular Network Analysis Dataset, Patna, India: 16,829 rows, 20 localities, May-Jun 2023, 3G, 4G, LTE, 5G", "Consistency check only (signal level only; 95.7 % Strong)", "CC0 1.0; 3.1 MB"],
             ["iptoasn IP-to-ASN table", "Operator detection from the phone's IP address", "Public domain; `data/asn/ip2asn-v4.tsv.gz`"],
             ["OpenStreetMap tiles; OpenCelliD", "Map; optional tower lookup (key needed, not used)", "ODbL / CC BY-SA"]],
            "Data used by SignalScout", widths=[0.5, 0.25, 0.25], font=8.5)
    d.paras(
        "The datasets differ from the base paper in every respect: it uses UNSW-NB15 network-intrusion records (257,673 records, 44 features, six classes kept), and SignalScout uses time series of "
        "radio measurements from drive tests. **The training data are Irish, not Indian**, and the operator names are anonymised; the models have not been validated on Indian field data, and the \"Field validation\" "
        "tab of the dashboard stays empty until an installation has at least 30 measured 10 m cells. The Patna data contain only a signal level, so they can test the labelling rule but not the classifier.",
        "A reading is **labelled by rule**, not by a person: the documented 3GPP-style ranges below decide the class from the metrics the reading has, so the labels are as good as the ranges. This matters for "
        "interpretation: a score of 1.000 with all metrics present is true by construction, because the label is a function of those metrics. The model earns its value on readings with some metrics missing.")


# ---------------------------------------------------------------------------------------------------------------- 6.3
def sec_preprocessing(d):
    d.h2("Preprocessing")
    d.h3("Cleaning the drive-test data")
    d.p("`ml/prepare_data.py` reads the 135 CSV files, adds the trace name and the mobility mode, and cleans them in the steps below.")
    d.table([["Step", "Rows left", "What was removed"],
             ["Raw rows", "174,523", "-"],
             ["Keep Operator A and B only", "174,243", "280 rows from other operators"],
             ["Set sentinel values to missing", "174,243", "69 values outside the valid reporting range (e.g. a -200 dBm sentinel) became missing, not rows"],
             ["Drop rows that cannot be labelled", "174,233", "10 rows with no labelling metric"],
             ["Drop exact duplicates", "173,366", "867 duplicate rows"]],
            "Cleaning of the drive-test data", widths=[0.34, 0.14, 0.52], font=9.5, align=["l", "r", "l"])
    d.p("The cleaned set has 173,366 rows: LTE/NR 69.4 %, 3G 29.9 % and 2G 0.7 %. The class shares are Strong 53.9 %, Weak 32.9 % and Dead 13.2 %, so Dead is the minority that matters most and the loss is class-weighted.")
    d.h3("Labels")
    d.p("Each metric of a reading is mapped to a class by the ranges below, and the reading takes the **worst** class among the metrics it has (worst metric wins). A reading with no mobile service is always Dead. "
        "Wideband RSSI and CQI do not set labels for LTE; they are features only.")
    d.table([["Technology", "Level", "Quality", "SINR"],
             ["LTE / NR", "RSRP >= -100 Strong; -115 to -100 Weak; < -115 Dead", "RSRQ >= -15 Strong; else Weak", "SINR >= 5 Strong; -3 to 5 Weak; < -3 Dead"],
             ["3G (UMTS/HSPA)", "RSCP >= -95 Strong; -105 to -95 Weak; < -105 Dead", "Ec/No >= -14 Strong; else Weak", "-"],
             ["2G (GSM/EDGE)", "RSSI >= -85 Strong; -100 to -85 Weak; < -100 Dead", "-", "-"]],
            "Signal-quality ranges used to label readings (dBm or dB)", widths=[0.15, 0.34, 0.24, 0.27], font=8.5)
    d.h3("Features and device profiles")
    d.p("The classifier has 24 features: the technology family (3 one-hot values), the five base metrics (level, quality, SINR, RSSI, CQI), five \"has this metric\" flags, six rolling statistics over the "
        "device's last 30 seconds (median, minimum and standard deviation of the level; medians of quality, SINR and RSSI), the deviation of the level from its 30-second median, and the documented band (0, 1 or 2) "
        "of each of level, quality and SINR plus the worst band. The rolling window is in seconds so that 1 Hz drive-test traces and a phone sampling every few seconds give comparable values and never mix devices.")
    d.p("Real devices report different metrics, so training imitates four **device profiles** by blanking metrics: all metrics, no SINR or CQI, level only, and RSSI only. Missing values become zero after standardisation, and "
        "the has-flags tell the network which values were absent. The evaluation reports each profile separately.")
    d.h3("Splits")
    d.p("Splitting is **by trace file**, stratified by mobility mode, with seed 42, so no trace contributes to both training and test. Of the 135 traces, 20 (15 %) are held out for one final test, and the other 115 are used for "
        "5-fold cross-validation grouped by trace. The final model is fitted on 95 traces (467,354 rows over the four profiles), with 20 validation traces (81,169 rows) for early stopping and calibration, and tested once on the "
        "20 test traces (81,859 rows: Strong 36,863; Weak 29,583; Dead 15,413).")
    d.h3("Phone and node readings")
    d.p("Phone readings are not preprocessed by a model. The probe sends three timed round trips and, about once a minute, an adaptive download and upload test; the server derives nine speed features from the last three tests of the "
        "same device (the current download and upload, the two previous downloads, the median and minimum of the last three downloads, the median of the last three uploads, log10 download and a zero-download flag) for the radio estimate, which was trained on speed tests simulated from the traces "
        "(5 s mean, one test per minute, three interleaved virtual devices: 6,288 training, 1,224 validation and 1,200 test tests). The server rejects a reading dated more than 10 minutes in the future, older than 90 days (replays excepted) "
        "or with GPS exactly 0, 0, and it excludes phone readings taken over Wi-Fi from the mobile coverage.")


# ---------------------------------------------------------------------------------------------------------------- 6.4
def sec_algorithm_choice(d):
    d.h2("Algorithm Choice and Justification")
    d.table([["Decision", "Chosen", "Candidates and baselines", "Why"],
             ["Zone class of a radio reading", "PyTorch MLP, 24-64-32-3", "Random Forest and XGBoost; baselines: the documented ranges on whatever the device reports, and one tuned single threshold", "Best mean cross-validated macro-F1 (0.786 against 0.781 and 0.784); small, fast (14.3 s to fit), outputs probabilities that can be calibrated"],
             ["Class of a phone reading", "Rules on round trip, loss and speed", "None learned", "A browser cannot read signal strength and there is no ground truth for service quality, so a rule defines the class; no accuracy is claimed for it"],
             ["Class of an ESP32 reading", "Wi-Fi RSSI bands, latency and loss limits", "None learned", "Wi-Fi has a different scale from cellular; the bands are documented"],
             ["Radio condition from speed tests", "XGBoost on nine speed features", "Tuned speed threshold; majority class", "Only a weak hint (49.3 % per test, about 3 points above the threshold), so it is shown as supporting evidence and never overrides the measured class"],
             ["Better-signal spot", "Gaussian Process, two-scale Matern-3/2", "Inverse-distance weighting, nearest neighbours, local mean, area mean", "Gives a mean and an uncertainty, so a spot can be chosen by probability; lowest block-CV error (RSRP RMSE 6.34 dB against 6.83 dB)"],
             ["Complaint decision", "Explicit rules on bad share, persistence and verification", "A learned detector", "No labelled complaints exist; rules are explainable and the administrator can tune them (study in Chapter 8)"]],
            "Main modelling decisions", widths=[0.16, 0.2, 0.28, 0.36], font=8.5)
    d.paras(
        "**Honest reading of the classifier comparison.** The three learned classifiers are equal within the noise. Cross-validated mean macro-F1 is 0.786 for the MLP, 0.784 for XGBoost and 0.781 for Random Forest, and the "
        "fold standard deviations on the harder profiles are 0.034 to 0.059, several times the gaps. Re-splitting the traces five times (Section 6.6) gave an MLP mean of 0.783 and a Random Forest mean of 0.779; the MLP won in 3 of 5 splits. "
        "The MLP was chosen by the rule \"best cross-validated mean macro-F1\" and because it gives calibrated probabilities cheaply; a Random Forest would have been an equally defensible choice. What the evidence does support is that "
        "the learned models beat the baselines in the incomplete-metrics profiles: on average over the four profiles 0.786 against 0.644 for the ranges and 0.664 for the tuned threshold, and the ranges collapse to 0.185 on RSSI-only devices.",
        "The Gaussian Process was chosen for its uncertainty, not for a large accuracy gain. For RSRP it is better than inverse-distance weighting by 0.49 dB; for download speed it is barely better (strong/not agreement 74.6 % against 74.4 %).")


# ---------------------------------------------------------------------------------------------------------------- 6.5
def sec_math(d):
    d.h2("Mathematical Formulation")
    d.p("The quantities used by the implementation are written below with the symbols of the code.")
    d.h3("Label rule: worst metric wins")
    d.code("For each metric m of a reading with value v_m, family-specific weak limit a_m and dead limit b_m (b_m may be absent):\n"
           "  c_m = 2 (Dead) if v_m < b_m;   1 (Weak) if v_m < a_m;   0 (Strong) otherwise                            (1)\n"
           "  class(reading) = max over the metrics m that are present of c_m;     Dead if the device has no service    (2)\n"
           "  e.g. LTE: a, b = (-100, -115) for RSRP, (-15, none) for RSRQ, (5, -3) for SINR")
    d.h3("MLP, class-weighted cross-entropy and softmax")
    d.p("The network maps the standardised 24-feature vector x through two ReLU layers with dropout 0.1 to three logits z. With K = 3 classes, N training rows and n_c rows of class c:")
    d.code("p_k = exp(z_k) / sum over j of exp(z_j)                                          (softmax)                      (3)\n"
           "w_c = N / (K x n_c)                                                             (class weight)                 (4)\n"
           "L = - ( sum over i of  w_(y_i) log p_(i, y_i) ) / ( sum over i of w_(y_i) )      (weighted cross-entropy)       (5)")
    d.h3("Temperature scaling and expected calibration error")
    d.p("The probabilities are sharpened or softened by one number T fitted on the validation traces so that the confidence shown with a class matches how often it is right. The code scales the log-probabilities, "
        "which is the same as dividing the logits by T. T is searched on a grid of 121 values between 0.25 and 4 to minimise the negative log-likelihood. Calibration is reported as the expected calibration error over 10 equal-width confidence bins B:")
    d.code("p'_k = exp( log p_k / T ) / sum over j of exp( log p_j / T )                                                      (6)\n"
           "ECE = sum over bins b of ( |B_b| / N ) x | accuracy(B_b) - mean confidence(B_b) |                                    (7)")
    d.p("T = 0.7756 for the zone classifier (below 1 sharpens the probabilities) and 1.516 for the radio estimate. The temperature was kept only because it lowered ECE (0.034 to 0.008 for the classifier on the test traces).")
    d.h3("Gaussian Process for better signal")
    d.p("Readings are projected to metres, averaged into 10 m cells and a local GP is fitted on the cells within 1.5 km (at most 1,500). The kernel has two length scales, so that it follows both street-level variation and the "
        "area trend, with the Matern smoothness nu = 3/2 (`nu = 1.5`):")
    d.code("M(r; l) = ( 1 + sqrt(3) r / l ) exp( - sqrt(3) r / l )                                                            (8)\n"
           "k(x, x') = s_short^2 M(r; l_short) + s_long^2 M(r; l_long) + s_n^2 [x = x'],     r = |x - x'| in metres           (9)\n"
           "mu(x*)   = m + k*^T ( K + s_n^2 I )^-1 ( y - m )                                                                    (10)\n"
           "var(x*)  = k(x*, x*) - k*^T ( K + s_n^2 I )^-1 k*          (latent field; observation noise s_n^2 not added)       (11)\n"
           "P(strong at x*) = Phi( ( mu(x*) - thr ) / sigma(x*) ),   sigma = sqrt(var)                                           (12)")
    d.p("Here m is the mean of the training cells, Phi is the standard normal distribution function and thr is the Strong threshold of the target (-100 dBm for RSRP, log10 of 2 Mbps for speed). The hyper-parameters are learned "
        "offline by maximising the marginal likelihood on the two densest 2 km areas of Operator A (length scales 33 m and 341 m for RSRP; 26 m and 837 m for log10 download) and frozen at request time. "
        "The service predicts on a 25 m grid within 1 km of the user, only where a measurement lies within 180 m, and suggests the **nearest** grid point with P(strong) at least 0.8; if the user's own point already has P of at least 0.8 it says so.")
    d.h3("Zone rule and H3 cell")
    d.code("cell(lat, lon) = H3 index at resolution 9 (about 0.1 km2)                                                       (13)\n"
           "n = readings of (cell, operator) taken in [t_latest - W, t_latest];  bad = number labelled Weak or Dead         (14)\n"
           "bad_share = bad / n;     bad zone  if  n >= n_min  and  bad_share >= tau      (standard: W = 30 min, n_min = 8, tau = 0.7)\n"
           "register  if  the zone is bad and  t_latest - t_first_bad >= P          (standard: P = 15 min; demo preset: P = 2 min)   (15)\n"
           "verify    if  >= 5 readings after the resolve time and Strong share >= 0.7;  reopen if their Weak or Dead share >= 0.5   (16)")
    d.h3("Confidence of the phone-probe rules")
    d.p("A phone reading carries lost = probes_sent - probes_ok, a round trip rtt (ms) and a download speed dl (Mbps). The two limits are 400 ms and 2 Mbps (admin settings).")
    d.code("Dead   if offline, or lost >= 2, or probes_ok = 0;  confidence = 1.0 if offline else min(1, 0.8 + 0.2 lost / probes_sent)   (17)\n"
           "Weak   if lost = 1, or rtt > 400, or dl < 2\n"
           "margin_rtt = min( |ln(rtt / 400)| / ln 2, 1 );   margin_dl = min( |ln(dl / 2)| / ln 4, 1 );   margin_lost = 0.6          (18)\n"
           "confidence = 0.55 + 0.45 x margin   (margin = largest of the margins for Weak, mean of the margins for Strong)        (19)")
    d.p("A value sitting on a limit therefore has confidence about 0.55 and a value far from it approaches 1. This confidence is a rule-based margin, not a probability from a model, and it is not calibrated.")
    D.diagram(d, "probe_flow")


# ---------------------------------------------------------------------------------------------------------------- 6.6
def sec_model_training(d):
    d.h2("Model Training and Evaluation Procedure")
    d.p("`ml/train_all.py` runs the three training scripts in turn on the CPU of one PC (Windows 11, Intel Core i5-12500, 15.7 GB, no GPU). The classifier script prepares the data, builds the four device profiles, "
        "cross-validates three candidates and two baselines, picks the model by cross-validated mean macro-F1, fits it on the training traces with early stopping, calibrates it and tests it once on the held-out traces.")
    d.table([["Model", "Configuration", "Time"],
             ["PyTorch MLP (chosen)", "24 -> 64 -> 32 -> 3, ReLU, dropout 0.1; AdamW, learning rate 2e-3, weight decay 1e-4; class-weighted cross-entropy; batch 1,024; 12 epochs in cross-validation, up to 30 with early stopping on validation macro-F1 (patience 4); seed 42", "14.3 s"],
             ["Random Forest", "200 trees, minimum leaf 5, sqrt features, half of the rows per tree, balanced class weights", "15.9 s"],
             ["XGBoost", "depth 7, learning rate 0.08, subsample 0.8, column sample 0.8, minimum child weight 2; 300 trees in cross-validation, up to 800 with early stopping (40 rounds); balanced sample weights", "28.1 s"],
             ["Cross-validation", "5 folds grouped by trace over 115 traces, 4 profiles, 5 methods", "247.5 s"],
             ["Radio estimate (XGBoost)", "9 speed features; depth 5, learning rate 0.05, subsample 0.8, 600 trees", "-"],
             ["Gaussian Process", "learned per target on the two densest 2 km areas of Operator A, 2 optimiser restarts; evaluation by 5-fold spatial block cross-validation with 200 m blocks", "16.3 s"]],
            "Training configuration", widths=[0.2, 0.68, 0.12], font=8.5)
    d.p("The total classifier run took 330.1 s. The MLP's validation macro-F1 stayed between about 0.77 and 0.78 from the first epoch and the best epoch was the sixth, so early stopping ended the run after 10 epochs; "
        "most of the model is learned in a single epoch, so longer training was not needed. Temperature scaling was fitted on the validation traces and kept (T = 0.7756). The cross-validated macro-F1 (mean and spread over folds) is below.")
    d.table([["Method", "All metrics", "No SINR/CQI", "Level only", "RSSI only", "Mean"],
             ["Random Forest", "1.000 +/- 0.000", "0.836 +/- 0.039", "0.678 +/- 0.059", "0.609 +/- 0.044", "0.781"],
             ["XGBoost", "1.000 +/- 0.000", "0.835 +/- 0.036", "0.681 +/- 0.056", "0.620 +/- 0.042", "0.784"],
             ["PyTorch MLP (chosen)", "1.000 +/- 0.000", "0.838 +/- 0.034", "0.688 +/- 0.055", "0.619 +/- 0.056", "0.786"],
             ["Ranges on reported metrics", "1.000 +/- 0.000", "0.698 +/- 0.080", "0.692 +/- 0.079", "0.185 +/- 0.019", "0.644"],
             ["Tuned single threshold", "0.674 +/- 0.047", "0.674 +/- 0.047", "0.674 +/- 0.047", "0.635 +/- 0.049", "0.664"]],
            "Five-fold cross-validation by trace, macro-F1 mean and standard deviation over folds", widths=[0.24, 0.15, 0.15, 0.15, 0.15, 0.16], font=8.5, align=["l", "c", "c", "c", "c", "c"])
    d.p("On the 20 held-out traces (evaluated once) the MLP scored mean macro-F1 0.819 over the four profiles (Random Forest 0.809, XGBoost 0.811, ranges 0.666, tuned threshold 0.721) and, on all 81,859 test rows, "
        "accuracy 83.5 % and macro-F1 0.827. Full results and the confusion matrix are in Chapter 8.")
    d.h3("Robustness: five trace splits")
    d.p("A single split of 20 test traces is a small sample, so the traces were re-split with seeds 42, 1, 2, 3 and 4 and the models refitted (MLP, Random Forest with 100 trees, ranges baseline). The table gives the mean macro-F1 over the four profiles on each new test set.")
    d.table([["Method", "seed 42", "1", "2", "3", "4", "mean +/- std"],
             ["PyTorch MLP", "0.820", "0.788", "0.747", "0.742", "0.818", "0.783 +/- 0.033"],
             ["Random Forest", "0.809", "0.791", "0.745", "0.747", "0.802", "0.779 +/- 0.027"],
             ["Ranges on reported metrics", "0.666", "0.634", "0.595", "0.572", "0.664", "0.626 +/- 0.037"]],
            "Mean macro-F1 over the four profiles for five re-splits of the 135 traces", widths=[0.28, 0.1, 0.09, 0.09, 0.09, 0.09, 0.26], font=9, align=["l", "c", "c", "c", "c", "c", "c"])
    d.p("**The headline 0.820 is the highest of the five splits** (seed 4 gave 0.818; the other three 0.742 to 0.788), so the fair summary is 0.783 +/- 0.033. The MLP beat the Random Forest in 3 of 5 splits, and its mean advantage "
        "(0.783 against 0.779) is far smaller than the spread between splits. Both learned models beat the ranges baseline in every split. The test sets differ in size (77,572 to 112,745 rows), and accuracy over the splits was 83.4 % +/- 0.7 for the MLP.")
    d.p("The pipeline was not tuned on the test traces: the choice of model, the early stopping and the temperature used only cross-validation and validation traces. "
        "No hyper-parameter search was run; the values above are the ones the script ships with.")


# ---------------------------------------------------------------------------------------------------------------- 6.7
def sec_app_arch(d):
    d.h2("Application Architecture")
    if not getattr(d, "report", False):
        d.figure(DIAG / "01_system_architecture.png", "System architecture of SignalScout", width=6.2)
    d.paras(
        "**Back end.** One FastAPI process on port 8202 serves the API, the live stream and, after `npm run build`, the web app itself. The routes are thin: they validate input with Pydantic, check the role and call a service. "
        "The services hold the logic. Models are loaded once at start-up by `load_models()`; if a model file is missing the service falls back to the documented ranges and says so in the verdict. Two background tasks run in the "
        "event loop through `asyncio.to_thread`: the zone sweep every 30 s (times out unconfirmed detections after 24 h and re-checks resolved complaints) and the notification queue every 15 s.",
        "**Ingest.** `POST /api/ingest/readings` takes up to 500 readings with a device key. The service skips a `client_uuid` already stored or repeated in the batch, rejects readings dated more than 10 minutes ahead, older than 90 days, "
        "or at GPS 0, 0, finds the operator, picks the category (radio metrics present: radio; phone: probe; ESP32 or simulator: Wi-Fi), classifies the batch in time order using up to 30 s (radio) or the last three speed tests (probe) of the same "
        "device as history, stores the rows, writes a sync-batch record, and calls the registered hooks, of which the zone engine is the only one. The ESP32 route `/api/ingest/node` converts the compact node format to the same internal reading, "
        "using the node's fixed position when it sends no GPS.",
        "**Zone engine.** For every (cell, operator) pair that received readings, `evaluate` recomputes the window and updates the zone state, then applies the complaint rules (flowchart below). It judges on `Reading.ts`, the time taken, "
        "so a late batch is treated like live data.",
        "**Complaint lifecycle.** The states are Detected, Registered, Acknowledged, In progress, Resolved, Verified and Dismissed. A fixed table gives the allowed moves; a move outside it returns HTTP 409, and a person needs the engineer role "
        "for every move. The system moves a complaint from Detected to Registered or Dismissed and from Resolved to Verified or back to Registered (reopened, count plus 1). Every change writes a `complaint_events` row with the actor.")
    d.code(grab("backend/app/services/complaint_service.py", "TRANSITIONS: dict", 8), "Allowed status moves in backend/app/services/complaint_service.py")
    D.diagram(d, "flowchart")
    d.paras(
        "**Notifier.** When a complaint is registered, reopened or verified, the notifier queues a Telegram message and an e-mail to the desk, and an e-mail to the reporting user for every status change when that user has asked for e-mail. "
        "Sample-data complaints never notify, and addresses ending in `.demo`, `.invalid`, `.local` or `.test` are skipped. A background task sends due messages; a failure keeps the row pending and retries it with a back-off of 1, 5, 15, 60, 180, 360 "
        "and 720 minutes, and the message is marked failed after 8 attempts. The channels are optional: without a bot token or SMTP login nothing is queued for them. **Delivery to Telegram and Gmail was not demonstrated**: in the end-to-end run 5 e-mail "
        "rows stayed pending after 3-4 attempts each (error: connection unexpectedly closed) and the Telegram bot was not linked to a chat.",
        "**Live updates.** `events.py` is an in-process bus. The ingest service publishes new readings and the complaint service publishes status changes; `/api/coverage/stream` turns them into Server-Sent Events (a comment line every 15 s keeps "
        "the connection open). A slow client drops its oldest event rather than blocking the others. The stream is in-process, so it works only with one API process.",
        "**Offline-first.** The phone stores every reading in IndexedDB first with a provisional class and uploads in batches of 200 when it can; the service worker repeats the upload through Background Sync when the page is closed, and the phone "
        "keeps saved strong spots so that Better signal works without a connection. The ESP32 firmware buffers readings in LittleFS. The dashboard keeps a persisted query cache. The effect is visible in the end-to-end run: 28 Dead readings taken "
        "offline were accepted as one batch and the complaint was detected 0.03 s after the upload.")
    d.code(grab("backend/app/services/notifier.py", "        except Exception as exc:   # network down", 8), "Retry with back-off in backend/app/services/notifier.py")
    d.p("**Technology.** Python 3.11.9, FastAPI 0.141.1, SQLAlchemy 2.0.54, Pydantic 2.13.5, PyTorch 2.14.0 (CPU), scikit-learn 1.9.1, XGBoost 3.2.0, NumPy 2.4.6, pandas 3.0.6 and H3 4.5.0 on the server; Node v24.19.0, React 18.3.1, Vite 8.3, "
        "TypeScript 5.9, Tailwind 3.4, TanStack Query 5, Leaflet 1.9.4 and Recharts 3.10 on the client.")


# ---------------------------------------------------------------------------------------------------------------- 6.8
def sec_walkthrough(d):
    d.h2("Key Code Walkthroughs")
    d.h3("Zone engine: evaluating a zone")
    d.p("`evaluate` takes the readings of one zone in the window that ends at the newest reading, counts the classes and decides whether the zone is bad.")
    d.code(grab("backend/app/services/zone_engine.py", "window = _readings(db, cell, operator, latest", 6), "Window and bad-zone test in backend/app/services/zone_engine.py (evaluate)")
    d.p("The window is measured back from `latest`, the newest reading time, not from the clock. `is_bad` needs both enough readings and a high enough bad share, which stops two bad readings from raising a complaint. "
        "Next, for an existing Detected complaint, the engine decides between registration and dismissal.")
    d.code(grab("backend/app/services/zone_engine.py", "if open_c.status == \"detected\":", 13), "Registration or dismissal in evaluate")
    d.p("The persistence test compares the newest reading time with the first bad reading: if the zone has been bad for the persistence time, the evidence is rebuilt from all readings since the start, frozen into the complaint, and "
        "`cs.register` writes the summary, queues the notifications and publishes the event. A zone that recovers (enough readings, not bad) before that is dismissed. **A known defect lives in this function:** after a verified fix the window "
        "is not reset, so the 28 pre-fix Dead readings still in the 10-minute window next to 11 new Strong ones (28 of 40 = 70 % bad) raised a second complaint five seconds after verification in the end-to-end run. It was found, not fixed.")
    d.h3("Verification of a resolved complaint")
    d.code(grab("backend/app/services/zone_engine.py", "if n >= cfg[\"verify_min_readings\"] and strong_share", 6), "Automatic verification in zone_engine.verify")
    d.p("`verify` looks only at readings after the resolve time. Enough Strong readings verify the complaint, enough bad readings reopen it through the same `register` path (count plus 1), and anything between leaves it waiting.")
    d.h3("Ingest: choosing how a reading is classified")
    d.code(grab("backend/app/services/ingest.py", "def _category", 8) + "\n    ...\n" + grab("backend/app/services/ingest.py", "target = np.r_[np.zeros(len(hist_rows)", 3)
           + "\n    ...\n" + grab("backend/app/services/ingest.py", "    for r in wifi:", 2), "Category choice and the three classification paths in backend/app/services/ingest.py")
    d.p("A reading with any radio metric is a radio reading whatever the device is; otherwise the device kind decides. In `_classify`, the history rows (earlier readings of the same device) are given to the model so that rolling "
        "features and speed features are correct, and the `target` mask marks which rows to label. Each path ends by copying class, confidence, method and reasons onto the stored reading with `_apply`.")
    d.h3("Phone-probe classification")
    d.code(grab("backend/app/ml/service_quality.py", "    if not connected or (probes_sent and lost >= 2)", 4) + "\n    ...\n"
           + grab("backend/app/ml/service_quality.py", "    # Evidence far from the band edges", 3), "classify_probe in backend/app/ml/service_quality.py")
    d.p("Dead is decided first, from connection and lost probes, with a confidence that rises with the number lost. Weak is any one of three conditions and gets its confidence from the margin; Strong is everything else. "
        "Nothing here is learned, so the function is deterministic and each reason string is shown to the user.")
    if not getattr(d, "report", False):   # the full report keeps the first listings; both are in chapter document 12
        d.h3("Better signal: the GP suggestion")
        d.code(grab("backend/app/ml/suggest.py", "    mu, sd = fit_predict(xy_l, y_l, query, params)", 4) + "\n    ...\n" + grab("backend/app/ml/suggest.py", "    ok = prob[1:] >= prob_needed", 6),
               "Probability and nearest strong point in backend/app/ml/suggest.py (suggest)")
        d.p("`fit_predict` returns the mean and the standard deviation for the user's own position and every grid point. `prob` is P(strong) from equation (12). If the user's point already reaches 0.8 the answer is \"already strong\"; "
            "otherwise `suggest` keeps the grid points that reach it and returns the nearest. If none does, the answer is \"none nearby\", not a guess.")
        d.h3("Phone queue and upload")
        d.code(grab("frontend/src/lib/probe/sync-core.ts", "for (let round", 13) + "\n    ...\n" + grab("frontend/src/lib/probe/sync-core.ts", "if (res.status === 401)", 2),
               "Queue flush in frontend/src/lib/probe/sync-core.ts (doFlush)")
        d.p("The function runs both in the page and in the service worker. It sends the queue 200 readings at a time with the device key, marks each stored record synced or rejected from the per-reading result, and on a network error "
            "returns without losing anything, so the next call retries. `flushQueue` makes concurrent calls share one run. A 401 means the key was revoked and the phone must be registered again.")


# ---------------------------------------------------------------------------------------------------------------- 6.9
def sec_api(d):
    d.h2("API Design")
    d.p("The API is REST over JSON under `/api`: 62 routes in 12 routers. FastAPI serves interactive documentation at `http://localhost:8202/docs`, and `docs/06_API_REFERENCE.md` has an example for every endpoint (taken from a "
        "running installation). Times are ISO 8601 in UTC with a `Z`, errors have the form `{\"detail\": \"message\"}`, people send `Authorization: Bearer <token>` and devices send `X-Device-Key`.")
    d.table([["Group", "Endpoints", "Who may call"],
             ["Accounts", "POST /api/auth/register, /login, /token; GET and PATCH /api/auth/me", "Anyone for register and login; signed in for me"],
             ["System", "GET /api/health, /api/public/stats, /api/system/connect", "Public; connect info needs sign-in"],
             ["Devices", "GET and POST /api/devices; POST /devices/phone; PATCH and DELETE /devices/{id}; POST /devices/{id}/rotate-key; GET /devices/{id}/sync", "Signed in; users see own devices, engineers all; owner or admin may change"],
             ["Ingest", "POST /api/ingest/readings (phone, replay); POST /api/ingest/node (ESP32 compact format)", "Device key"],
             ["Readings", "GET /api/readings; GET /api/readings/export.csv", "Signed in; engineer sees all"],
             ["Coverage", "GET /api/coverage/summary, /hex, /heat, /points, /nodes, /predicted, /stream (SSE)", "Signed in (stream: token in the query string)"],
             ["Probe", "GET /api/probe/ping, /download, /whoami; POST /api/probe/upload", "Ping public; others device key"],
             ["Better signal", "GET /api/suggest, /api/suggest/area", "Signed in"],
             ["Complaints", "GET and POST /api/complaints; GET /{id}; POST /{id}/transition, /assign, /notes; GET /{id}/evidence.json, /evidence.csv, /towers; GET /meta/engineers", "Signed in to report; engineer for transitions"],
             ["Analytics", "GET /api/analytics/summary, /trends, /worst-areas, /time-of-day, /operators, /complaint-funnel", "Signed in"],
             ["Model performance", "GET /api/ml/models, /ml/models/{run}/artifacts/{file}, /ml/field-validation", "Signed in"],
             ["Administration", "GET and PATCH /api/admin/users; GET and PUT /admin/settings; POST /admin/settings/preset/{name}, /notifications/test, /telegram/link; GET /admin/notifications; POST and DELETE /admin/sample-data", "Admin"]],
            "API endpoint groups", widths=[0.15, 0.58, 0.27], font=8.5)
    d.p("**Sign in.** The request and response (the token is shortened in the reference):")
    d.code('POST /api/auth/login\n{"email": "user@signalscout.demo", "password": "Scout@2026"}\n'
           '-> 200 {"access_token": "eyJhbGciOiJIUzI1NiIs...", "token_type": "bearer", "expires_in": 43200,\n'
           '        "user": {"id": 1, "email": "user@signalscout.demo", "name": "Demo Field User", "role": "user",\n'
           '                 "is_active": true, "notify_email": false, "is_demo": true, ...}}\n'
           '-> 401 for a wrong email or password, 403 for a disabled account', "Login (docs/06_API_REFERENCE.md)")
    d.p("**Upload readings.** One probe reading with its result; the response lists a verdict for every reading:")
    d.code('POST /api/ingest/readings        (header X-Device-Key)\n'
           '{"readings": [{"client_uuid": "docs-1790084035-0", "ts": "2026-09-22T13:31:26.039860+00:00", "lat": 18.5207, "lon": 73.8563,\n'
           '   "accuracy_m": 9, "connection_type": "cellular", "effective_type": "4g", "latency_ms": 62, "jitter_ms": 8, "packet_loss": 0,\n'
           '   "probes_sent": 3, "probes_ok": 3, "dl_mbps": 18.4, "ul_mbps": 6.1}]}\n'
           '-> 200 {"received": 2, "accepted": 2, "duplicates": 0, "rejected": 0, "operator": "Jio", "link": "cellular",\n'
           '        "results": [{"client_uuid": "docs-1790084035-0", "status": "accepted", "zone_label": "Strong", "zone_confidence": 1.0,\n'
           '                     "label_method": "service-bands", "radio_estimate": "Strong", "radio_estimate_conf": 0.487,\n'
           '                     "reasons": ["Latency and speed within the Strong band"], "error": null}, ... 1 more]}', "Ingest (docs/06_API_REFERENCE.md)")
    d.p("**Move a complaint.** Only the engineer role may do this; a move that the table does not allow returns 409 and a response with the updated complaint otherwise:")
    d.code('POST /api/complaints/{complaint_id}/transition      (engineer)\n{"to": "acknowledged", "note": "Checking the sector antenna"}\n'
           '-> 200 the updated complaint, as GET /api/complaints/{id}          -> 409 when the move is not allowed', "Transition (docs/06_API_REFERENCE.md)")
    d.p("**Better signal.** `GET /api/suggest?lat=..&lon=..` returns `found`, `status` (found, already_strong, none_nearby or too_few_readings), a ready-to-show `message`, the target spot with `distance_m`, `direction`, `predicted`, "
        "`predicted_sd` and `probability`, the probability at the user's own position, the number of supporting readings and the model version.")


# ---------------------------------------------------------------------------------------------------------------- 6.10
def sec_security(d):
    d.h2("Security and Error Handling")
    d.bullets([
        "**Passwords** are hashed with bcrypt (passlib) with a per-password salt; registration needs a valid e-mail and a password of 8 to 128 characters. Demo account passwords cannot be changed through the profile route.",
        "**Tokens.** A signed HS256 JWT carrying the user id, the role and an expiry (12 hours by default); every protected route decodes it, loads the user and returns 401 for a missing, expired or invalid token or a deactivated account. The application refuses to start without a `JWT_SECRET`.",
        "**Roles.** `user` < `engineer` < `admin`. `require_role(min)` is a dependency on each route that needs more than sign-in (complaint transitions, assignment, notes, the desk queue, all admin routes); the web app hides navigation items and guards routes for the same roles, but the server is the authority. A field user sees only own complaints and own devices.",
        "**Device keys.** A key is `ssk_` plus 32 random bytes (URL-safe); only its SHA-256 hash and a ten-character prefix are stored; the plain key is shown once. A key can be rotated and a device deactivated, after which its uploads return 401.",
        "**Carrier header trust.** The phone's carrier is found from its IP address. `CF-Connecting-IP`, `X-Forwarded-For` and `X-Real-IP` are believed only when the TCP peer is this PC (the tunnel and the web dev server run here), so a phone talking to the API directly cannot choose its own operator by sending a header. A test covers this.",
        "**Input validation.** Pydantic bounds position, latency, jitter, loss, speed, probe counts and Wi-Fi RSSI and limits batches to 1 to 500 readings; the ingest service rejects future, too-old and no-GPS readings per reading without failing the batch; settings are checked against their allowed ranges and answered with 422.",
        "**Errors.** Services return meaningful codes (401, 403, 404, 409, 422); an unhandled exception is logged with a request id and answered with a generic 500 message that carries no detail. Every response has an `X-Request-ID`. A failed zone evaluation is logged and rolled back, and a failed hook is logged, without failing the upload.",
        "**CORS** allows the dashboard and API origins on localhost plus any listed in `CORS_ORIGINS`; it is not a wildcard. Secrets stay in `.env` (git-ignored; see the limitations below).",
    ])
    d.p("**Limitations found by reading the code (not all tested).** (1) The radio metrics `rsrp`, `rsrq`, `sinr`, `rssi` and `cqi` have no bounds in the Pydantic schema, and the model features are built from the values as sent; the valid-range cleaning exists "
        "in training and in the range-based reasons, so `docs/06_API_REFERENCE.md` is wrong to say that values outside physical ranges are rejected per reading. (2) There is no login rate limit or lock-out. (3) The live stream accepts the token in the URL because the browser's EventSource cannot "
        "send a header, so it can appear in server logs. (4) Telegram messages are sent as HTML with the dynamic text fields escaped, but the notifier was never run against a real bot in this project. (5) `.env` is tracked in this repository's history and "
        "modified in the working tree, although it is meant to be git-ignored; it must not be committed. (6) SQLite and the in-process event bus limit the service to one process on one PC.")


# ---------------------------------------------------------------------------------------------------------------- 6.11
def sec_install(d):
    d.h2("Installation and Execution")
    d.p("SignalScout runs on one Windows PC with Python 3.11 and Node.js (LTS, 20.19 or newer, v24.19.0 used), about 3 GB of free disk and an internet connection for the first setup (about 500 MB of packages). All commands are run from the `8.ProjectCode` folder.")
    d.table([["Step", "Action", "What it does"],
             ["1", "`setup.bat` (once, safe to repeat)", "8 steps: find Python 3.11 and Node; create `venv` and install `backend/requirements.txt`; create `.env` from `.env.example` with a random security key; verify and download the datasets in `data/raw`; download `cloudflared.exe` into `tools`; install the web packages and build the web app; train the models only if `models/` is empty (about 6 minutes; trained models are included)"],
             ["2", "`venv\\Scripts\\python scripts\\check_env.py` (optional)", "Checks every key and connection; Telegram and Gmail settings are optional and go in `.env`"],
             ["3", "`run.bat`", "Starts the API (port 8202), the dashboard (port 5202), the tunnel and the ESP32 simulator, shows an HTTPS phone link and a QR code under Connect a phone, and opens the browser. Options: `--no-tunnel`, `--no-simulator`, `--no-build`, `--no-browser`, `--stop`"],
             ["4", "Sign in as a demo user", "On first start the demo accounts are created and about 15,601 sample readings from 16 Cork traces are replayed in the background (tagged \"Sample\")"],
             ["5", "Admin: Settings, Demo thresholds", "Shortens the detection rule (4 readings, 10 min window, 2 min persistence, 3 readings to verify) so a complaint can be shown in minutes"],
             ["6", "Phone: scan the QR code in Chrome", "Turn Wi-Fi off and Location on, register the phone, tap Start measuring"],
             ["7", "`venv\\Scripts\\python -m pytest`", "61 backend tests (61 passed in 16.04 s in this session)"],
             ["8", "`venv\\Scripts\\python ml\\train_all.py`", "Retrain all three models (about 6 minutes)"]],
            "Installation and execution", widths=[0.07, 0.33, 0.6], font=8.5)
    d.table([["Account", "E-mail", "Role", "Can additionally use"],
             ["Field user", "user@signalscout.demo", "user", "Phone probe, map, report a problem, own complaints"],
             ["Engineer", "engineer@signalscout.demo", "engineer", "Operator desk"],
             ["Admin", "admin@signalscout.demo", "admin", "Settings, Users"]],
            "Demo accounts (all have the password Scout@2026)", widths=[0.15, 0.33, 0.12, 0.4], font=9.5)
    d.p("**Demo scenario and what it shows.** Phones need an HTTPS address for GPS, so the scenario below was run by `scripts/docs/demo_scenario.py` with Playwright and Chrome on 2026-10-31 under the demo thresholds. "
        "**It is an emulated phone session, not a field trial**: scripted GPS positions near 17.385, 78.487, the connection switched off and on in the browser, requests carrying an Airtel-range address so the operator is detected from the IP. The probe, API, "
        "classifier, zone engine and desk are the real code. Because the phone and server share one PC, the round trip was 1 to 4 ms and the download 800 to 1,600 Mbps: those values describe localhost, not a mobile network. Only the Strong/Dead logic and the lifecycle are demonstrated.")
    d.table([["Time (UTC)", "Event"],
             ["12:19:09", "First phone reading: Strong, Airtel, 100 % confidence; 18 readings online"],
             ["12:20:39", "Connection switched off about 480 m south-west: 28 queued Dead readings over about 2 min 15 s (one every 5 s)"],
             ["12:22:58.93", "Connection back: one batch of 28 accepted (oldest reading time 12:20:39.9, 0 duplicates, 0 rejected)"],
             ["12:22:58.96", "Complaint SS-2026-000043 detected (28 of 29 readings Weak or Dead within 10 min), 0.03 s after the batch"],
             ["12:22:59.52", "Registered: persistence judged on reading times; evidence frozen with 28 readings, 100 % Dead, nearest measured strong spot 529 m NE"],
             ["12:23:24.7 - 12:23:31.1", "Acknowledged, in progress, resolved (note: \"Antenna tilt corrected on sector 2 (demonstration entry)\")"],
             ["12:23:45.7", "Verified automatically: 3 of 3 new readings Strong, 14.6 s after the resolve"],
             ["12:23:50", "Defect: a second complaint (SS-2026-000044) registered for the same zone from the stale window"]],
            "End-to-end demo scenario (emulated phone, complaint SS-2026-000043)", widths=[0.2, 0.8], font=9)
    d.p("The notification queue held 5 pending e-mail rows and no Telegram rows, because every Gmail attempt failed (connection unexpectedly closed) and the Telegram bot was not linked to a chat, so delivery was not shown. The ESP32 firmware was compiled (per `docs/09_TESTING.md`) but not run on hardware here; "
        "complaints SS-2026-000041 and 000042 came from the Python simulator nodes. The phone reported no console errors.")
