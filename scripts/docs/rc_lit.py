"""Chapter 2 content for SignalScout: literature survey, base-paper analysis, related work, datasets and algorithms, gap.

Only papers recorded in docs/LITERATURE_NOTES.md are cited, and only for what that file says they did. Numbers refer to
doc_common.REFERENCES: [1] Maghrabi (base paper), [2] Zaboub, [3] Tarhuni, [4] Benisha, [5] Yang, [6] Fauzi, [7] Jorgensen, [8] Wong,
[9] Li, [10]/[11] Raca (paper/dataset), [12] Breiman, [13] Chen, [14] Paszke, [15] Loshchilov, [16] Guo, [17] Rasmussen, [18] Stein,
[19] Pedregosa, [20] H3, [21] 3GPP TS 36.214, [23] ITU-T G.114, [34] Patna dataset, [35]/[36] TRAI, [37] Sommers, [38] Mobilyzer, [39] Sonntag.
"""
from __future__ import annotations


def sec_lit_overview(d):
    d.h2("Overview of the Literature Survey")
    d.paras(
        "The batch literature-survey file lists five papers: the base paper [1] and four studies of signal-strength prediction [2]-[5]. "
        "The batch abstract also names Gaussian process regression and Random Forest, which are the subject of a sixth paper [6]. "
        "This survey adds three further research papers that bear directly on the project [7]-[9], two dataset references [10], [11], "
        "the method papers behind the algorithms used [12]-[19], and measurement and regulatory sources [35]-[39].",
        "The survey asks of each work what task it solves, what data and method it uses, and whether it goes beyond prediction to "
        "detection, complaint handling or verification.",
        "**How far each source was verified.** The base paper, the three archived papers [7]-[9], the 3GPP TS 36.214 specification and the TRAI "
        "consultation paper were read as full text; the ITU-T recommendation was read through its summary page. For the four batch survey papers [2]-[5] and for [6], only bibliographic records and abstract "
        "summaries could be opened, so this report describes them only at the level of their abstracts and quotes no numbers from "
        "them except where stated as reported by a summary.")


def sec_base_paper(d):
    d.h2("Base Paper Analysis")
    d.p("The base paper is L. A. Maghrabi, \"Automated network intrusion detection for Internet of Things: Security enhancements\", "
        "IEEE Access, vol. 12, pp. 30839-30851, 2024 [1]. It was received on 19 January 2024 and published on 23 February 2024. "
        "The batch file states that the project adopts the IoT data-collection and Random Forest classification pipeline of this "
        "paper and applies it to mobile signal-quality zones with automated complaint registration.")
    d.h3("Problem, data and method")
    d.p("The paper addresses intrusion detection in IoT networks, where devices are numerous and weakly protected. It uses the "
        "UNSW-NB15 data set (Kaggle copy): 257,673 records, of which 93,000 are normal and 164,673 attacks, with 44 features. Six "
        "classes are kept: Normal, Generic, Exploits, Fuzzers, DoS and Reconnaissance. The pipeline applies min-max scaling and "
        "label encoding, removes highly correlated features with a Pearson filter at a threshold of 0.98 (which drops `dloss` and "
        "`ct_ftp_cmd`), balances the classes by random over- or under-sampling, and splits the data 80/20. A Random Forest is "
        "compared with decision tree, AdaBoost, Bernoulli naive Bayes, k-nearest neighbours and logistic regression.")
    d.h3("Reported results")
    d.table([["Setting", "Result reported in [1]"],
             ["Unbalanced data, Random Forest", "Accuracy 90.17%, precision 90.14%, recall 90.17%, F1 90.14%; 7.34% above the paper's state-of-the-art baseline (Sharma et al.)"],
             ["Random oversampling", "98.83% (abstract); 98.77% (Section IV)"],
             ["Random undersampling", "81.66%"],
             ["Training time", "307.3 s with the correlation filter and 321.6 s without (4.3% less)"]],
            "Results reported by the base paper [1]", widths=[0.32, 0.68], font=9.5)
    d.h3("Strengths and limits")
    d.p("The paper is a clearly described pipeline on a public data set, with the finding that removing two redundant "
        "features shortens training by 4.3% (307.3 s against 321.6 s). Its stated limits are that only six classes are kept, only one "
        "data set is used, and the best figure comes from resampling. Whether the oversampling was applied before the split, which "
        "could leave duplicates of training records in the test set, is not stated in the paper; we neither assert nor rule it out. "
        "Its conclusion lists as future work a real-time Random Forest model that detects intrusions in IoT networks. That "
        "sentence is the link to this project: SignalScout is a real-time, IoT-fed classifier, applied to service quality rather "
        "than security.")
    d.h3("Adopted and different")
    d.table([["Aspect", "Adopted from [1]", "Different in SignalScout"],
             ["Data source", "Data collected from IoT devices feed a learned classifier", "Phone and ESP32 readings in the live system; Irish LTE drive tests for training"],
             ["Features", "A feature pipeline before the classifier", "24 engineered features (rolling medians, availability flags, range bands); device profiles with metrics blanked"],
             ["Class imbalance", "Handled explicitly", "Class-weighted loss instead of resampling"],
             ["Models", "Several classifiers compared with baselines", "MLP chosen, Random Forest and XGBoost compared; the Random Forest scored within the fold spread of the MLP"],
             ["Metrics", "Accuracy, precision, recall, F1", "Also macro-F1, per-class scores, calibration (ECE), error analysis"],
             ["Evaluation split", "Random 80/20", "Grouped by drive-test trace; 5-fold grouped cross-validation; held-out traces; five re-splits"],
             ["Task", "Six-class intrusion detection", "Three-class signal quality, zone detection and complaint lifecycle"],
             ["System around the model", "Not covered", "Ingest, zones, complaints, verification, offline-first operation"]],
            "Base paper compared with SignalScout", widths=[0.17, 0.34, 0.49], font=9.5)
    d.p("The accuracy figures must not be ranked against each other (90.17% and 98.83% in [1], 83.5% here): the classes, the data and "
        "the splits differ, and a trace-grouped split is a harder test than a random one.")


_RELATED_ROWS = [
    ["[6] Fauzi et al., 2022", "RSRP prediction", "More than 20 algorithms in 6 families compared", "Drive-test data", "No", "GPR most accurate; Random Forest recommended"],
    ["[5] Yang et al., 2024", "5G RSRP prediction", "Random Forest; online coverage estimator", "5G drive tests, Putrajaya and UKM", "No", "Tool for planners; no numbers in the abstract"],
    ["[4] Benisha, Bai, 2024", "RSS prediction for multiband antennas", "Multiple linear regression", "Simulated; Wi-Fi RSS for validation", "No", "Antenna-design focus"],
    ["[3] Tarhuni et al., 2023", "Ground-level coverage from UAV data", "Neural network; 4 coverage grades", "Drone measurements at 12 campus sites", "No", "Four quality grades, like Strong/Weak/Dead"],
    ["[9] Li et al., 2025", "Low-altitude RSRP prediction", "Disentangled representation network", "UAV tests, Nanchang", "No", "Needs base-station parameters"],
    ["[2] Zaboub et al., 2023", "Signal-strength interpolation", "GAN", "Public outdoor data", "No", "Fills gaps between sparse points"],
    ["[7] Jorgensen, 2026", "Throughput prediction in private 5G", "Gaussian process regression", "Robot campaign, about 7,000 valid samples", "No", "GPR cuts MAE by about two thirds against a simulator"],
    ["[8] Wong et al., 2025", "Coverage and weak spots from crowdsourced data", "One-class SVM per tower", "Synthetic set from UK phone data", "No", "F1 0.01 to 0.22"],
    ["[37] Sommers, Barford, 2012", "Cellular and Wi-Fi performance", "Analysis of crowd-sourced speed tests", "More than 3 million tests, 15 metro areas", "No", "Better sub-regions inside a metro area"],
    ["[36] TRAI MySpeed, MyCall", "User speed tests and call feedback", "App-based reports", "User reports", "Feedback, not a lifecycle", "Current app descriptions only"],
    ["SignalScout", "Service-quality zones and complaints", "MLP, Gaussian process, zone rules", "Phone/ESP32 readings; Irish drive tests for training", "Yes", "This project"],
]


def sec_related(d):
    d.h2("Related Work")
    d.p("The works below are grouped by theme; the table at the end compares them on the points that matter to this project.")
    d.h3("Signal-strength prediction with machine learning")
    d.p("Fauzi et al. [6] compared six families of regression model, more than 20 algorithm types in all, for received-signal "
        "prediction. Their abstract reports Gaussian process regression as the most accurate, followed by tree ensembles, and "
        "recommends a Random Forest ensemble as the most practical when training time is counted. Yang et al. [5] extend this to 5G in "
        "smart-city settings, validating established models on drive tests from Putrajaya and UKM in Malaysia and building an online "
        "coverage estimator. Benisha and Thulasi Bai [4] relate antenna parameters to received signal strength with multiple linear "
        "regression, the weakest match to this project. Tarhuni et al. [3] used a drone to measure signal a few metres above ground at "
        "12 campus sites and trained a neural network to place locations in four coverage grades; the summaries available to us report "
        "accuracies near 97%, which we could not check against the paper page. Li et al. [9] predict low-altitude RSRP from "
        "base-station parameters, which a phone cannot see, and report an MAE of about 5 dB on a real network. Zaboub et al. [2] "
        "interpolate missing signal values with a generative adversarial network. As far as the abstracts we read show, none of these "
        "registers a complaint, tracks one, or verifies a repair.")
    d.h3("Gaussian processes for measurement-based prediction")
    d.p("Jorgensen [7] measured an Ericsson private 5G network in a KTH hall with a robot (about 7,000 valid samples at about 900 "
        "locations) and compared a ray-tracing simulator with Gaussian process regression. The simulator over-predicted throughput at "
        "92.4% of locations; the Gaussian process removed the bias and cut MAE and RMSE by about two thirds. The author notes that the "
        "site is a best case and that data-driven methods need substantial data and adapt slowly. The paper supports fitting a Gaussian "
        "process directly to measurements, and its finding that signal level alone does not guarantee good end-to-end performance "
        "supports reporting speed and latency beside signal level.")
    d.h3("Crowdsourced coverage and weak-spot detection")
    d.p("Wong, Freeman and Feehily [8] model coverage per tower with a one-class SVM, one model per signal-level band, and apply the "
        "method to crowdsourced service-loss reports to find weak spots. On a synthetic set based on UK phone measurements (more than "
        "4,000 towers) their F1 scores are 0.01 to 0.22, always above a convex-hull baseline but low in absolute terms. They list "
        "uneven sampling density, device heterogeneity and GPS error as challenges. This is the closest work in spirit, since it treats "
        "missing service as evidence; its output is for network planners, not a complaint.")
    d.h3("Measurement from user devices, and the regulator's view")
    d.p("Sommers and Barford [37] analysed more than three million crowd-sourced speed tests from 15 metropolitan areas and found "
        "sub-regions with consistently better performance inside a metro area. Mobilyzer [38] is a library that apps embed to run "
        "controlled mobile measurements. Sonntag et al. [39], whose title says that mobile measurement is not all about signal strength, "
        "was checked only at the level of its bibliographic record. TRAI's apps [36] run speed, latency, loss and jitter tests "
        "(MySpeed) and collect call ratings and call-drop reports (MyCall); its consultation paper [35] shows the regulator works with "
        "area averages.")
    d.table([["Work", "Task", "Method", "Data", "Complaint lifecycle", "Note"]] + _RELATED_ROWS,
            "Related work compared with SignalScout", widths=[0.16, 0.17, 0.17, 0.18, 0.11, 0.21], font=8.5)


def sec_lit_algorithms(d):
    d.h2("Datasets and Algorithms Used in the Literature and in SignalScout")
    d.h3("Datasets")
    d.table([["Data set", "Used by", "Content", "Note"],
             ["UNSW-NB15 (Kaggle copy)", "Base paper [1]", "257,673 records, 44 features, six classes kept", "Network traffic, not radio data"],
             ["4G LTE drive tests [10], [11]", "SignalScout (training, sample data)", "135 traces from two Irish operators, one row per second, 174,523 raw rows; 173,366 after cleaning", "Zenodo record states CC BY 4.0; the Kaggle copy used here was not verifiable, and the project manifest records CC BY-SA 4.0"],
             ["Cellular Network Analysis (Patna) [34]", "SignalScout (consistency check)", "16,829 rows, 20 localities, 3G to 5G, signal level only", "Author, size and licence not verified on the page; used only to check agreement with the label ranges"],
             ["Synthetic UK phone-based set", "Wong et al. [8]", "More than 4,000 towers", "Synthetic"]],
            "Datasets in the literature and in this project", widths=[0.22, 0.2, 0.32, 0.26], font=9)
    d.p("The training data are Irish drive tests recorded once per second on moving vehicles and pedestrians, so they cannot show how "
        "a stationary phone in an Indian town behaves.")
    d.h3("Algorithms and software")
    d.table([["Method", "Role in SignalScout", "Measured result"],
             ["Random Forest [12]", "Compared classifier; base-paper model", "Held-out macro-F1 0.809; within the fold spread of the MLP"],
             ["XGBoost [13]", "Compared classifier; radio-condition estimate from speed tests", "Held-out macro-F1 0.811; the speed-test estimate has 49.3% accuracy per test"],
             ["Multi-layer perceptron, PyTorch [14], AdamW [15]", "Zone classifier (24-64-32-3)", "Held-out macro-F1 0.819 (mean of four profiles); 0.827 on all rows"],
             ["Temperature scaling [16]", "Calibration of the MLP", "ECE 0.034 to 0.008"],
             ["Gaussian process, Matern kernels [17], [18]; scikit-learn [19]", "Better-signal prediction", "RSRP RMSE 6.34 dB against 6.83 dB for inverse distance weighting"],
             ["H3 hexagonal index [20]", "Zones at resolution 9, about 0.1 km2", "Used by the zone engine and the map"],
             ["Documented ranges [21]", "Labels and baseline", "Ranges on reported metrics: held-out macro-F1 0.666 (mean of four profiles)"]],
            "Algorithms used in SignalScout", widths=[0.3, 0.33, 0.37], font=9)
    d.p("The label ranges follow the 3GPP definition of the measured quantities, for example RSRP as the linear average of the power of "
        "the resource elements that carry cell-specific reference signals [21]; the numeric cut-offs (for LTE, RSRP at or above -100 dBm is "
        "Strong and below -115 dBm is Dead) are design choices of this project, not values from the specification. The phone "
        "rules use a round-trip limit of 400 ms. The ITU-T G.114 recommendation [23] gives 400 ms as a planning ceiling for one-way "
        "delay, so applying it to a round trip is a rule of thumb of this project and not a standard. The Matern kernel family used for the Gaussian process is the subject of Stein's book on "
        "spatial interpolation [18]; the page-level source of the kernel formula was not checked.")


def sec_lit_strengths(d):
    d.h2("Strengths and Limitations of Existing Work")
    d.table([["Theme", "Strengths", "Limitations"],
             ["Signal prediction [2]-[6], [9]", "Accurate maps from sparse drive tests; careful model comparison [6]", "Prediction only; drive tests are periodic; some need operator-side parameters or special equipment"],
             ["Gaussian process fitting [7]", "Removes simulator bias; gives uncertainty", "One indoor site; needs measurement data"],
             ["Crowdsourced weak spots [8]", "Treats missing service as evidence", "F1 below 0.23 on synthetic data; sampling bias; no action on the result"],
             ["User-device measurement [36]-[38]", "Many tests; areas inside a city can be told apart", "User-initiated tests; no per-place complaint or repair check"],
             ["Base paper [1]", "Clear pipeline, public data, several baselines", "Different task; resampling; random split; no system around the model"]],
            "Strengths and limitations of existing work", widths=[0.24, 0.38, 0.38], font=9.5)
    d.p("Two limits recur. Reported accuracy depends on how the test set is chosen, and random splits of correlated measurements are "
        "optimistic, so this project reports trace-grouped splits and the variation between them. And measurement is separated from "
        "action: maps are produced, but turning a persistent bad place into a tracked complaint is left to a person.")


def sec_gap(d):
    d.h2("Research Gap")
    d.p("The batch literature survey states the gap as follows: coverage studies predict signal strength with machine-learning models such "
        "as Gaussian process regression and Random Forest but stop at prediction, with no real-time detection, offline support or "
        "automated complaint lifecycle. The works surveyed in this chapter are consistent with that statement. We found none, among the "
        "records we could read, that connects a stream of user measurements to a registered complaint and checks the fix.")
    d.p("The table lists the parts of the gap and what the code of SignalScout does about each, including where it does not close it.")
    d.table([["Gap in the literature", "What SignalScout implements", "What remains open"],
             ["No real-time detection", "Readings are classified on arrival; a zone rule detects a bad zone in a sliding window and registers it after a persistence time", "Rule thresholds are not tuned on field data; the bad-share threshold is the most sensitive setting"],
             ["No offline support", "IndexedDB queue and background sync on the phone; better-signal from saved spots; cached dashboard", "Tested in an emulated session; ESP32 buffer untested on hardware"],
             ["No automated complaint lifecycle", "Complaints with frozen evidence, assignment, notes, timeline, automatic verification and reopening", "Delivery to the desk by Telegram or Gmail not demonstrated; no operator integration; stale-window defect"],
             ["Prediction without a place-level suggestion", "Gaussian-process nearest-strong-spot suggestion with distance and bearing", "Barely better than inverse distance weighting for download speed"],
             ["Weak evaluation of crowdsourced data", "Trace-grouped splits, five re-splits, calibration and error analysis", "No validation on Indian field data"]],
            "Research gap and what the code fills", widths=[0.25, 0.4, 0.35], font=9.5)
