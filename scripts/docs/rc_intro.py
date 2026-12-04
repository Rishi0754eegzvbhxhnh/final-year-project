"""Chapter 1 content for SignalScout: domain, motivation, problem, need, objectives, scope, contributions, limitations, organisation.

Every figure comes from docs/REPORT_FACTS.md. References are numbered as in doc_common.REFERENCES.
"""
from __future__ import annotations

from doc_common import PRODUCT


def sec_domain(d):
    d.h2("Introduction to the Project Domain")
    d.paras(
        "Mobile connectivity carries calls, payments, schooling and emergency contact. When service fails, the people affected know "
        "the place well: a market, a bus stand, the back rooms of a health centre. The people who could fix the fault usually do not. "
        "The domain of this project is **measured mobile service quality and the handling of its faults**. It sits between "
        "three established areas: network measurement from user devices [37], [38], prediction of signal strength with machine "
        "learning [2], [3], [5], [6], and complaint management for a service provider.",
        "The batch documents describe the idea as an IoT-driven system: a low-cost device collects signal readings with a location, "
        "a learning service grades each place as Strong, Weak or Dead, and complaints are registered and followed automatically. "
        "The base paper [1] belongs to the neighbouring field of IoT security. It builds a Random Forest classifier over network "
        "data, which is the kind of learned classifier on collected IoT data that this project reuses for a different problem.",
        f"**{PRODUCT}** is the system built in this project. A phone opened in Chrome, or an ESP32 node, supplies readings. A "
        "service classifies each reading, groups readings into hexagonal zones of about 0.1 km2 per operator [20], and "
        "turns a zone that stays bad into a complaint with its evidence. An engineer works the complaint on a desk, and new "
        "readings from the zone confirm the fix or reopen the complaint. A Gaussian process [17] suggests where signal is probably "
        "better nearby. The whole system runs on one Windows PC with free software.",
        "One point of wording must be made at the outset. The batch documents also name Raspberry Pi boards, GSM sensors, MQTT, "
        "Spring Boot, PostgreSQL and an SMS gateway. None of these was built. What was built and measured is a FastAPI service, "
        "a SQLite database and a React web application, and the difference is stated again wherever it matters.")


def sec_motivation(d):
    d.h2("Background and Motivation")
    d.paras(
        "The batch introduction observes that weak signals, call drops and slow internet remain common, especially in rural and "
        "underserved regions. Quality of service is also a regulatory matter. A 2015 consultation paper of the Telecom Regulatory "
        "Authority of India (TRAI) [35] restates a 2009 regulation that set a monthly call-drop benchmark and notes that the figure is "
        "computed on a \"pan-LSA\" basis, so that \"averages may not give the full picture\". We did not check whether that "
        "benchmark is still in force. The point that matters here is the one the paper makes: an average over a large area hides "
        "the particular place where service fails.",
        "Three weaknesses of the usual process motivated the project. First, a complaint depends on a person who notices the "
        "problem, remembers it and describes it; \"no network near the market\" gives an engineer no position, time, operator or "
        "measurement. Second, operators measure by periodic drive tests, which show the road at one moment. Third, a complaint "
        "is closed when someone says it is fixed, not when service is measured to be fixed. Measurement from users' own devices "
        "is an old idea. Sommers and Barford analysed more than three million crowd-sourced speed tests in 15 metropolitan areas and "
        "found sub-regions with consistently better performance inside a metro area [37]; Mobilyzer proposed a library that apps "
        "embed to run controlled mobile measurements [38]. TRAI offers two apps, MySpeed and MyCall, for speed and call-quality "
        "reports [36]. What those do not describe is the step after measurement: turning a persistent bad place into a "
        "complaint and checking the repair.",
        "A phone browser cannot read signal strength in dBm, so the phone probe measures what the customer gets: round-trip "
        "time, loss, and download and upload speed. This reflects network load as well as coverage, which suits a complaint about "
        "service but limits what the probe can say about the radio cause.")


def sec_problem(d):
    d.h2("Problem Statement")
    d.p("The batch problem statement lists four weaknesses: weak signals and call drops persist, especially in rural and semi-urban "
        "areas; users must notice problems and register complaints manually; complaints lack accurate technical and location "
        "details; and existing machine-learning studies only predict coverage, without real-time detection or complaint automation.")
    d.p("Stated as the problem this project solves: **given a stream of service measurements from phones and sensor nodes, "
        "decide which places have persistently poor mobile service, register a complaint for each with evidence an engineer can "
        "act on, follow it through to resolution, and check from new measurements that the fix worked.** Sub-problems are to "
        "classify one reading as Strong, Weak or Dead even when some radio metrics are missing, to keep working when the "
        "connection is down, and to point a user to nearby better signal.")


def sec_need(d):
    d.h2("Need for the Proposed System")
    d.bullets([
        "**A complaint needs evidence.** A registered complaint should carry the readings, times, operator, map position and a "
        "summary, so that nobody has to ask the reporter to describe the fault.",
        "**Faults are local.** A place-level view, per operator, shows what an area average hides [35], [37].",
        "**Reports should not depend on a person noticing.** Continuous measurement from phones and sensors can raise the "
        "complaint after the zone has stayed bad for a set time.",
        "**A fix must be checked.** Closing a complaint on a statement leaves the reporter with no assurance; new readings can "
        "verify it, or reopen it.",
        "**Prediction alone is not enough.** The coverage-prediction studies surveyed in Chapter 2 [2]-[6] estimate signal "
        "strength; none of them, as far as their records show, registers or tracks complaints.",
    ])


def sec_objectives(d):
    d.h2("Objectives")
    d.p("The project has six objectives, taken from the batch objectives document. Each is followed by what was delivered and where "
        "the measured outcome is reported (Chapter 8 compares all six with the results).")
    d.numbered([
        "**Collect RSSI, SINR, latency and GPS data continuously using ESP32 and smartphone APIs.** Delivered in part. The phone probe "
        "measures round-trip time, jitter, loss, download and upload speed and GPS; a browser cannot read RSSI or SINR. ESP32 firmware was compiled but not run on hardware; "
        "a simulator posts the same format. Outcome: Chapters 7 and 8.",
        "**Classify signal zones as Strong, Weak or Dead using machine learning.** Delivered. PyTorch MLP, 83.5% accuracy and 0.827 "
        "macro-F1 on 81,859 held-out rows; mean macro-F1 0.783 over five re-splits. Outcome: Chapter 8, model results.",
        "**Recommend nearby locations with better signal.** Delivered. A Gaussian process gives an RSRP error of 6.34 dB in spatial "
        "cross-validation against 6.83 dB for inverse distance weighting; the live suggestion has a median latency of 34.2 ms. "
        "Outcome: Chapter 8, model results.",
        "**Register complaints automatically for weak or dead zones via SMS gateway or REST API.** Delivered in part. Complaints are "
        "registered automatically inside the system's own database, 0.6 s after the offline batch arrived in the end-to-end run. "
        "There is no SMS gateway and no operator REST integration; the desk is notified by Telegram and Gmail, and delivery was "
        "not demonstrated. Outcome: Chapter 8, end-to-end run.",
        "**Track complaints from detection to resolution on a dashboard.** Delivered. The lifecycle runs from detected to verified with "
        "a timeline and evidence; automatic verification took 14.6 s after the resolve in the demonstration (demo thresholds). A "
        "defect was found: the zone re-complained from stale readings five seconds later. Outcome: Chapter 8, end-to-end run.",
        "**Support offline-first operation during power or internet outages.** Delivered for the phone (IndexedDB queue, background "
        "sync, better-signal from saved spots) and the dashboard cache; 28 queued readings were accepted in one batch with no "
        "duplicates. The ESP32 buffer is untested on hardware. Outcome: Chapter 8, end-to-end run.",
    ])


def sec_scope(d):
    d.h2("Scope of the Project")
    d.h3("In scope")
    d.bullets([
        "A phone field probe (installable web app) that measures service, queues readings offline and syncs them; an ESP32 node "
        "firmware and a simulator.",
        "Classification of each reading as Strong, Weak or Dead with a confidence; hexagonal zones per operator; a live coverage map.",
        "A Gaussian-process better-signal suggestion, online and from saved spots offline.",
        "A zone engine that detects, registers, dismisses, verifies and reopens complaints, with frozen evidence.",
        "An operator desk, analytics, a model-performance page, user, device and settings administration, and email and Telegram "
        "notifications through a retrying queue.",
        "Models trained on a public drive-test dataset and evaluated on held-out traces; a documented API of 62 routes.",
    ])
    d.h3("Out of scope")
    d.bullets([
        "MQTT, Spring Boot, PostgreSQL, Raspberry Pi hardware, GSM sensors, an SMS gateway and any operator REST integration.",
        "Reading signal strength from a phone browser; the probe cannot do it.",
        "A field trial on real mobile networks, validation on Indian field data, and sending any complaint to a real operator.",
        "Scale beyond one PC and one SQLite file; load and concurrency testing.",
    ])
    d.h3("Assumptions")
    d.bullets([
        "The phone keeps its screen on while measuring and gives location permission; HTTPS is needed for browser GPS, supplied "
        "by a Cloudflare quick tunnel.",
        "The operator can be taken from the phone's internet address; readings over Wi-Fi are excluded from mobile coverage.",
        "Rule-derived labels (3GPP-style ranges) are an acceptable stand-in for a human judgement of signal quality [21].",
    ])


def sec_contrib(d):
    d.h2("Key Contributions")
    d.numbered([
        "**An end-to-end system** from measurement to verified fix in one service of 62 routes, 10 database tables and a React "
        "web application with 16 screens, built from 59 backend Python files (4,965 lines) and 85 TypeScript files (8,055 lines).",
        "**A zone classifier for incomplete radio metrics.** An MLP trained on four device profiles reaches 0.838 (no SINR or CQI), "
        "0.688 (level only) and 0.619 (RSSI only) macro-F1 in grouped cross-validation, against 0.698, 0.692 and 0.185 for fixed "
        "ranges applied to the reported metrics. With all metrics every faithful method scores 1.000 because the labels are a "
        "function of those metrics.",
        "**A complaint engine** with a sliding-window rule per zone and operator, a frozen evidence bundle, a lifecycle with "
        "timeline events, and automatic verification and reopening.",
        "**An offline-first phone probe** with idempotent batch ingest (by `client_uuid`) and a better-signal suggestion that "
        "works from spots saved on the phone.",
        "**A stricter evaluation than the base paper's**: splits grouped by trace, five re-splits, calibration (ECE 0.034 to "
        "0.008 after temperature scaling), error analysis (93.7% of errors are between adjacent classes), and a rule-sensitivity "
        "study.",
        "**Honest reporting of what the run exposed:** the stale-window re-complaint defect, the headline score being the best of five "
        "splits, a weak speed-to-radio estimate (49.3% per test), and the other gaps listed under limitations below.",
    ])
    d.p("The contributions are of engineering and evaluation. No new learning method is claimed.")


def sec_limits(d):
    d.h2("Limitations and Assumptions")
    d.p("The limitations below come from the measured evidence; Chapters 7 and 8 give the numbers.")
    d.numbered([
        "**No field trial.** All phone evidence is an emulated Android Chrome session on one PC; round-trip times of 1-4 ms and speeds of "
        "800-1,600 Mbps describe localhost. No complaint was sent to a real operator.",
        "**Training data are from another country** (Irish drive tests, operators anonymised) and have not been validated on Indian field "
        "data; the Field-validation tab needs at least 30 measured 10 m cells, and fewer exist.",
        "**Labels are rule-derived,** not human-labelled; 1.000 with all metrics holds by construction.",
        "**A phone browser cannot read signal strength.** The speed-to-radio estimate is 49.3% accurate per test, about 3 points above a "
        "tuned threshold, and is shown only as supporting evidence.",
        "**The costly error remains:** 4.9% of Dead test rows were predicted Strong, and the headline score (0.820) is the highest of five "
        "splits (mean 0.783 +/- 0.033).",
        "**Stale-window defect:** a verified zone can re-complain from old readings for up to 30 minutes at standard settings. Not fixed.",
        "**Delivery and hardware:** Telegram and Gmail delivery was not demonstrated (five email rows stayed pending); the ESP32 firmware "
        "was compiled, not run on hardware; SQLite allows one writer and no load test was run.",
        "**Complaint correctness has no ground truth:** the rule study counts complaints, not true dead zones.",
        "College, head of department, principal and academic year are not in the project files and remain placeholders.",
    ])


def sec_organisation(d):
    d.h2("Organisation of the Report")
    d.table([["Chapter", "Title", "Content"],
             ["1", "Introduction", "Domain, motivation, problem, need, objectives, scope, contributions, limitations"],
             ["2", "Literature Survey", "Base paper, related work by theme, datasets and algorithms, research gap"],
             ["3", "Feasibility Study", "Technical, economic, operational and schedule feasibility; advantages and constraints"],
             ["4", "System Requirements and Analysis", "Existing and proposed system, requirements, platform, roles"],
             ["5", "System Design", "Architecture, workflow, data-flow and UML diagrams, database, modules, user interface"],
             ["6", "Methodology and Software Implementation", "Data, preprocessing, algorithm choice, mathematics, training, application, API, security, installation"],
             ["7", "System Testing", "Strategy, unit, integration, functional, security, performance, limits of the testing"],
             ["8", "Results and Output Screens", "Model results, screens, comparison with the base paper, failures, objectives against outcomes"],
             ["9", "Conclusion", "Summary, objectives achieved, findings, applications, limitations"],
             ["10", "Future Scope", "Improvements, features, deployment, research"],
             ["", "References and Appendices", "Numbered references; important code; installation guide; additional screens"]],
            "Organisation of the report", widths=[0.1, 0.3, 0.6], font=9.5)
