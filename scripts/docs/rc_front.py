"""Front-matter content for the SignalScout documents: abbreviations, the abstract, the keywords and the novelty section.

Every figure comes from docs/REPORT_FACTS.md. References are numbered as in doc_common.REFERENCES ([1] = Maghrabi).
"""
from __future__ import annotations

ABBREVIATIONS = [
    ("API", "Application Programming Interface"), ("ASN", "Autonomous System Number"), ("BLE", "Bluetooth Low Energy"),
    ("CQI", "Channel Quality Indicator"), ("CSV", "Comma-Separated Values"), ("DFD", "Data-Flow Diagram"),
    ("ECE", "Expected Calibration Error"), ("ER", "Entity-Relationship"), ("GP", "Gaussian Process"),
    ("GPR", "Gaussian Process Regression"), ("GPS", "Global Positioning System"), ("GSM", "Global System for Mobile Communications"),
    ("H3", "Hexagonal hierarchical geospatial index (Uber)"), ("HTTP(S)", "Hypertext Transfer Protocol (Secure)"),
    ("IDW", "Inverse Distance Weighting"), ("IoT", "Internet of Things"), ("JSON", "JavaScript Object Notation"),
    ("JWT", "JSON Web Token"), ("LTE", "Long-Term Evolution (4G)"), ("MAE", "Mean Absolute Error"),
    ("ML", "Machine Learning"), ("MLP", "Multi-Layer Perceptron"), ("MQTT", "Message Queuing Telemetry Transport"),
    ("PWA", "Progressive Web App"), ("REST", "Representational State Transfer"), ("RF", "Random Forest"),
    ("RMSE", "Root Mean Square Error"), ("RSCP", "Received Signal Code Power"), ("RSRP", "Reference Signal Received Power"),
    ("RSRQ", "Reference Signal Received Quality"), ("RSSI", "Received Signal Strength Indicator"),
    ("SINR", "Signal-to-Interference-plus-Noise Ratio"), ("SMS", "Short Message Service"), ("SMTP", "Simple Mail Transfer Protocol"),
    ("SSE", "Server-Sent Events"), ("TRAI", "Telecom Regulatory Authority of India"), ("UI", "User Interface"),
    ("UML", "Unified Modeling Language"), ("XGBoost", "Extreme Gradient Boosting"), ("3GPP", "3rd Generation Partnership Project"),
]

ABSTRACT = [
    "Weak signal, dropped calls and slow data are usually reported to the operator by customers who must notice the fault, "
    "find where it happens and describe it. Coverage studies in the literature predict signal strength but stop at "
    "prediction, and the base paper, an Internet-of-Things intrusion detector built on a Random Forest, supplies a "
    "data-collection and classification pipeline for a different problem.",
    "SignalScout is one FastAPI service with a SQLite database and a React web application. A phone opened in Chrome measures "
    "round-trip time, loss, download and upload speed and position, queues readings offline and syncs them later; optional "
    "ESP32 nodes and a simulator post the same kind of readings. Each reading is classified Strong, Weak or Dead and grouped "
    "into hexagonal zones per operator. A zone that stays bad becomes a complaint with frozen evidence, an engineer works it "
    "through a lifecycle, and new readings verify the fix or reopen it. A Gaussian process suggests the nearest likely-strong "
    "spot. The models were trained on public Irish 4G drive tests.",
    "On 20 held-out traces the PyTorch zone classifier reached 83.5% accuracy and 0.827 macro-F1; over five "
    "re-splits of the 135 traces its mean macro-F1 was 0.783 +/- 0.033, and the headline split was the "
    "best of the five. The Gaussian process gave a signal-level error of 6.34 dB in spatial cross-validation against 6.83 dB for "
    "inverse distance weighting. In an emulated phone session on one PC a complaint was registered 0.6 s after the offline "
    "batch arrived and was verified automatically, and the same run exposed a defect: a fixed zone re-complained from stale "
    "readings. There was no field trial, the labels are rule-derived, notification delivery was not demonstrated, and the "
    "MQTT, Spring Boot, PostgreSQL and SMS-gateway components named in the batch documents were not built.",
]
KEYWORDS = "Keywords: mobile network coverage, dead-zone detection, complaint automation, signal-quality classification, Gaussian process, crowdsourced measurement, offline-first."


def novelty(d):
    d.h2("Novelty Compared with the Base Paper")
    d.p("The base paper [1] (Maghrabi, IEEE Access, 2024) detects network intrusions in IoT traffic: a Random Forest is trained on "
        "UNSW-NB15 records after min-max scaling, label encoding, a Pearson correlation filter and resampling, and is compared "
        "with decision tree, AdaBoost, Bernoulli naive Bayes, k-nearest neighbours and logistic regression. SignalScout keeps "
        "the general shape of that work, IoT data collection followed by a learned classifier compared against baselines, and "
        "applies it to a different task: grading the quality of mobile service at a place. The table lists what differs.")
    d.table([["Element", "Base paper [1]", "SignalScout (this project)"],
             ["Task", "Six-class intrusion detection (Normal, Generic, Exploits, Fuzzers, DoS, Reconnaissance)", "Three-class signal quality (Strong, Weak, Dead), then zone detection and complaint handling"],
             ["Data", "UNSW-NB15, 257,673 records, 44 features", "Irish 4G drive tests, 173,366 cleaned rows from 135 traces; phone and ESP32 readings in the live system"],
             ["Model", "Random Forest, chosen after comparison", "PyTorch MLP chosen; Random Forest and XGBoost compared; Gaussian process for better-signal prediction"],
             ["Class imbalance", "Random over- and under-sampling", "Class-weighted loss; no resampling"],
             ["Evaluation", "Random 80/20 split; accuracy, precision, recall, F1", "Splits grouped by drive-test trace, 5-fold grouped cross-validation, a held-out test, five re-splits, calibration, error analysis"],
             ["Reported result", "Accuracy 90.17% unbalanced; 98.83% with random oversampling; 81.66% with undersampling", "Accuracy 83.5%, macro-F1 0.827 on the held-out traces; mean macro-F1 0.783 +/- 0.033 over five splits"],
             ["Beyond the classifier", "Not covered; real-time detection listed as future work", "Ingest service, hexagonal zones, complaint lifecycle, evidence, automatic verification, offline-first phone, operator desk"]],
            "What differs from the base paper", widths=[0.17, 0.38, 0.45], font=9.5)
    d.p("**What is new in this project.** The contribution is the system and the way it was evaluated, not a new learning method. "
        "First, detection is tied to a complaint: a zone is registered only after a sliding-window rule has seen enough bad readings "
        "for long enough, the evidence is frozen with the complaint, and later readings verify or reopen it. Second, the phone "
        "client works offline and replays its queue in an idempotent batch, which the end-to-end run showed with 28 queued readings. "
        "Third, the evaluation is stricter than a random split: whole drive-test traces are held out, the score is repeated over "
        "five re-splits, and the study reports that the headline 0.820 is the highest of the five and that the MLP's mean edge over "
        "Random Forest (0.783 against 0.779) is smaller than the spread between splits. Fourth, the report records the defects the "
        "run exposed rather than hiding them.")
    d.p("**What is not new.** The Random Forest, XGBoost, MLP and Gaussian process are standard methods [12], [13], [14], [17]. "
        "The training data are a public dataset [10], [11] and the Strong, Weak and Dead labels are rules over 3GPP-style ranges, "
        "so the classifier learns to reproduce a rule when some of its inputs are missing. Crowdsourced coverage analysis and "
        "weak-spot detection already exist [8], and a regulator's apps already collect speed, latency and call-quality reports from "
        "users [36]. The accuracy figures of the base paper and of this project must not be ranked against each other, because the "
        "classes, data and splits differ. The Maghrabi pipeline is adopted only loosely: this project did not use its resampling, "
        "and it did not choose a Random Forest as its classifier.")
