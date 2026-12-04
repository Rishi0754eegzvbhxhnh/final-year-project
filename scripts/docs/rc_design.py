"""Chapter 5 content: architecture, workflow, DFDs, UML, database, modules, user interface; plus the diagram registry (SignalScout).

Diagrams are drawn by scripts/docs/make_diagrams.py from the real routers, models and services; each paragraph below was
checked against the picture and against backend/app, firmware and frontend/src. Numbers come from docs/REPORT_FACTS.md.
"""
from __future__ import annotations

from pathlib import Path

from doc_common import DIAG, SHOTS

ORDER = ["architecture", "workflow", "dfd0", "dfd1", "dfd2", "usecase", "sequence", "er", "uml", "flowchart", "probe_flow"]

DIAGRAMS = {
    "architecture": ("01_system_architecture.png", "System architecture of SignalScout",
                     ["The picture has three columns. On the left are the field devices: the phone running the field probe in Chrome (a progressive web app that keeps "
                      "GPS, a screen Wake Lock and an IndexedDB queue), an ESP32 node that reports Wi-Fi and Bluetooth signal strength, latency and GPS, and the Python ESP32 "
                      "simulator. In the middle is the Windows PC started by `run.bat` through `scripts/launcher.py`. It holds the cloudflared quick tunnel that gives the "
                      "phone an HTTPS address (browsers allow GPS only on HTTPS), the dashboard (Vite on port 5202, React 18 with Leaflet and Recharts) and the FastAPI service on "
                      "port 8202. The phone reaches the service through the tunnel; an ESP32 node reaches it directly with a device key; the dashboard reaches it through the `/api` proxy.",
                      "Inside the service, one route layer (auth, devices, ingest, readings, coverage, probe, suggest, complaints, analytics, ml, admin, system) calls the ingest "
                      "service, the zone engine and the complaint service. The models (zone classifier, radio estimate, Gaussian Process) are loaded in the same process, next to the "
                      "notifier, which sends the Telegram and e-mail messages. Two blocks below them are the background tasks (zone sweep every 30 s, notification queue every 15 s, sample replay at "
                      "start-up) and the event bus that feeds the live map and desk by Server-Sent Events. Storage is one SQLite file with 10 tables plus the model files, the "
                      "experiment folders and the IP-to-operator table. The right column lists the outside services, all reached by dashed arrows: OpenStreetMap tiles, OpenCelliD towers "
                      "(optional), Gemini for rewriting the complaint text (optional), the Telegram Bot API and Gmail SMTP."]),
    "workflow": ("02_high_level_workflow.png", "High-level workflow of SignalScout",
                 ["The seven numbered boxes follow one problem from measurement to closure. Row one is measurement and judgement: (1) the phone probe measures every 5 to 60 seconds "
                  "(or an ESP32 node reports) and tags GPS; (2) readings are uploaded in batches with their original times and duplicates are skipped by `client_uuid`; (3) each reading "
                  "is classified Strong, Weak or Dead with a confidence and reasons; (4) readings are grouped into an H3 hexagon per operator and a zone is bad when 70 % of the readings "
                  "in a time window are bad. Row two is the complaint: (5) a zone that is still bad after the persistence time becomes a registered complaint with frozen evidence and a "
                  "notified desk; (6) an engineer acknowledges, works and marks it resolved with a note; (7) new readings from the zone decide the result, mostly Strong means Verified. "
                  "The dashed arrow from box 7 back to box 5 is the reopen path. The dashed box \"Better signal\" is separate from the chain: the Gaussian Process proposes a stronger spot nearby and "
                  "works offline from saved spots. The banner at the top states the offline-first rule: a lost connection becomes Dead readings that sync later and still count at the time they were taken."]),
    "dfd0": ("03_dfd_level0.png", "Data-flow diagram, level 0 (context)",
             ["SignalScout is one process with six external entities. The field user (phone probe) sends reading batches, login details, reports and location queries, and receives the zone "
              "class, a better-signal spot and complaint status. The ESP32 node or simulator sends buffered Wi-Fi readings and receives classes and key checks. The network engineer "
              "(operator desk) sends assignments, status changes and notes and receives the queue, evidence, analytics and verification results. The administrator sends thresholds, users and "
              "the sample-data switch and receives settings and channel status. Two outside systems complete the context: Telegram and Gmail receive complaint messages (dashed arrow out only), "
              "and OpenCelliD and OpenStreetMap exchange tower lookups and map tiles. Solid arrows are data in, dashed arrows data out."]),
    "dfd1": ("04_dfd_level1.png", "Data-flow diagram, level 1",
             ["Level 1 has seven processes: authenticate and pair devices (1.0), ingest and classify with the models in-process (2.0), evaluate zones and detect complaints (3.0), "
              "manage the complaint lifecycle (4.0), suggest better signal (5.0), notify with queue and retry (6.0), and analytics, map and model performance (7.0). Six data stores "
              "appear: D1 users, D2 readings, D3 zones, D4 complaints, D5 notices and D6 settings. Phone batches enter 2.0, which writes classes to D2; 3.0 reads D2 by (cell, operator) "
              "and the thresholds from D6, records zone state in D3 and passes a bad zone to 4.0; 4.0 writes D4, shows the queue and evidence to the engineer, accepts assign, resolve and notes "
              "from the engineer, and hands messages to 6.0, which keeps D5 and sends to Telegram and Gmail. The administrator changes D6. A location query from the phone goes to 5.0, "
              "which reads D2 and returns a spot. In the level-2 picture the store labelled D1 is the device table, because store numbers are local to each picture."]),
    "dfd2": ("05_dfd_level2.png", "Data-flow diagram, level 2: ingest and classify readings (process 2.0)",
             ["Process 2.0 is expanded into seven steps that follow `services/ingest.py`. The batch and the device key arrive from the phone or ESP32 node; step 2.1 checks the key against "
              "the device table and drops duplicates and invalid readings (a result per reading goes back to the device). Step 2.2 detects the carrier from the IP address through the ASN table "
              "and the link type (cellular or Wi-Fi). Step 2.3 chooses the category: radio, probe or Wi-Fi. Step 2.4 classifies: the MLP for radio readings, the service-quality rules for phone readings "
              "or the Wi-Fi ranges for node readings; the models box at the bottom right supplies the MLP and XGBoost. Step 2.5 adds the radio-condition estimate from the speed-test history. Step 2.6 stores "
              "the reading with its H3 cell and logs the sync batch in D2, and step 2.7 publishes the readings on the live stream and calls the zone engine (process 3.0)."]),
    "usecase": ("08_use_case_diagram.png", "Use-case diagram",
                ["Four actors surround the SignalScout boundary. The field user is joined to six use cases: register or sign in, measure with the phone probe, view the coverage map, find better "
                 "signal, report a problem and follow my complaints. The ESP32 node or simulator is joined to one: upload buffered Wi-Fi readings. On the right are seven use cases (green): work "
                 "the desk queue, change status, assign and note, download evidence as JSON or CSV, verify or reopen (automatic), view analytics and model performance, manage devices and keys, and set "
                 "thresholds, users and sample data. The network engineer is joined to the first six of them, and the administrator to the last three. The amber ellipse at the bottom, detect bad zones, "
                 "register complaints and notify the desk, has no actor because the system performs it automatically."]),
    "sequence": ("09_sequence_diagram.png", "Sequence diagram: from a phone reading to a verified complaint",
                 ["Seven lifelines are drawn: phone probe, API ingest, classifier, zone engine, complaints, notifier and engineer desk. The phone posts a batch with its device key; the "
                  "API validates it, drops duplicates and finds the carrier from the IP, asks the classifier for class, confidence and reasons, stores the readings with their H3 cell and "
                  "logs the sync batch, and returns a result per reading. The `after_ingest_hooks` then call the zone engine with the (cell, operator) pair. The engine looks at a 30-minute window "
                  "(share at least 70 % and at least 8 readings) and, once the zone has stayed bad for 15 minutes, asks the complaint service to register: it freezes the evidence, writes the summary "
                  "and queues the notifier, which sends Telegram and e-mail with retry and backoff; a live event reaches the desk. The engineer acknowledges, starts work and marks the complaint resolved. "
                  "New readings from the zone reach the engine again, and with at least 5 new readings of which at least 70 % are Strong, the complaint is verified (or reopened) and a live event goes to the desk. "
                  "The note at the bottom describes the offline case: Dead readings stored on the phone are uploaded as one batch with their original times."]),
    "er": ("06_er_diagram.png", "Entity-relationship diagram (7 of the 10 tables, with the other three in a note)",
           ["Seven tables are drawn as boxes with their columns. A user owns many devices (1:N) and a device has many sync batches and many readings (both 1:N). A complaint has many complaint events (1:N) and "
            "refers to users as reporter and assignee. The two dashed lines are logical links, not foreign keys: a reading belongs to a zone state and may fall in a complaint's zone through the pair "
            "(h3_cell, operator). The zone-state table has a composite primary key of the cell and the operator. The grey note lists the three tables left out of the drawing: notifications, settings (key and JSON value) "
            "and cell_towers (the OpenCelliD cache). The users box in the picture omits the `role` column, which the code defines (`user`, `engineer`, `admin`)."]),
    "uml": ("07_uml_class_diagram.png", "UML class diagram",
            ["Domain entities are white boxes: User, Device, Reading, ZoneState, Complaint and ComplaintEvent, joined by 1..* associations (a user has devices, a device has readings) and a 1 to 0..* link "
             "from Complaint to ComplaintEvent. Services are amber: IngestService (the `after_ingest_hooks` list, `ingest`, `_classify`, `_operator`), ZoneEngine (`evaluate`, `verify`, `sweep`), "
             "ComplaintService (the `TRANSITIONS` table, `register`, `transition`, `add_event`, `publish`) and Notifier (a queue of Notification rows and a retry with backoff). Models are green: a model "
             "registry with the zone classifier, radio estimate and GP, and the TorchMLPClassifier with hidden sizes 64 and 32. IngestService stores readings and, through the hook, calls ZoneEngine; ZoneEngine updates "
             "ZoneState and registers or verifies through ComplaintService, which sets the Complaint state and queues the Notifier. In the code the registry is `ModelService` (`ml/service.py`) and the retry "
             "method is `send_pending`; the picture uses shorter names."]),
    "flowchart": ("10_algorithm_flowchart.png", "Flowchart of the zone engine",
                  ["The flowchart is the control flow of `zone_engine.evaluate`. Readings arrive for a (cell, operator) pair; the window is the readings of that zone in the last 30 minutes by the time they were taken; "
                   "n is the count in the window, the bad share is (Weak + Dead) / n, and the zone is bad when n is at least 8 and the share is at least 70 %. If there is no open complaint "
                   "and the zone is bad, a complaint is created with status Detected (an evidence snapshot and the reporter); if the zone is not bad there is nothing to do. If a complaint is open, the "
                   "diamond on the right branches on its status. Detected: a zone still bad 15 minutes after its first bad reading is registered (evidence frozen, summary written, Telegram and e-mail queued), "
                   "and a zone that recovered with enough readings is dismissed. Registered, acknowledged or in progress: only the latest counts are refreshed. Resolved: at least 5 new readings after the "
                   "resolve time with at least 70 % Strong give Verified, and at least 5 new readings with at least 50 % Weak or Dead give Reopened (back to Registered, reopen count plus 1). "
                   "The caption of the picture notes that the thresholds are admin settings and that the demo preset uses 4 readings, a 10-minute window, 2 minutes of persistence and 3 readings to verify."]),
    "probe_flow": ("11_probe_classification_flowchart.png", "Flowchart of the phone-probe classification",
                   ["One phone reading carries the connection state, three round trips and an optional speed test. The first diamond asks whether the phone is offline or at least 2 of the 3 round trips "
                    "were lost: yes gives Dead with confidence 0.8 to 1.0 and the reason recorded. Otherwise the second diamond asks whether 1 round trip was lost, or the median round trip exceeds 400 ms, "
                    "or the download is below 2 Mbps: yes gives Weak, with a confidence from the largest margin; no gives Strong, with confidence 0.55 to 1.0 from the distance to the band edges. The grey box under the "
                    "chart gives the sources of the two limits: 400 ms is the ITU-T G.114 limit for interactive voice and 2 Mbps is India's minimum broadband speed since 2024; both are admin settings "
                    "(`probe_weak_rtt_ms`, `probe_weak_dl_mbps`). The phone labels each reading at once (provisional); the server repeats the rule on sync and adds the radio-condition estimate from the speed-test history."]),
}


def diagram(d, key, width=None):
    fname, caption, paras = DIAGRAMS[key]
    d.figure(DIAG / fname, caption, width=width, max_h=3.4 if getattr(d, "report", False) else 4.5)
    for p in paras:
        d.p(p)


def sec_arch(d):
    d.h2("System Architecture")
    d.p("SignalScout is a single-machine system: a React web app with two faces (the dashboard and the phone field probe), one FastAPI service, one SQLite database, three models loaded "
        "in the same process, and a few optional outside services. The batch documents describe a different stack. They mention MQTT, a Spring Boot back end, PostgreSQL, an SMS gateway "
        "for filing complaints with the operator and a Raspberry Pi. **None of these was built.** Devices send readings over HTTP(S) only, the back end is Python (FastAPI), the database is "
        "SQLite, complaints are registered in SignalScout's own database and the desk is told by Telegram and Gmail SMTP, and there is no Raspberry Pi; the phone and an optional ESP32 node "
        "are the sensors. This chapter describes what was built, and the decisions below explain why it is simpler than the batch description.")
    diagram(d, "architecture")
    d.p("The design follows six principles. **Judge on reading time, not arrival time.** The zone engine uses the time a reading was taken, so a batch uploaded after an outage counts "
        "exactly like live data; this is why a phone can store Dead readings offline and still raise a complaint. **Choose the method by the evidence available.** A radio reading "
        "goes to the trained MLP, a phone reading to the service-quality rules (a browser cannot read signal strength) and an ESP32 reading to the Wi-Fi ranges; each verdict records the method used. "
        "**Keep the models in-process.** Loading three small models at start-up removes a separate AI service and the message queue between them; the cost is that the API must be restarted to change a model. "
        "**Keep every threshold an admin setting.** Values are stored in the `settings` table with allowed ranges, so demo and standard behaviour differ only by a preset. "
        "**Freeze evidence when a complaint is registered**, so later readings cannot change what the engineer was shown. **Treat notification as best effort**: messages wait in a queue with retry and the complaint "
        "does not depend on delivery. Delivery itself was not demonstrated in this project (Chapter 8).")


def sec_workflow(d):
    d.h2("High-Level Workflow")
    diagram(d, "workflow")


def sec_dfd(d):
    d.h2("Data-Flow Diagrams")
    d.p("The data-flow diagrams show how data moves through SignalScout at three levels: the context (level 0), the seven main processes with their stores (level 1) and the expansion of the "
        "ingest process (level 2).")
    diagram(d, "dfd0")
    diagram(d, "dfd1")
    diagram(d, "dfd2")


def sec_uml(d):
    d.h2("UML Diagrams")
    d.p("Three UML views describe the design: the use-case diagram (who does what), the class diagram (what the code contains) and the sequence diagram (how the main flow runs). The two core "
        "decision procedures, the zone engine and the phone-probe rules, are drawn as flowcharts in Chapter 6.")
    diagram(d, "usecase")
    diagram(d, "uml")
    diagram(d, "sequence")


def sec_database(d):
    d.h2("Database Design")
    d.p("The database is SQLite, created by SQLAlchemy 2 at start-up (`init_db`); there are no migrations. Timestamps are stored in UTC. SQLite allows one writer at a time, which is acceptable for one PC and was not "
        "load-tested. Ten tables exist; `readings` is the largest, with about 45 columns, because it holds every metric a phone, an ESP32 node or a replayed drive-test row can report, and leaves unreported ones empty.")
    diagram(d, "er")
    d.table([["Table", "Purpose", "Key columns"],
             ["users", "Accounts and roles", "id, email (unique), name, role (user, engineer, admin), password_hash (bcrypt), is_active, notify_email, is_demo, created_at, last_login_at"],
             ["devices", "Phone probes, ESP32 nodes, simulator, replay", "id, owner_id (FK users), kind (phone, esp32, simulator, replay), name, api_key_hash (SHA-256, unique), api_key_prefix, fixed_lat, fixed_lon, config (JSON), last_seen_at, readings_count"],
             ["readings", "One observation", "id, client_uuid (unique), device_id (FK), source, ts, received_at, lat, lon, h3_cell, operator, link, radio metrics (rsrp, rsrq, sinr, rssi, cqi), service metrics (latency_ms, jitter_ms, packet_loss, dl_mbps, ul_mbps), wifi_rssi, zone_label, zone_confidence, label_method, radio_estimate, reasons (JSON); indexes on (h3_cell, operator, ts) and (device_id, ts)"],
             ["zone_states", "Live state of one zone", "PK (h3_cell, operator), label, confidence, readings_window, bad_share, median_rsrp, median_latency, median_dl, first_bad_at, last_reading_at, open_complaint_id"],
             ["complaints", "One complaint", "id, ref_code (unique, SS-year-number), h3_cell, operator, lat, lon, status, severity (weak, dead), origin (auto, user), source, reporter_user_id and assigned_to_id (FK users), evidence (JSON), suggestion (JSON), verification (JSON), summary, reopen_count, one timestamp per status"],
             ["complaint_events", "Audit trail", "id, complaint_id (FK), ts, kind (status, note, assign, evidence), from_status, to_status, actor_user_id (FK), actor_label, note"],
             ["notifications", "Outgoing Telegram and e-mail queue", "id, complaint_id (FK), channel, recipient, subject, body, status (pending, sent, failed), attempts, last_error, next_attempt_at, sent_at"],
             ["sync_batches", "One upload from a device", "id, device_id (FK), ts, received, accepted, duplicates, rejected, oldest_reading"],
             ["settings", "Admin overrides of the .env defaults", "key (PK), value (JSON), updated_by (FK users), updated_at"],
             ["cell_towers", "OpenCelliD cache (used only with a key)", "id, mcc, mnc, area, cell, radio, lat, lon, range_m, fetched_at"]],
            "Database tables", widths=[0.15, 0.2, 0.65], font=8.5)
    d.p("Four design points should be noted. First, `client_uuid` is unique, so the same batch can be sent twice and each reading is stored once. Second, the zone is not a foreign key: `(h3_cell, operator)` is "
        "the logical key shared by readings, zone states and complaints, which keeps the zone engine's queries simple but means the database does not enforce the link. Third, `status`, `severity` and `kind` are "
        "plain strings checked in code (`STATUSES`, `TRANSITIONS`), not database constraints. Fourth, device keys are stored only as SHA-256 hashes, with a ten-character prefix for display; the key is shown once, "
        "when it is created or rotated.")


def sec_modules(d):
    d.h2("Module Design")
    d.p("The code base measured for this report has 59 Python files and 4,965 lines in `backend/app`, 840 lines in 10 backend test files, 1,213 lines in 7 training files in `ml/`, 1,018 lines in 7 scripts, "
        "8,055 lines in 85 TypeScript files in `frontend/src` and 510 lines of ESP32 firmware (2 files). The table groups them by responsibility.")
    d.table([["Module", "Code (lines)", "Responsibility"],
             ["Application and start-up", "backend/app/main.py (100), seed.py (32)", "Creates the FastAPI app, request log with a request id, CORS for the dashboard and API origins, the 12 routers and the built web app; at start-up it checks `JWT_SECRET`, creates tables, seeds the demo users, loads the models, registers the zone-engine hook and starts the two background tasks"],
             ["Core", "backend/app/core: config, db, logging, security (313 in total)", "Settings from `.env`; engine and session; structured log; bcrypt, JWT, role check, device keys"],
             ["Routes", "backend/app/api: 12 routers (1,319 in total)", "auth, system, admin, devices, ingest, readings, coverage (map data and the SSE stream), probe, suggest, complaints, analytics, ml; 62 routes"],
             ["Services", "backend/app/services: 14 modules (1,552 in total)", "ingest (validate, de-duplicate, classify, store), zone_engine, complaint_service, notifier, events (SSE bus), evidence, carrier (IP to operator), settings_service, suggest_service, llm (optional Gemini), opencellid, sample_data, simulator_setup, background"],
             ["Models in use", "backend/app/ml: 9 modules (985 in total)", "signal_ranges and features (labelling and the 24 features), mlp (PyTorch classifier), calibration (temperature scaling, ECE), service (the three classification paths), service_quality (phone rules and speed features), gp and suggest (Gaussian Process), registry"],
             ["Data layer", "backend/app/models (295), schemas (369)", "SQLAlchemy tables; Pydantic request and response types with range checks on position, latency, speed and Wi-Fi RSSI"],
             ["Training", "ml/: 7 files (1,213)", "prepare_data (cleaning and labels), train_classifier (candidates, cross-validation, calibration), train_throughput_model (radio estimate), train_gp, train_all"],
             ["Tests", "backend/tests: 10 files (840)", "61 tests passed in this documentation session (auth, ingest, models, coverage, complaints, suggestion, analytics, OpenCelliD, export)"],
             ["Scripts", "scripts/: 7 files (1,018)", "launcher (run.bat), check_env, download_data, esp32_simulator, export_field_sample, sync_env, get_tools"],
             ["Dashboard pages", "frontend/src/pages: 18 files (3,126)", "landing, login and register, dashboard, coverage map, my complaints and detail, operator desk, analytics, model performance, connect, devices, profile, settings, users"],
             ["Field probe", "frontend/src/pages/probe (700), lib/probe (616)", "Live, Better signal, Readings, Sync and Settings tabs; measuring, IndexedDB store, upload with 200 readings per request, saved strong spots, provisional class"],
             ["Shared front end", "components (2,671), lib (773), App, main, sw, types (169)", "Layout and navigation, map layers, charts, UI primitives, API client, query cache, theme, the service worker for offline use and Background Sync"],
             ["Firmware", "firmware/esp32_node: esp32_node.ino (460), config.example.h (50)", "Wi-Fi and BLE RSSI, latency and loss, LittleFS buffer, batch upload with the device key; compiled per docs/09, not run on hardware in this session"]],
            "Modules of SignalScout", widths=[0.16, 0.3, 0.54], font=8.5)
    d.p("The phone does two things the server also does: it classifies each reading at once for the user (`lib/probe/classify.ts`, marked provisional) and it queues readings in IndexedDB. "
        "The server repeats the classification on sync, so a rule change on the server wins; the phone value is only a preview. The server owns authentication, all stored data, every outside call and the zone engine.")


_SEEN_IN_RESULTS = {"04_coverage_map_field_area.png", "21_probe_live_strong.png", "24_probe_readings.png", "13_operator_desk.png", "08_model_performance.png"}


def _pair(d, items, **kw):
    """Screenshot pairs; the full report skips those that chapter 8 already shows (chapter document 12 keeps all)."""
    if getattr(d, "report", False) and Path(str(items[0][0])).name in _SEEN_IN_RESULTS:
        return
    d.figure_pair(items, **kw)


def sec_ui(d):
    d.h2("User Interface Design")
    d.paras(
        "The web app has two faces. The **dashboard** is a sidebar layout for signed-in users, with navigation sections Overview (Dashboard, Coverage map, My complaints), Insights (Analytics, Model "
        "performance), Field (Field probe, Connect a phone, Devices), Operations (Operator desk, shown from the engineer role) and Administration (Settings, Users, admin only). Items the role cannot use are hidden "
        "and the routes are guarded as well. The **field probe** is a separate phone-size screen with five bottom tabs. The visual language is the same in both: one traffic-light scale, green for Strong, amber for Weak "
        "and red for Dead, always paired with a word, and light and dark themes.",
        "The sign-in page offers three one-tap demo accounts (field user, engineer, admin) beside the ordinary form. The dashboard opens on four tiles (zones monitored, weak or dead zones, open complaints, "
        "median time to resolve), a 30-day class chart and the latest open complaints. The coverage map draws the zones as H3 hexagons coloured by class, "
        "with toggles for problem heat, recent readings, sensor nodes, open complaints and predicted coverage; selecting a zone opens a panel with the class split, medians and per-operator state, and the buttons "
        "Better signal and Report. The operator desk groups complaints into Needs action, In progress, Awaiting verification, Detected and Closed, with search, an operator filter, a switch to hide sample data and a map. "
        "The complaint page shows a six-step progress line, the action buttons that the current status allows, the complaint text, the evidence (class split, counts, medians), a map with the suggested better spot "
        "and the history.")
    _pair(d, [(SHOTS / "02_login.png", "Sign-in with the three demo roles"),
                   (SHOTS / "03_dashboard.png", "Admin dashboard: tiles, 30-day quality, open complaints")])
    _pair(d, [(SHOTS / "04_coverage_map_field_area.png", "Coverage map of the emulated phone session: Strong and Dead hexagons"),
                   (SHOTS / "06_map_zone_details.png", "Zone panel: class split, medians, Better signal and Report")])
    d.paras(
        "The field probe is designed for one hand and a moving user. The Live tab shows one large ring with the current class and confidence (or \"Dead, provisional, syncing\" while offline), status chips "
        "(online, GPS accuracy, \"Screen may sleep\", readings waiting to sync), a Start and Stop button with the time to the next reading, and four tiles for latency, jitter and loss, download and upload. When "
        "offline, a green card gives the better-signal direction from saved spots. The Better signal tab shows an arrow, the distance and compass direction and a link to walking directions; the Readings tab "
        "lists each reading with its class and time; the Sync tab shows how many readings wait on the phone and the last upload result; Settings holds the pairing. **The probe screens are shown at phone size** "
        "(390 by 844 pixels, 2x) because that is how they are used; the numbers on them (hundreds of Mbps, a few milliseconds) are loopback values of the emulated session on one PC, not a mobile network.")
    _pair(d, [(SHOTS / "21_probe_live_strong.png", "Probe, Live tab: Strong, 100 % confidence"),
                   (SHOTS / "22_probe_live_dead.png", "Probe offline: Dead, better signal 81 m NE, 28 waiting"),
                   (SHOTS / "25_probe_better_signal.png", "Better signal tab, offline from saved spots")], width=1.95, max_h=4.2)
    _pair(d, [(SHOTS / "24_probe_readings.png", "Readings tab"),
                   (SHOTS / "26_probe_sync_queue.png", "Sync tab: 28 waiting, 18 uploaded")], width=1.95, max_h=4.2)
    d.paras(
        "The administrator screens are Settings (thresholds, phone bands, Demo and Standard threshold buttons, Telegram and e-mail status with a test button, sample-data controls) and Users (roles and activation). "
        "Model performance shows, in four tabs, the zone classifier, the radio estimate, the better-signal predictor and the field validation, so that anyone who sees a class can also see how well the model behind it performs. "
        "Devices lists phones and sensor nodes with last sync, readings count and key prefix, and Connect a phone shows the QR code and the HTTPS link.")
    _pair(d, [(SHOTS / "13_operator_desk.png", "Operator desk with the phone complaint registered"),
                   (SHOTS / "14_complaint_registered.png", "Complaint SS-2026-000043: progress, evidence, map")])
    _pair(d, [(SHOTS / "08_model_performance.png", "Model performance: cross-validation and test tables"),
                   (SHOTS / "10_devices.png", "Devices: phone probes and simulated sensor nodes")])
    d.p("The remaining screens (analytics, complaint list, device and user pages, API documentation) are in Chapter 8 and Appendix C.")
