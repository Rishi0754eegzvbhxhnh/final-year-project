# SignalScout: report facts

Single source of truth for the submission documents (decks, chapter documents, full report, IEEE paper).
Every number below was read from this project's own artefacts or measured on 2026-10-31. Nothing is invented.
Where something was not measured, it says so under **Gaps**.

Sources: `experiments/*/metrics.json` (trained 2026-09-22), `experiments/study/*.json` (measured 2026-10-31 by
`scripts/docs/extra_experiments.py`), a pytest run, the app running on this PC, `docs/screenshots/_scenario_log.json`,
`docs/LITERATURE_NOTES.md` (verified references).

## 1. Identity

| Item | Value |
|---|---|
| Product | SignalScout |
| Project title (batch file) | IoT-Driven Mobile Network Detection and Complaint Automation System |
| Tag line | Find dead zones. Get them fixed. |
| Batch | CSDS-B, Batch B2, Department of Computer Science and Engineering (Data Science), Section B |
| Students | MAIDAM RISHI KUMAR 23K91A67A4; KATKAM SAITEJA 23K91A6785; KAMBHAMPATI VASUDEVARA 23K91A6777; MULAKA VENKATA SASHANKAR REDDY 23K91A67C0 |
| Guide | MRS. M. SAROJINI RANI (designation not in the batch file: placeholder `[DESIGNATION]`) |
| College, HOD, principal, academic year | not in the batch files: placeholders `[COLLEGE NAME]`, `[HOD NAME]`, `[PRINCIPAL NAME]`, `[ACADEMIC YEAR]` |
| Base paper (batch file 3) | L. A. Maghrabi, "Automated Network Intrusion Detection for Internet of Things: Security Enhancements", IEEE Access, vol. 12, pp. 30839-30851, 2024, DOI 10.1109/ACCESS.2024.3369237 |
| Ports | API 8202, dashboard 5202 |

### What the batch documents say vs what was built (state this honestly)

| Batch documents (2-6) | Implemented system |
|---|---|
| ESP32 / Raspberry Pi, GSM sensors, smartphone APIs | Phone field probe (PWA in Chrome, no GSM modem access from a browser) + optional ESP32 Wi-Fi/BLE node firmware (compiled per docs/09, not run on hardware in this session) + a Python ESP32 simulator. No Raspberry Pi. |
| RSSI, SINR, latency, GPS | Phone: round-trip time, jitter, loss, download/upload speed, GPS (a browser cannot read RSSI/SINR). Radio metrics (RSRP, RSRQ, SINR, RSSI, CQI) exist only in the replayed public drive-test data and for nodes with a cellular modem. |
| MQTT / HTTP to a Python AI service; Spring Boot; PostgreSQL | HTTP(S) only (no MQTT); one FastAPI service; SQLite. No Spring Boot, no PostgreSQL. |
| Gaussian Process Regression and Random Forest | Zone classifier = PyTorch MLP (Random Forest and XGBoost were the compared candidates; RF scored within the fold spread). Gaussian Process = the better-signal predictor. XGBoost = the radio-condition estimate from speed tests. |
| Auto-register via SMS gateway or REST API | Complaints are registered inside the system's own database and the desk is notified by Telegram and Gmail SMTP (queued with retry). No SMS gateway and no operator REST API integration. |
| Offline-first | Implemented for the phone (IndexedDB queue, background sync, offline better-signal from saved spots), for ESP32 (LittleFS buffer, firmware) and for the dashboard (persisted query cache). |
| Complaint lifecycle dashboard | Implemented: detected, registered, acknowledged, in progress, resolved, verified / dismissed / reopened, with timeline, evidence and automatic verification. |

## 2. Architecture summary

One FastAPI service (port 8202) + SQLite (`data/app.db`, 10 tables) + a React web app (Vite dev server 5202; the API also serves the built app).
The web app has two faces: the dashboard (desk, admin, analytics) and the field probe (phone PWA).
Phones reach the service through a Cloudflare quick tunnel (HTTPS is required for browser GPS). ESP32 nodes (real or simulated) post compact batches with a device key.

Components: field probe (3 round trips every 5-60 s, adaptive download/upload test, IndexedDB queue, batches of up to 200, Wake Lock, saves strong spots) -
ingest service (idempotent by `client_uuid`, carrier from IP via iptoasn, classification, H3 cell resolution 9 about 0.1 km^2, publish to SSE stream, call zone engine) -
zone engine (sliding window per (cell, operator), by reading time, detect / register / dismiss / verify / reopen; sweep every 30 s) -
complaint service (lifecycle rules, timeline events, frozen evidence bundle, summary text, optional Gemini rewrite) -
notifier (queue per complaint event; retry with backoff every 15 s) -
model registry (zone classifier, radio estimate, GP loaded in-process at start-up) -
event bus (Server-Sent Events `/api/coverage/stream`).

Security: bcrypt passwords, JWT (12 h default), roles `user` / `engineer` / `admin`; devices authenticate with `X-Device-Key` (SHA-256 hash stored, key rotation); forwarding headers (carrier IP) trusted only from loopback; Pydantic range checks (3GPP ranges); `.env` git-ignored for secrets (note: `.env` is nevertheless tracked in this repo's history and modified in the working tree; it is never committed by the documentation run).

Code size (lines): backend 59 Python files 4,965; backend tests 10 files 840; ML 7 files 1,213; scripts 7 files 1,018; frontend 85 TS/TSX files 8,055; firmware 2 files 510.

Stack versions measured in the venv: Python 3.11.9, PyTorch 2.14.0+cpu, scikit-learn 1.9.1, XGBoost 3.2.0, NumPy 2.4.6, pandas 3.0.6, h3 4.5.0, FastAPI 0.141.1, SQLAlchemy 2.0.54, Pydantic 2.13.5; Node v24.19.0; React 18.3.1, Vite 8.3, TypeScript 5.9, Tailwind 3.4, TanStack Query 5, Leaflet 1.9.4, Recharts 3.10.

### Machine used for every measurement

Windows 11 Pro, Intel Core i5-12500 (6 cores), 15.7 GB RAM, CPU only (no GPU). Everything (server, browser, training) ran on this one PC.

### Database tables (10)

`users`, `devices`, `readings` (about 45 columns), `zone_states` (PK h3_cell + operator), `complaints`, `complaint_events`, `notifications`, `sync_batches`, `settings`, `cell_towers`. Diagram: `docs/diagrams/06_er_diagram.png`.

### Endpoints (62 routes in 12 routers; full examples in docs/06_API_REFERENCE.md)

- auth: POST register, login, token; GET/PATCH me
- devices: GET list; POST create (node), POST phone; PATCH/DELETE id; POST id/rotate-key; GET id/sync
- ingest: POST /api/ingest/readings (phone, replay; idempotent), POST /api/ingest/node (ESP32 compact)
- readings: GET list; GET export.csv
- coverage: GET summary, hex (GeoJSON zones), heat, points, nodes, stream (SSE); GET /api/coverage/predicted
- probe: GET ping, download, whoami; POST upload
- suggest: GET /api/suggest, /api/suggest/area
- complaints: GET list, id; POST report; POST id/transition, id/assign, id/notes; GET id/evidence.json, id/evidence.csv, id/towers, meta/engineers
- analytics: GET summary, trends, worst-areas, time-of-day, operators, complaint-funnel
- ml: GET models, models/{run}/artifacts/{file}, field-validation
- admin: GET/PATCH users; GET/PUT settings; POST settings/preset/{name}; POST notifications/test, telegram/link; GET notifications; DELETE/POST sample-data
- system: GET health, public/stats, system/connect

Screens (React routes): landing, login, register, dashboard, coverage map, my complaints, complaint detail, analytics, model performance, connect a phone, devices, operator desk, settings, users, profile, field probe (Live, Better signal, Readings, Sync, Settings tabs).

## 3. Datasets

| Dataset | Use | Licence | Size |
|---|---|---|---|
| 4G LTE Speed Dataset, 135 drive-test CSV traces from two Irish operators ("Operator A/B"), Nov 2017 - Feb 2018, one row per second; modes: bus 16, car 53, pedestrian 31, static 15, train 20. Original: D. Raca, J. J. Quinlan, A. H. Zahran, C. J. Sreenan, "Beyond throughput: A 4G LTE dataset with channel and context metrics", ACM MMSys 2018 (Zenodo DOI 10.5281/zenodo.1219679, CC BY 4.0); the project uses the Kaggle copy aeryss/lte-dataset (CC BY-SA 4.0 per the project's MANIFEST). | zone classifier, radio estimate, GP, sample data | CC BY-SA 4.0 (Kaggle copy) | 19.5 MB, 174,523 raw rows |
| Cellular Network Analysis Dataset (Patna, India), 16,829 rows, 20 localities, May-Jun 2023, 3G/4G/LTE/5G | consistency check only (signal level only; 95.7 % Strong) | CC0 1.0 | 3.1 MB |
| iptoasn IP-to-ASN table | operator detection from IP | public domain | `data/asn/ip2asn-v4.tsv.gz` |
| OpenStreetMap tiles, OpenCelliD (optional, key needed; not used) | map, tower lookup | ODbL / CC BY-SA | n/a |

Cleaning (`ml/prepare_data.py`): 174,523 raw rows -> only Operator A/B 174,243 -> sentinels set to missing (69 values) -> unlabellable rows dropped 174,233 -> exact duplicates dropped = **173,366 rows**. Family shares: LTE/NR 69.4 %, 3G 29.9 %, 2G 0.7 %. Labels from documented 3GPP-style ranges, worst metric wins (LTE RSRP >= -100 Strong, -115..-100 Weak, < -115 Dead; RSRQ >= -15; SINR >= 5 / -3; 3G RSCP -95/-105, Ec/No -14; 2G RSSI -85/-100). Class shares: Strong 53.9 %, Weak 32.9 %, Dead 13.2 %.

Split (by trace file, stratified by mobility; seed 42): train 95 traces / 467,354 rows (over the four device profiles), validation 20 traces / 81,169 rows, test 20 traces / 81,859 rows (Strong 36,863; Weak 29,583; Dead 15,413). The classifier is trained on 4 device profiles (all metrics, no SINR/CQI, level only, RSSI only) by blanking metrics.

Radio-estimate data (speed tests simulated from the traces: 5 s mean, one test per minute, three interleaved virtual devices): train 6,288, validation 1,224, test 1,200 tests (test: Strong 554, Weak 427, Dead 219).

Sample data in the app: 16 longest Cork traces replayed through the same ingest pipeline = **15,601 readings in about 90 zones**, timestamps shifted by whole weeks, tagged "Sample", sample complaints never notify.

## 4. Models and measured results

### 4.1 Zone classifier (radio readings) - PyTorch MLP

Input 24 features (technology family one-hot, level, quality, SINR, RSSI, CQI, 5 availability flags, 30 s rolling median/min/std of level, medians of quality/SINR/RSSI, deviation from median, range bands, worst band). Network 24 -> 64 -> 32 -> 3, ReLU, dropout 0.1, AdamW (lr 2e-3, weight decay 1e-4), class-weighted cross-entropy, batch 1024, early stopping on validation macro-F1 (patience 4; stopped after 10 epochs, best validation macro-F1 about 0.78), temperature scaling T = 0.7756 fitted on validation (kept only because it lowered ECE). Seed 42.

5-fold cross-validation grouped by trace, macro-F1 mean +/- std (profiles: all metrics / no SINR-CQI / level only / RSSI only / mean):

| Method | All | No SINR/CQI | Level only | RSSI only | Mean |
|---|---|---|---|---|---|
| Random Forest | 1.000 +/- 0.000 | 0.836 +/- 0.039 | 0.678 +/- 0.059 | 0.609 +/- 0.044 | 0.781 |
| XGBoost | 1.000 +/- 0.000 | 0.835 +/- 0.036 | 0.681 +/- 0.056 | 0.620 +/- 0.042 | 0.784 |
| PyTorch MLP (chosen) | 1.000 +/- 0.000 | 0.838 +/- 0.034 | 0.688 +/- 0.055 | 0.619 +/- 0.056 | 0.786 |
| Ranges on reported metrics | 1.000 +/- 0.000 | 0.698 +/- 0.080 | 0.692 +/- 0.079 | 0.185 +/- 0.019 | 0.644 |
| Tuned single threshold | 0.674 +/- 0.047 | 0.674 +/- 0.047 | 0.674 +/- 0.047 | 0.635 +/- 0.049 | 0.664 |

Held-out test (20 traces, one evaluation), macro-F1: RF 1.000 / 0.859 / 0.712 / 0.664 = 0.809; XGBoost 1.000 / 0.857 / 0.703 / 0.684 = 0.811; **MLP 1.000 / 0.861 / 0.726 / 0.691 = 0.819**; ranges 1.000 / 0.742 / 0.739 / 0.184 = 0.666; tuned threshold 0.729 / 0.729 / 0.727 / 0.699 = 0.721.
MLP on all 81,859 test rows: **accuracy 83.5 % (0.8345), macro-F1 0.827 (0.8269)**.

| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| Strong | 0.844 | 0.921 | 0.881 | 36,863 |
| Weak | 0.801 | 0.760 | 0.780 | 29,583 |
| Dead | 0.877 | 0.770 | 0.820 | 15,413 |

Confusion matrix (rows true, columns predicted Strong/Weak/Dead): Strong [33,962 / 2,799 / 102]; Weak [5,533 / 22,490 / 1,560]; Dead [756 / 2,794 / 11,863].
Calibration (test): ECE 0.034 -> **0.008** after temperature scaling.
Patna consistency check: agrees with the documented ranges on **100 %** of 16,829 rows (3G, 4G, 5G, LTE all 1.0); this is consistency on level-only input, not accuracy.
Top permutation importance (macro-F1 drop): band_worst 0.283, rssi 0.076, quality 0.061, has_quality 0.057, quality_median30 0.056, band_level 0.054.
Training time: cross-validation 247.5 s, Random Forest 15.9 s, XGBoost 28.1 s, MLP 14.3 s, total 330.1 s on CPU.
"All metrics" scores 1.000 for every faithful method because the labels are a function of those metrics: it only shows nothing is broken. The model's value is in the incomplete-metrics profiles.

### 4.2 Error analysis (own measurement, `experiments/study/error_analysis.json`; same model, same test traces)

| Slice | Error rate |
|---|---|
| Profile: all metrics / no SINR-CQI / level only / RSSI only | 0.0 % / 13.0 % / 25.3 % / 30.8 % |
| Mobility: static / train / car / bus / pedestrian | 7.8 % / 1.1 % / 17.9 % / 22.0 % / 25.2 % |
| Family: LTE/NR (72,184 rows) / 3G (9,579) / 2G (96) | 18.8 % / 0.03 % / 0 % |

Of 13,544 errors, 12,686 (**93.7 %**) are between adjacent classes (Strong<->Weak, Weak<->Dead) and 858 are Strong<->Dead (756 Dead predicted Strong = 4.9 % of Dead rows; 102 Strong predicted Dead = 0.3 %). The costly error for a complaint system, a Dead zone read as Strong, is the one to watch.

### 4.3 Robustness over 5 trace splits (own measurement, `seed_study.json`)

Re-splitting the 135 traces with seeds 42, 1, 2, 3, 4 and refitting (MLP, Random Forest 100 trees, ranges baseline), mean macro-F1 over the four profiles on each new test set:

| Method | seed 42 | 1 | 2 | 3 | 4 | mean +/- std | accuracy mean +/- std |
|---|---|---|---|---|---|---|---|
| PyTorch MLP | 0.820 | 0.788 | 0.747 | 0.742 | 0.818 | **0.783 +/- 0.033** (min 0.742, max 0.820) | 83.4 % +/- 0.7 |
| Random Forest | 0.809 | 0.791 | 0.745 | 0.747 | 0.802 | 0.779 +/- 0.027 (min 0.745, max 0.809) | 82.6 % +/- 0.9 |
| Ranges on reported metrics | 0.666 | 0.634 | 0.595 | 0.572 | 0.664 | 0.626 +/- 0.037 | 75.9 % +/- 2.0 |

Per-profile means (MLP): all metrics 1.000, no SINR/CQI 0.841 +/- 0.028, level only 0.667 +/- 0.057, RSSI only 0.624 +/- 0.054. **The headline split (seed 42, 0.820) is the highest of the five (seed 4 gave 0.818; the other three 0.742-0.788). The MLP beats Random Forest in 3 of 5 splits, and its mean advantage (0.783 vs 0.779) is far smaller than the spread between splits.** Both learned models beat the ranges baseline in every split. Test sets differ in size (77,572 to 112,745 rows, 20 traces each).

### 4.4 Radio-condition estimate from phone speed tests - XGBoost

Input 9 features (download, upload, two previous downloads, median and minimum of last three downloads, median of last three uploads, log download, zero-download flag); temperature T = 1.516. Test (20 traces, 1,200 tests):

| Method | Accuracy | Macro-F1 |
|---|---|---|
| XGBoost, per test | 49.3 % | 0.498 |
| XGBoost, per zone (52 zones with >= 3 tests, majority vote) | 55.8 % | 0.539 |
| Tuned speed threshold (7.6 / 2.26 Mbps) | 48.9 % | 0.466 |
| Always the majority class (Strong) | 46.2 % | 0.211 |

ECE 0.035; bad-zone detection (>= 70 % Weak/Dead tests) F1 0.45 at a prevalence of 25 %. Per-class F1 (per test): Strong 0.496, Weak 0.465, Dead 0.534. Shown in the app only as supporting evidence, never overriding the measured class. A weak model: only about 3 points above the tuned threshold per test.

### 4.5 Better-signal predictor - Gaussian Process

Kernel C_short x Matern(nu = 1.5, 10-300 m) + C_long x Matern(nu = 1.5, 300-10,000 m) + white noise; hyper-parameters learned per target on the two densest 2 km areas of Operator A; learned length scales 33 m and 341 m (RSRP), 26 m and 837 m (log10 download). Live service: readings averaged into 10 m cells, local GP on cells within 1.5 km (at most 1,500), 25 m prediction grid, nearest point with P(strong) >= 80 % suggested with distance and bearing. Evaluation: 5-fold spatial block cross-validation with 200 m blocks (whole blocks held out), 812 evaluated points in 2 areas (407 + 405):

| Method | RSRP RMSE (dB) | RSRP MAE | Strong/not agreement | Speed RMSE (log10 Mbps) |
|---|---|---|---|---|
| Gaussian Process | **6.34** | 4.70 | 82.8 % | 0.430 |
| Inverse distance weighting | 6.83 | 4.85 | 80.3 % | 0.441 |
| Nearest neighbours | 7.43 | 5.45 | 78.9 % | 0.451 |
| Local mean | 10.95 | 8.72 | 64.0 % | 0.560 |
| Area mean | 10.97 | 8.77 | 64.0 % | 0.567 |

Interval coverage (RSRP): 50 % band holds 62.1 %, 68 % band 79.1 %, 80 % band 87.1 %, 90 % band 93.1 %, 95 % band 96.2 % (bands slightly conservative). Speed-model 95 % band: 94.1 %. Random-point hold-out RMSE 5.23 dB (shows the easier test). GP training time 16.3 s total. Speed-GP strong/not agreement 74.6 % vs inverse distance 74.4 %: **for download speed the GP is barely better than inverse distance weighting.**

### 4.6 Phone service-quality rules (no learning)

Dead: offline or at least 2 of 3 round trips lost. Weak: 1 of 3 lost, or median round trip > 400 ms (ITU-T G.114 limit for interactive voice), or download < 2 Mbps (India's broadband minimum since 2024). Strong otherwise. Confidence 0.55 + 0.45 x margin from the band edge (0.8-1.0 for Dead). ESP32 Wi-Fi rules: Strong RSSI >= -67 dBm; Weak -80..-67 dBm or latency > 300 ms or loss > 20 %; Dead < -80 dBm or disconnected. No ground-truth labels exist for the phone rules: they define the class, so no accuracy is claimed for them.

### 4.7 Detection-rule parameters (admin settings)

Standard: n >= 8 readings in a 30 min window, bad share >= 70 %, persistence 15 min, verification needs 5 new readings with >= 70 % Strong, reopen at >= 50 % Weak/Dead, verification timeout 7 days. Demo preset: 4 readings, 10 min, 70 %, 2 min persistence, 3 readings to verify. Zones: H3 resolution 9 per operator. Phone readings over Wi-Fi are excluded from mobile coverage. Sweep every 30 s; notification queue every 15 s; detected-but-unconfirmed complaints are dismissed after 24 h without readings.

### 4.8 Detection-rule sensitivity (own measurement, `threshold_study.json`)

An offline replay of the zone rules on the 15,601 sample readings (87 zone-operator series) in 30 min windows. At the standard settings the replay registers **6** complaints, the same as the 6 `registered` sample complaints the live engine produced (the replay's dismissed/detected counts are not comparable: it restarts after each dismissal and has no 24 h timeout).

| Parameter varied (others standard) | Value -> complaints registered |
|---|---|
| bad-share threshold | 0.5 -> 15; 0.6 -> 9; **0.7 -> 6**; 0.8 -> 3; 0.9 -> 2 |
| persistence (min) | 5 -> 11; **15 -> 6**; 30 -> 6; 60 -> 5 |
| min readings | 4 -> 7; **8 -> 6**; 12 -> 6; 20 -> 7 |
| window (min) | 10 -> 7; **30 -> 6**; 60 -> 6 |

The bad-share threshold is by far the most sensitive setting; persistence/window/min-readings change the count by at most 1-5. Not measured: how many of these complaints are "true" dead zones (no ground truth for complaints).

## 5. Tests and performance (this session)

- **Backend: 61 passed in 16.04 s** (pytest, system temp DB, real trained models; run 2026-10-31). Per file: test_auth 11, test_ingest 9, test_ml 21, test_coverage 4, test_complaints 6, test_suggest 2, test_analytics 4, test_opencellid 3, test_field_export 1 (counts from docs/09, sum 61). Covers: idempotent ingest, range rejection, device keys, roles, MLP load/classify, GP suggestions, the complaint lifecycle (detected -> registered -> resolved -> verified, reopen, dismiss), anonymised export.
- Web build (`npm run build` = tsc + vite + service worker), firmware compile with arduino-cli, axe-core accessibility on 16 pages x light/dark x 360/1366 px, 360 px responsive check: **reported in docs/09_TESTING.md, not re-run in this documentation session.**
- API latency on 127.0.0.1 (same PC, loopback; `api_latency.json`, 30 calls each, 15 for the GP):

| Endpoint | Median ms | p95 ms |
|---|---|---|
| GET /api/health | 14.7 | 22.1 |
| GET /api/probe/ping | 1.5 | 19.3 |
| POST /api/auth/login (bcrypt) | 208.6 | 217.6 |
| GET /api/coverage/hex (about 95 zones) | 259.2 | 355.9 |
| GET /api/analytics/summary | 15.8 | 35.2 |
| GET /api/complaints (50) | 14.6 | 34.8 |
| GET /api/suggest (GP fit on local readings) | 34.2 | 51.2 |
| GET /api/ml/models | 3.6 | 15.9 |
| POST /api/ingest/readings x1 | 7.4 | 20.4 |
| POST /api/ingest/readings x20 | 28.0 | 34.7 |
| POST /api/ingest/readings x200 | 74.5 (0.37 ms per reading) | 99.6 |

Python HTTP clients to `localhost` add about 2 s per call here (IPv6 fallback), so latency was measured on 127.0.0.1. No load test (concurrent users) was run.

## 6. End-to-end scenario (emulated phone; real probe code, real server, real pipeline)

Run by `scripts/docs/demo_scenario.py` (Playwright + Chrome) on 2026-10-31 with the demo thresholds. **This is NOT a field trial.** The phone is an emulated Android Chrome session: scripted GPS positions near 17.385, 78.487 (an area chosen for the run), the connection switched off and on in the browser, requests carrying an Airtel-range address so the operator is detected from the IP. The probe, API, classifier, zone engine and desk are the real code. Because phone and server share one PC, the measured round-trip is 1-4 ms and the download speed is 800-1,600 Mbps (loopback): **those values describe localhost, not a mobile network**; only the Strong/Dead logic and the lifecycle are demonstrated.

Timeline (complaint SS-2026-000043, all times UTC from the database):
- 12:19:09 first phone reading (Strong, Airtel, 100 % confidence); 18 readings online.
- 12:20:39 connection switched off ~480 m south-west: 28 queued Dead readings over about 2 min 15 s (a reading every 5 s).
- 12:22:58.93 connection back: one batch of 28 readings accepted (oldest reading time 12:20:39.9, 0 duplicates, 0 rejected).
- 12:22:58.96 complaint **detected** (28 of 29 readings Weak or Dead within 10 minutes) - 0.03 s after the batch; 12:22:59.52 **registered** (persistence of 2 min judged on reading times; evidence frozen with 28 readings, 100 % Dead, "nearest measured strong spot is 529 m NE"). Registered 0.6 s after the upload.
- 12:23:24.7 acknowledged, 12:23:27.8 in progress, 12:23:31.1 resolved (engineer note "Antenna tilt corrected on sector 2 (demonstration entry)").
- 12:23:45.7 **verified** automatically: 3 of 3 new readings Strong, 14.6 s after resolve.
- 0 console errors reported by the phone browser.

**Observed defect (a real finding):** at 12:23:50, five seconds after the fix was verified, the engine **detected and registered a second complaint (SS-2026-000044)** for the same zone, because the 10-minute window still held the 28 pre-fix Dead readings (28 of 40 = 70 % bad) next to 11 new Strong ones. The detection window is not reset after a verified fix, so a freshly fixed zone can re-complain from stale readings until they age out (30 min at standard settings). Not fixed (documentation run; code left untouched).

Notifications (CORRECTED): Gmail SMTP **is configured** (the Settings screen shows the e-mail channel as ready) but all 5 e-mail notification rows for the three complaints stayed **pending** after 3-4 delivery attempts each with the error "Connection unexpectedly closed" (cause not investigated: network, account or app-password); the Telegram bot is ready but **not linked to a chat**, so 0 Telegram rows. **No notification was delivered in this run**; the queue-and-retry logic ran, delivery was not demonstrated. The Settings screenshot has the desk e-mail address redacted. Complaints SS-2026-000041 and 000042 were registered by the ESP32 **simulator** nodes ("Bus stand Wi-Fi", "Health centre Wi-Fi") under the demo thresholds.

Database after the run: readings 16,078 (sample 15,601; simulator nodes 408; phone 69 incl. 6 from an earlier test device), 95 zone states, complaints 46 (sample: 6 registered, 28 dismissed, 4 detected; simulator 2 registered, 2 dismissed, 2 detected; phone 1 verified, 1 registered).

## 7. Base-paper comparison (state plainly: different problem, data and task)

Maghrabi (2024): network intrusion detection for IoT with a Random Forest on UNSW-NB15 (Kaggle copy; 257,673 records, 93,000 normal and 164,673 attacks; 44 features; six classes kept: Normal, Generic, Exploits, Fuzzers, DoS, Reconnaissance). Min-max scaling, label encoding, Pearson correlation filter (threshold 0.98, removes `dloss` and `ct_ftp_cmd`), random over/under-sampling, 80/20 split. Reported: accuracy **90.17 %**, precision 90.14 %, recall 90.17 %, F1 90.14 % unbalanced (+7.34 % over its state-of-the-art baseline [Sharma et al.]); **98.83 %** (abstract) / 98.77 % (Section IV) with random oversampling; 81.66 % with undersampling; training time 307.3 s with the filter vs 321.6 s without (-4.3 %). Compared with DT, AdaBoost, Bernoulli NB, KNN and LR. Conclusion lists as future work "a real-time RF model that detects intrusions in IoT networks". Limits it states: six classes only; one dataset; balanced result obtained by resampling (oversampled data before the split is not stated: it may leak duplicates into the test set - say "not stated", do not assert).

What SignalScout adopts: IoT data collection + a learned classifier fed by a feature pipeline, class-imbalance handling (class-weighted loss instead of resampling), a comparison of several classifiers against baselines, reporting accuracy/precision/recall/F1. What differs: task (3-class signal-zone quality vs 6-class intrusion), data (Irish LTE drive tests vs UNSW-NB15), models (MLP chosen, RF/XGB compared), evaluation (trace-grouped cross-validation and held-out traces vs a random 80/20 split), and the system around the model (complaint lifecycle, offline-first, verification) which the base paper does not cover. **Accuracy figures must not be ranked against each other** (90.17 % / 98.83 % vs 83.5 %): different classes, data and split.

Closest topical related work (from `docs/LITERATURE_NOTES.md`): Wong et al. arXiv:2510.13459 (crowdsourced coverage weak-spot detection; F1 0.01-0.22 on a synthetic Vodafone-based set), Jorgensen arXiv:2603.08865 (GP reduces throughput error by about two thirds in a private-5G hall), Fauzi et al., IEEE Access 2022 (GPR most accurate, RF recommended), Tarhuni et al. JSAN 2023 (97 % accuracy, 4 coverage grades - from a web summary, re-check before quoting).

## 8. Gaps and honest limitations (use these, do not hide them)

1. **No field trial.** All phone evidence is an emulated session on one PC. No real mobile-network measurement was taken; screenshots of the probe show loopback numbers. No real operator complaint was sent anywhere.
2. **Training data is from another country** (Irish drive tests; operator names anonymised). The zone classifier and GP have not been validated on Indian field data. The "Field validation" tab needs >= 30 measured 10 m cells on this installation; fewer exist, so it shows no result.
3. **Labels are rule-derived** (3GPP-style ranges), not human-labelled. "All metrics" accuracy 1.000 is by construction.
4. **A phone browser cannot read signal strength.** The probe measures service quality (round trip, loss, speed), which also reflects load and the Wi-Fi/mobile choice (readings over Wi-Fi are excluded). The speed-to-radio estimate is weak (49.3 % per test, 3 points above a tuned threshold).
5. **Dead predicted as Strong** 4.9 % of Dead test rows; level-only and RSSI-only devices score 0.67 / 0.62 macro-F1 on average over splits.
6. **Result variance:** the headline test score is the highest of five splits (mean 0.783 +/- 0.033).
7. **Stale-window re-complaint** after a verified fix (section 6).
8. **Notification delivery** (Telegram, Gmail) not demonstrated (Gmail attempts failed with "Connection unexpectedly closed"; Telegram not linked); OpenCelliD and Gemini are optional and not configured; no SMS gateway or operator API integration, no MQTT, no PostgreSQL, no Spring Boot (batch documents mention these).
9. ESP32 firmware was compiled (per docs/09) but **not run on real hardware here**; the simulator posts in the same format.
10. SQLite single-writer; no load or concurrency test; latency measured on loopback only. Scale beyond one PC untested.
11. Complaint "correctness" (is a registered complaint a true dead zone?) has no ground truth; the rule sensitivity study counts complaints, not true positives.
12. The GP's advantage over inverse-distance weighting is small for download speed (74.6 % vs 74.4 % strong/not agreement).
13. Accessibility, firmware compile, npm build and 360 px checks are taken from docs/09_TESTING.md and were not repeated in this session.
14. College, HOD, principal and academic year are not in the student files, so they stay as square-bracket placeholders (the batch abstract file mentions a college letterhead, which was not used).

## 9. Screenshot inventory (`docs/screenshots/`, desktop 1440x900 unless noted; phone 390x844 at 2x)

| File | Shows |
|---|---|
| 01_landing | Landing page with live counters |
| 02_login | Sign-in with the three demo roles |
| 03_dashboard | Admin dashboard: tiles, 30-day quality, open complaints |
| 04_coverage_map_field_area | Map of the emulated phone session: Strong hexagons, the Dead hexagon, complaint pin |
| 05_coverage_map_sample_city | Map of the replayed public drive-test data (65 zones around Cork) |
| 06_map_zone_details | Zone panel: 46 readings, 39 % Strong, 61 % Dead, Better signal / Report buttons |
| 07_analytics, 07b_analytics_lower | Analytics: trends, worst areas, time of day, operators, funnel |
| 08, 08b-08d_model_performance | Model performance: cross-validation, test, calibration, plots |
| 09_connect_phone | QR code page |
| 10_devices | Devices and keys |
| 11_complaints_list, 12_operator_desk_all | Complaint list and desk queue |
| 13_operator_desk | Desk with the phone complaint registered |
| 14_complaint_registered | Complaint SS-2026-000043 with evidence and map |
| 15_complaint_resolve_dialog | Mark-resolved dialog with note |
| 16_complaint_resolved_waiting | Resolved, verification waiting |
| 17_complaint_verified, 17b (full page) | Verified, timeline Detected to Verified |
| 18_settings, 19_users | Admin screens |
| 20-28 probe (phone) | Register, Live Strong, Live Dead with "Better signal 81 m NE" and 28 waiting, Live after fix, Readings, Better-signal tab, Sync queue, Settings, Sync done |
| 29_api_docs | Swagger UI at :8202/docs |
| 30_dashboard_field_user | Field-user dashboard |

Diagrams (`docs/diagrams/`, 150 dpi): 01 system architecture, 02 high-level workflow, 03 DFD level 0, 04 DFD level 1, 05 DFD level 2 (process 2.0), 06 ER, 07 UML class, 08 use case, 09 sequence, 10 zone-engine flowchart, 11 probe-classification flowchart.
