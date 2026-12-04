"""Chapter 7 content: system testing (SignalScout). Counts come from the pytest run of 2026-10-31 (docs/REPORT_FACTS.md, section 5)
and from experiments/study/api_latency.json; the web, firmware and accessibility checks are quoted from docs/09_TESTING.md."""
from __future__ import annotations

from doc_common import CHARTS, GP_RUN, RADIO_RUN, exp, study

LAT = study("api_latency.json")["runs"]
SEEDS = study("seed_study.json")["seeds"]
GP = exp(GP_RUN)
RAD = exp(RADIO_RUN)

# pytest, 2026-10-31: 61 passed in 16.04 s. Per-file counts (docs/09_TESTING.md; they add up to 61).
PER_FILE = [("test_auth.py", 11), ("test_ingest.py", 9), ("test_ml.py", 21), ("test_coverage.py", 4), ("test_complaints.py", 6),
            ("test_suggest.py", 2), ("test_analytics.py", 4), ("test_opencellid.py", 3), ("test_field_export.py", 1)]
assert sum(n for _, n in PER_FILE) == 61


def fig(d, name, caption, width=4.8):
    p = CHARTS / name
    if p.exists():
        d.figure(p, caption, width=width)
    else:
        print("MISSING FIGURE", p)


def sec_test_strategy(d):
    d.h2("Testing Strategy")
    d.paras(
        "SignalScout was checked at six levels, and each level answers a different question. (1) The automated back-end suite asks whether the code behaves as designed, "
        "deterministically and with no outside service. (2) The type check and production build of the web app ask whether the front end compiles. (3) The training scripts, which double as model checks, "
        "ask whether the three models beat simple baselines on traces they never saw. (4) A scripted end-to-end scenario in a real browser asks whether a reading can travel from a phone to a verified complaint. "
        "(5) Probes against the running server ask how fast it answers on this machine. (6) For the ESP32 firmware, a compile with all warnings on asks whether it builds.",
        "The back-end suite is written with pytest and runs against a temporary SQLite database with the real trained models. Sample data, the simulator and notifications are switched off in `backend/tests/conftest.py`, "
        "so the tests never touch `data/app.db` and never send e-mail or Telegram messages. **The suite has 61 tests; all 61 passed in 16.04 s** when it was run for this report on 31 October 2026. "
        "Levels (2) and (6) and the accessibility checks were run by the developers earlier and are quoted from `docs/09_TESTING.md`; they were not repeated in the documentation session, and the text says so wherever they appear.")


def sec_unit(d):
    d.h2("Unit Testing")
    d.p("The unit tests cover the pure logic that must be exact because every later stage depends on it: how a reading becomes a label, how features are built, how a device profile hides metrics and how the better-signal suggestion points. "
        "They are in `backend/tests/test_ml.py`, which has 14 test functions; one is parametrised (eight cases), so pytest reports 21 cases.")
    d.table([["Area (test_ml.py)", "What is checked"],
             ["Label ranges", "The worst metric wins, in eight cases over 4G / 5G, 3G and 2G (for example a good level with a quality below -15 dB is Weak, a SINR below -3 dB is Dead); the explanation names the metric and the limit; a reading flagged out of service is Dead; invalid values are ignored; the vectorised labeller gives the same labels as the scalar one"],
             ["Technology families", "Network types are mapped to the right family (LTE / NR, 3G, 2G), which decides which ranges apply"],
             ["Features", "The 24 feature columns exist in the expected order and the 30-second rolling median and minimum (window of about six readings at 5 s spacing) behave as expected at the start and end of a trace"],
             ["Device profiles", "The profiles (all metrics, no SINR / CQI, level only, RSSI only) blank exactly the right metrics"],
             ["Phone service bands", "The probe rules: offline or two of three round trips lost is Dead; one lost, a round trip above 400 ms or a download below 2 Mbps is Weak; otherwise Strong"],
             ["Wi-Fi ranges", "The ESP32 rules for Strong, Weak and Dead from signal strength, latency and loss"],
             ["Better-signal suggestion", "The suggestion points towards a stronger area; the answers for \"already strong\" and \"no data nearby\" are correct; the predicted surface returns probabilities"],
             ["Trained models", "The three shipped models load and classify; a probe reading gets a measured class plus a radio estimate"]],
            "Unit tests of the labelling, feature and suggestion logic (21 cases)", widths=[0.24, 0.76], font=9)
    d.p("The label rules are worth the care taken over them: the classifier is trained on labels made by these rules, so a mistake here would be learned as truth. "
        "That is also why \"all metrics\" scores 1.000 in every method (Chapter 8): the model sees the inputs the rules use.")


def sec_integration(d):
    d.h2("Integration Testing")
    d.p("The other 40 tests call the application through its HTTP interface (FastAPI's test client), so routing, validation, authentication, the database, the zone engine and the models run together.")
    d.table([["File", "Tests", "What the tests prove"],
             ["test_auth.py", "11", "Health; demo accounts and roles; a wrong password is rejected; register, sign in and read the profile; short password and bad e-mail rejected; protected routes need a token; admin routes need the admin role; an admin cannot demote themselves; demo passwords cannot be changed; connection info; an unknown API path gives a JSON 404"],
             ["test_ingest.py", "9", "A phone batch is classified and a re-sent batch is skipped (idempotent); out-of-range readings are rejected, not stored; a missing or wrong device key is refused; an ESP32 node uses its fixed position and uploads its offline buffer; radio readings use the trained model; field users see only their own readings and the CSV export works; key rotation; probe endpoints and carrier detection; forwarded addresses are trusted only from this PC"],
             ["test_coverage.py", "4", "Hexagons and heat per operator; the hour filter uses the viewer's time zone; summary, points and nodes; the live stream needs sign-in"],
             ["test_complaints.py", "6", "A dead zone is detected, registered after the persistence time, resolved and verified by new strong readings; a failed fix reopens the complaint; a recovered zone is dismissed; notes, assignment, evidence exports and counts; a user report is registered with evidence; admin settings, presets and channel status"],
             ["test_suggest.py", "2", "Suggestions from phone speed tests; the answer when there is no nearby data"],
             ["test_analytics.py", "4", "Summary and trends; worst areas, time of day, operators and funnel; model performance and field validation; the landing-page statistics need no sign-in"],
             ["test_opencellid.py", "3", "Tower lookup is off without a key; towers come nearest first with the area cached; API errors are reported"],
             ["test_field_export.py", "1", "The field sample is anonymised (rounded positions and times, pseudonyms, no identifiers) and repeatable"]],
            "Integration tests by file (40 tests)", widths=[0.2, 0.08, 0.72], font=8.5)
    d.table([["File", "Tests", "Passed"]] + [[f, str(n), str(n)] for f, n in PER_FILE] + [["**Total**", "**61**", "**61 (16.04 s)**"]],
            "Automated test inventory (pytest, 31 October 2026)", widths=[0.5, 0.2, 0.3], font=9.5, align=["l", "c", "c"])
    d.p("The suite has no test for the stale-window defect described in Chapter 8: the lifecycle test in `test_complaints.py` follows one complaint to \"verified\" and stops there, so it cannot see that the same zone is "
        "detected again seconds later. The front end has no automated user-interface tests; it is covered by the TypeScript check that `npm run build` runs (reported as passing in `docs/09_TESTING.md`, not re-run here) and by the browser scenario below.")


def sec_functional(d):
    d.h2("Functional Testing")
    d.p("Functional behaviour was checked by the automated suite (the pytest column below) and by a scripted end-to-end scenario, `scripts/docs/demo_scenario.py`, run on 31 October 2026 with Playwright driving Chrome. "
        "In the scenario the phone is an **emulated** Android Chrome session: scripted GPS positions near 17.385, 78.487, the connection switched off and on in the browser, and requests carrying an Airtel-range address so that the operator is found from the IP. "
        "The probe, the API, the classifier, the zone engine and the operator desk are the real code. Because phone and server share one PC, the measured round trip is 1 to 4 ms and the download speed 800 to 1,600 Mbps: "
        "**those values describe localhost, not a mobile network**. The run shows that the logic and the lifecycle work; it is not a field trial.")
    d.table([["No.", "Requirement", "How it was tested", "Observed"],
             ["F1", "Register, sign in, roles", "pytest (test_auth)", "Pass: roles enforced, demo passwords fixed, short passwords refused"],
             ["F2", "Phone measures and classifies each reading", "Scenario: probe measuring in a strong area", "Pass: first reading Strong (Airtel, 100 % confidence); 18 readings online"],
             ["F3", "Offline queue and later upload", "Scenario: connection off about 480 m away, back on after about 2 min 15 s", "Pass: 28 queued Dead readings, one batch accepted with original times; 0 duplicates, 0 rejected"],
             ["F4", "Operator from the IP address", "pytest and scenario", "Pass: Airtel detected from the request address"],
             ["F5", "Idempotent upload", "pytest (re-sent batch)", "Pass: second send reported as duplicates"],
             ["F6", "Detect and register a dead zone", "Scenario with the demo thresholds", "Pass: detected 0.03 s after the batch, registered 0.6 s after the upload, evidence frozen with 28 readings"],
             ["F7", "Nearest strong spot shown", "Scenario: Live tab and complaint text", "Pass: \"Better signal 81 m NE\" on the phone; \"nearest measured strong spot is 529 m NE\" in the complaint"],
             ["F8", "Engineer lifecycle", "Scenario: acknowledge, start work, mark resolved with a note", "Pass: all three transitions recorded in the timeline"],
             ["F9", "Automatic verification", "Scenario: three new readings after the fix", "Pass: verified 14.6 s after resolve (3 of 3 Strong)"],
             ["F10", "Failed fix reopens; recovered zone dismissed", "pytest (test_complaints)", "Pass"],
             ["F11", "User report with evidence", "pytest", "Pass: registered at once with the zone's evidence"],
             ["F12", "Admin settings and presets", "pytest and scenario (Demo thresholds)", "Pass"],
             ["F13", "ESP32 node posts", "pytest (device key, fixed position, offline buffer) and the Python simulator", "Pass for the simulator; the firmware was **not run on hardware** here"],
             ["F14", "Telegram and e-mail to the desk", "Scenario: notification rows", "**Not demonstrated**: 5 e-mail rows queued and retried 3 to 4 times, all still pending (error \"Connection unexpectedly closed\"); Telegram bot ready but not linked to a chat, 0 rows"],
             ["F15", "No re-complaint after a verified fix", "Scenario", "**Fail**: a second complaint (SS-2026-000044) was registered five seconds after verification (Chapter 8)"]],
            "Functional test cases", widths=[0.06, 0.24, 0.3, 0.4], font=8.5)
    d.p("The phone browser reported 0 console errors during the scenario. Every functional step passed except the two marked: no notification was delivered (e-mail attempts failed and the Telegram bot was not linked to a chat), "
        "and the zone engine re-opened the zone from stale readings after the fix.")


def sec_security_test(d):
    d.h2("Security Testing")
    d.p("Unlike a dedicated probe run, security was checked here only through the automated suite and by reading the code. No penetration test was carried out, so the table lists what is asserted by a test and what is "
        "known from the code, and the list of untested items follows it.")
    d.table([["Control", "Evidence", "Result"],
             ["Protected routes need a token", "test_protected_routes_need_token", "Passes"],
             ["Role checks: user, engineer, admin", "test_admin_routes_need_admin_role, test_demo_accounts_have_roles", "Passes"],
             ["An admin cannot demote or disable themselves; demo passwords cannot be changed", "test_admin_cannot_demote_self, test_demo_password_cannot_change", "Passes"],
             ["Wrong password refused; short password and bad e-mail refused", "test_wrong_password_is_rejected, test_short_password_and_bad_email_rejected", "Passes"],
             ["Device key required for uploads; keys rotate", "test_missing_or_wrong_device_key, test_devices_list_and_key_rotation", "Passes"],
             ["A field user sees only their own readings", "test_readings_visibility_and_export", "Passes"],
             ["Forwarded (carrier) addresses are trusted only from the local machine", "test_forwarded_ip_trusted_only_from_this_pc", "Passes: stops a remote client from spoofing its operator"],
             ["The live stream needs sign-in", "test_stream_requires_auth", "Passes"],
             ["Exported field sample is anonymised", "test_export_is_anonymised_and_repeatable", "Passes"],
             ["Passwords stored as bcrypt hashes; device keys stored as SHA-256 hashes; JWT with a 12-hour default life", "Read from the code (docs/02, docs/08); not asserted by a test", "As designed"]],
            "Security controls and the evidence for each", widths=[0.4, 0.38, 0.22], font=9)
    d.p("**Not tested:** a penetration test; brute-force limits and rate limiting (the code has no rate limiter, so none exists to test); token replay; cross-site scripting in the front end; HTTPS deployment (the phone link uses a Cloudflare quick tunnel that changes at every start); "
        "and the contents of the ESP32 key handling in firmware. One repository finding belongs here: `.env`, which holds secrets, is git-ignored but is nevertheless tracked in this repository's history and modified in the working tree "
        "(see the known limitations in Chapter 9). It was not changed by the documentation run, and its values would have to be rotated before any real deployment.")


def sec_validation(d):
    d.h2("Validation and Edge Cases")
    d.p("The cases below are the ones where a data pipeline usually breaks: repeated uploads, impossible values, a phone that goes offline, and the timing of the detection window. Each row says where the evidence comes from.")
    d.table([["Case", "Behaviour", "Evidence"],
             ["The same reading sent twice (retry after a lost response)", "Reported as `duplicate` and not stored again; also inside one batch", "test_phone_probe_batch_is_classified_and_idempotent; the scenario upload had 0 duplicates"],
             ["Out-of-range values (latitude outside -90..90, packet loss above 1, negative latency, signal outside the physical range)", "The reading is rejected on its own with a reason; the rest of the batch is accepted", "test_bad_readings_are_rejected_not_stored; range checks in `schemas/readings.py` and `ingest.py`"],
             ["Timestamp more than 10 minutes in the future, older than 90 days, or position exactly 0, 0", "Rejected with a message (\"check the device clock\", \"No GPS position\"); the replay device is exempt from the age limit", "Read from `services/ingest.py`; not covered by a named test"],
             ["More than 500 readings in a batch, or none", "Refused by the request schema (1 to 500); the probe sends batches of at most 200", "Read from the schema"],
             ["Phone offline", "Readings are classed Dead on the phone, kept in IndexedDB, and uploaded with their original times when the connection returns", "Scenario: 28 queued readings, oldest reading time 12:20:39.9, accepted in one batch"],
             ["Reading over Wi-Fi instead of mobile data", "Kept, but excluded from mobile coverage and complaints", "Read from the coverage filter in `zone_engine.py`"],
             ["A zone that recovers before the persistence time", "Dismissed with the note \"Zone recovered before the persistence threshold\"", "test_recovered_zone_is_dismissed"],
             ["A fix that does not work", "Complaint reopened when at least 50 % of the new readings are Weak or Dead", "test_failed_fix_reopens"],
             ["No readings near the person; already in a strong area", "Suggestion returns \"none nearby\" or \"already strong\" with the predicted value", "test_suggestion_when_already_strong_and_when_no_data, test_suggestion_without_nearby_data"],
             ["Detected but never confirmed", "Dismissed after 24 hours without readings", "Rule in the code and docs; not exercised in the scenario"],
             ["**Stale detection window after a verified fix**", "**Defect:** the window is not cleared, so old bad readings next to new good ones can open a second complaint", "Observed in the scenario: SS-2026-000044 registered at 12:23:50, five seconds after verification"]],
            "Validation and edge cases", widths=[0.3, 0.4, 0.3], font=8.5)
    d.p("The last row is the one real defect found while testing. At 12:23:50 the 10-minute window of the zone still held the 28 pre-fix Dead readings next to 11 new Strong ones (28 of 40 = 70 % bad, exactly the threshold), "
        "so `evaluate()` in `zone_engine.py` detected and registered a new complaint for a zone that had just been verified as fixed. At standard settings the stale readings would take up to 30 minutes to age out of the window. "
        "The defect was **not fixed** in this documentation run (the code was left untouched); Chapter 8 and the future-work chapter describe a remedy.")


def sec_performance(d):
    d.h2("Performance Testing")
    d.p("Response times were measured against the running server over 127.0.0.1 with one sequential client (`scripts/docs/extra_experiments.py latency`), 30 calls per endpoint (15 for the Gaussian Process, 10 for each upload size) on an Intel Core i5-12500 "
        "(6 cores) with 15.7 GB of memory and no GPU, running Windows 11, with other work on the machine. The figures are indicative, not a benchmark. The address 127.0.0.1 is used because Python HTTP clients to `localhost` add about two seconds per call here (IPv6 fallback).")
    names = {"GET /api/health": "GET /api/health", "GET /api/probe/ping": "GET /api/probe/ping", "POST /api/auth/login (bcrypt)": "POST /api/auth/login (bcrypt)",
             "GET /api/coverage/hex": "GET /api/coverage/hex (about 95 zones)", "GET /api/analytics/summary": "GET /api/analytics/summary", "GET /api/complaints": "GET /api/complaints (50)",
             "GET /api/suggest (GP fit)": "GET /api/suggest (GP fit on local readings)", "GET /api/ml/models": "GET /api/ml/models",
             "POST /api/ingest/readings x1": "POST /api/ingest/readings, 1 reading", "POST /api/ingest/readings x20": "POST /api/ingest/readings, 20 readings",
             "POST /api/ingest/readings x200": "POST /api/ingest/readings, 200 readings"}
    d.table([["Endpoint", "Calls", "Median (ms)", "95th percentile (ms)", "Max (ms)"]] +
            [[names[k], str(v["n"]), f"{v['median_ms']:.1f}", f"{v['p95_ms']:.1f}", f"{v['max_ms']:.1f}"] for k, v in LAT.items()],
            "API response times on the same PC (loopback)", widths=[0.42, 0.1, 0.15, 0.19, 0.14], font=9, align=["l", "c", "c", "c", "c"])
    fig(d, "10_api_latency.png", "API response time, median and 95th percentile (logarithmic axis)", width=4.8)
    x200 = LAT["POST /api/ingest/readings x200"]
    d.p(f"Most calls answer within about 15 to 35 ms at the median. Three are slower for a reason. Sign-in takes {LAT['POST /api/auth/login (bcrypt)']['median_ms']:.0f} ms because bcrypt is deliberately slow. "
        f"The map's zone call takes {LAT['GET /api/coverage/hex']['median_ms']:.0f} ms (95th percentile {LAT['GET /api/coverage/hex']['p95_ms']:.0f} ms) because it builds a GeoJSON polygon for every zone. "
        f"Uploading is cheap per reading: one reading takes {LAT['POST /api/ingest/readings x1']['median_ms']:.1f} ms, 20 take {LAT['POST /api/ingest/readings x20']['median_ms']:.1f} ms and 200 take {x200['median_ms']:.1f} ms (median), which is {x200['ms_per_reading']:.2f} ms per reading. "
        f"A better-signal suggestion, which fits a Gaussian Process on the local readings, takes {LAT['GET /api/suggest (GP fit)']['median_ms']:.1f} ms at the median.")
    secs = [s["seconds"] for s in SEEDS]
    d.table([["Task (CPU only, same PC)", "Time"],
             ["Back-end test suite (61 tests)", "16.04 s"],
             ["Zone classifier: 5-fold cross-validation of the five methods", "247.5 s"],
             ["Zone classifier: Random Forest / XGBoost / PyTorch MLP final fits", "15.9 s / 28.1 s / 14.3 s"],
             ["Zone classifier: whole training run", "330.1 s"],
             ["Better-signal predictor (Gaussian Process, both targets)", f"{GP['timings_s']['total']:.1f} s"],
             ["Radio-condition estimate (XGBoost)", f"{RAD['timings_s']['total']:.1f} s"],
             ["One re-split of the five-split study (MLP, Random Forest, ranges)", f"{min(secs):.1f} s to {max(secs):.1f} s"]],
            "Training and test times", widths=[0.66, 0.34], font=9.5, align=["l", "c"])
    d.p("**Not measured:** many simultaneous users (SQLite allows one writer at a time, so the limit is unknown), memory use under load, the time for a notification to reach Telegram or Gmail, the load time of the web app on a phone, and the battery and data cost of continuous measuring. "
        "All timings are loopback timings, so network delay is zero; on a mobile network the phone's upload of 200 readings would also include the radio delay.")


def sec_uat(d):
    d.h2("User Acceptance Testing")
    d.p("**No user acceptance test was carried out.** No network engineer, field user or desk operator outside the project team tried SignalScout, and no usability or comprehension measure was collected. "
        "What exists is the scripted end-to-end scenario described under functional testing, which was written and run by the project team on one PC: it shows that the intended flow works, "
        "not that real users find it understandable. The scenario's steps follow the 10-minute walk-through in `docs/09_TESTING.md`: the admin applies the demo thresholds, the phone measures a strong area, walks away and loses its connection, "
        "stays offline for about two minutes, reconnects, the complaint is registered, the engineer acknowledges, starts work and resolves it, and new strong readings verify it automatically.")
    d.p("`docs/09_TESTING.md` also records accessibility and responsive checks. They are quoted below and were **not re-run in the documentation session**.")
    d.table([["Check", "As recorded in docs/09_TESTING.md", "Re-run for this report"],
             ["Accessibility (axe-core 4.10)", "Every page (landing, sign-in, dashboard, map, analytics, model performance, complaints, desk, complaint detail, devices, connect, profile, settings, users, probe, not found) in light and dark themes at 360 px and 1366 px; serious and critical findings fixed (contrast of tinted badges, names for icon-only buttons, keyboard access to scrollable tables, map marker names, tab-list panels)", "No"],
             ["Keyboard and motion", "A skip-to-content link, focus rings on every control, and reduced motion honoured (landing animations become a still frame)", "No"],
             ["Responsive layout", "Every page at 360 px with no horizontal scrolling; wide tables scroll inside their own box", "No"],
             ["Web build", "`npm run build` (tsc, Vite and service worker) builds without errors", "No"],
             ["ESP32 firmware", "Compiled for the ESP32 Dev Module with arduino-cli, all warnings on, with and without GPS, BLE and modem; compiles without warnings; 1.35 MB with BLE", "No (and never run on hardware)"]],
            "Accessibility, responsive and build checks quoted from docs/09_TESTING.md", widths=[0.2, 0.62, 0.18], font=8.5)
    d.p("A trial with real drivers or walkers on a mobile network, with a working Telegram or e-mail channel for the desk and a few real operators using the desk, is the most important piece of future work (Chapter 10).")


def sec_test_limits(d):
    d.h2("Limits of the Testing Done")
    d.bullets([
        "**No field trial.** Every phone result comes from one emulated Android Chrome session on the same PC as the server. Round trip (1 to 4 ms) and speed (800 to 1,600 Mbps) are loopback values; no real mobile-network measurement was taken and no complaint was sent to any real operator.",
        "**Rule-derived labels.** The classifier tests compare the model with labels made by documented signal ranges, not with human judgement of call quality. A score of 1.000 on \"all metrics\" is true by construction.",
        "**Foreign training data.** The models were trained and tested on Irish drive tests (135 traces, 2017-2018). The Patna set (16,829 rows) only confirms that the labelling rules agree with themselves on level-only data; it is not a test of accuracy. The \"Field validation\" tab needs at least 30 measured 10 m cells on the installation and shows no result because fewer exist.",
        "**One split for the headline.** The headline macro-F1 of 0.820 on 20 test traces is the highest of five splits (mean 0.783, standard deviation 0.033); the differences between the MLP and the Random Forest are smaller than the spread between splits.",
        "**No ground truth for complaints.** Whether a registered complaint is a true dead zone was not measured; the rule-sensitivity study counts complaints, not correct ones.",
        "**Notification delivery was not demonstrated.** Gmail SMTP is configured but all 5 e-mail rows stayed pending after 3 to 4 attempts (\"Connection unexpectedly closed\"), and the Telegram bot is ready but not linked to a chat (0 rows); OpenCelliD and Gemini are optional and unset.",
        "**One defect left in the product.** The stale-window re-complaint was found by the scenario and has no automated test.",
        "**Quoted, not repeated.** The web build, firmware compile, axe-core accessibility and 360 px checks come from `docs/09_TESTING.md`. The firmware was compiled but never run on an ESP32.",
        "**Small, single-machine timings and no load test.** 10 to 30 sequential calls per endpoint, one client, SQLite, loopback. No concurrency, no large database, no phone-side measurement.",
        "**No user study** and no penetration test.",
    ])
