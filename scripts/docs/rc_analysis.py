"""Chapters 3 and 4 content for SignalScout: feasibility study and system requirements and analysis.

Every figure comes from docs/REPORT_FACTS.md. No costs are quoted: items are only marked as free or as costing money in deployment.
References are numbered as in doc_common.REFERENCES.
"""
from __future__ import annotations


def sec_feasibility_technical(d):
    d.h2("Technical Feasibility")
    d.p("The question is whether the system can be built and run with the skills, software and machine available. It was built and run: "
        "one FastAPI service, a SQLite file and a React web application, all on a single Windows 11 PC (Intel Core i5-12500, 6 cores, "
        "15.7 GB of memory, no GPU). The table lists the technical risks and what was observed.")
    d.table([["Risk", "Observation"],
             ["Learning cost on a CPU-only PC", "Cross-validation took 247.5 s; Random Forest 15.9 s, XGBoost 28.1 s and the MLP 14.3 s to fit; the Gaussian-process fit 16.3 s; 330.1 s in total"],
             ["Response time of the service", "On loopback: health 14.7 ms, complaint list 14.6 ms, better-signal suggestion 34.2 ms, a 200-reading batch 74.5 ms (0.37 ms per reading), login 208.6 ms (bcrypt), the zone map of about 95 zones 259.2 ms (medians of 30 calls)"],
             ["Browser GPS needs HTTPS", "A free Cloudflare quick tunnel supplies an HTTPS address for the phone; the operator comes from a public IP-to-ASN table [33]"],
             ["Data to train on", "A public drive-test data set was available [10], [11]; it is from another country"],
             ["Correctness of the code", "61 backend tests pass in 16.04 s with the real trained models"],
             ["Hardware", "The ESP32 firmware compiles but was not run on a board; a simulator posts the same format"]],
            "Technical risks and observations", widths=[0.3, 0.7], font=9.5)
    d.p("The conclusion is that the software side is technically feasible on commodity hardware. What this work does not establish is "
        "feasibility in the field: no real mobile-network trial was run, and scale beyond one PC and one SQLite writer was not tested.")


def sec_feasibility_economic(d):
    d.h2("Economic Feasibility")
    d.p("No cost figures are quoted in this report, because none were measured or obtained. The table separates what cost nothing in "
        "this project from what would cost money in a deployment.")
    d.table([["Item", "In this project", "In a deployment"],
             ["Programming languages and libraries (Python, PyTorch, scikit-learn, XGBoost, FastAPI, React, Vite, Leaflet and others)", "Free and open-source", "Free"],
             ["Datasets (drive tests, Patna check, IP-to-ASN, OpenStreetMap)", "Free to download, under their published licences [10], [33], [34]", "Free, with the licence terms and the map-tile usage rules to follow"],
             ["Machine", "One Windows PC already available", "A server or hosting plan would cost money"],
             ["Phone access", "Free Cloudflare quick tunnel; Chrome on the phone", "A stable address and domain would cost money; mobile data use by the probe is borne by the user"],
             ["Notifications", "Telegram Bot API and a Gmail SMTP account; both free to use", "Volume limits of these services apply; an SMS gateway, which was not built, would cost money"],
             ["Sensor hardware", "ESP32 firmware compiled; no board used in the tests", "Boards, power and installation would cost money"],
             ["Optional services", "OpenCelliD tower lookup and the Gemini summary rewrite are not configured", "Keys and usage terms of these services would have to be checked"],
             ["People", "Four students", "An operator desk needs staff time; integration with an operator's complaint system needs agreement and development effort"]],
            "What costs nothing and what would cost money", widths=[0.34, 0.33, 0.33], font=9.5)
    d.p("No licence fee is needed to build, run or study the system. The costs arise when it is deployed and operated, and they depend on "
        "choices (hosting, sensors, notification channel, integration) that have not been made and are not priced here.")


def sec_feasibility_operational(d):
    d.h2("Operational Feasibility")
    d.bullets([
        "**Field users** need only Chrome on a phone and a link or QR code from the Connect-a-phone page; no app is installed. They must "
        "grant location permission and keep the screen on while measuring (the probe uses the Wake Lock API [30]).",
        "**Engineers** work a queue on the operator desk. Each complaint arrives with readings, times, operator, a map and a summary, "
        "and can be assigned, noted, resolved, and later verified or reopened by new readings.",
        "**Administrators** manage accounts and roles, the detection thresholds (a standard and a demonstration preset), the "
        "notification set-up and the sample data.",
        "**Offline operation** is built in for the phone and the dashboard, so a lost connection delays but does not lose readings.",
        "**Adoption is the open question.** No real operator or user was involved. Whether an operator would act on complaints "
        "raised by a third party, and whether users would keep the probe running, were not tested.",
    ])
    d.p("A deployment would need an owner for the desk and an agreed route for complaints.")


def sec_feasibility_schedule(d):
    d.h2("Schedule Feasibility")
    d.p("The git history of the project folder gives the real dates on which work was committed. Four commits on 21 September 2026 "
        "set up the batch folders and the project prompts. Eleven commits on 22 September 2026 add, in order, the plan and data "
        "pipeline, the backend and app shell, the model training and notebooks, ingestion, devices and the map, the phone probe and "
        "suggestions, the complaints desk and verification, analytics and the model page, the firmware and tower lookup, the landing "
        "page, fixes found in a demonstration walkthrough, and the documentation and guides. Two later commits on 25 and 26 September "
        "adjust repository settings and restore files. The trained models are dated 22 September 2026.")
    d.p("The figures reported here that are not in the training metrics were measured on 31 October 2026: the error analysis, re-splits, rule "
        "sensitivity, pytest run, latency table and end-to-end scenario. Commit dates show when work was recorded, not the effort it took.")
    d.p("The schedule was feasible for a prototype of this size. The tasks that were not done, a field trial and hardware tests, are "
        "those that need time and access outside the PC.")


def sec_feasibility_summary(d):
    d.h2("Advantages and Constraints")
    d.table([["Advantages", "Constraints"],
             ["Everything is free software and runs on one ordinary Windows PC with CPU only", "No field trial; phone evidence is an emulated session whose speeds describe localhost"],
             ["One service and one database file; simple to start and reset", "SQLite has one writer; no load or concurrency test was run"],
             ["A complaint carries frozen evidence and is verified by new readings", "A fixed zone can re-complain from stale readings for up to 30 minutes at standard settings"],
             ["Phone probe needs no app install and works offline", "A browser cannot read signal strength; the probe measures service, which also reflects load"],
             ["Trace-grouped evaluation and calibration are reported with the variation between splits", "Training data are Irish drive tests with rule-derived labels; 4.9% of Dead rows were predicted Strong"],
             ["61 automated tests pass; the API is documented (62 routes)", "Telegram and Gmail delivery not demonstrated; ESP32 not run on hardware; no SMS gateway or operator integration"]],
            "Advantages and constraints", widths=[0.5, 0.5], font=9.5)


def sec_existing(d):
    d.h2("Existing System and its Limitations")
    d.p("Today a bad-signal place is handled in four ways. Customers notice the fault and report it through customer-care calls, apps "
        "or portals. Operators run periodic drive tests. Regulators publish area-level quality figures and offer apps such as "
        "MySpeed and MyCall, which collect speed tests, call ratings and call-drop reports from users [35], [36]. Researchers predict "
        "signal strength with models such as Gaussian process regression and Random Forest [6]. Complaints are tracked "
        "separately from the measurements.")
    d.p("The batch literature survey lists the limitations: no continuous real-time monitoring; users must identify and report weak or "
        "dead zones themselves; complaint information may be incomplete or inaccurate; no automatic weak or strong classification; no "
        "location-aware recommendation of a nearby better place; and little end-to-end visibility of complaint status and coverage.")


def sec_proposed(d):
    d.h2("Proposed System and its Advantages")
    d.p("SignalScout replaces the manual steps with measured ones. A phone probe or an ESP32 node sends readings to one ingest service, "
        "which removes duplicates, checks value ranges, finds the operator, classifies the reading as Strong, Weak or Dead, assigns it to a "
        "hexagonal zone [20] and publishes it to a live map. A zone engine watches each zone and operator over a sliding window; when "
        "enough recent readings are bad for long enough it registers a complaint with frozen evidence. The complaint service "
        "runs the lifecycle (detected, registered, acknowledged, in progress, resolved, verified, dismissed, reopened); a notifier queues "
        "email and Telegram messages with retry. New readings verify the fix or reopen the complaint. Gaussian-process predictions "
        "suggest the nearest likely-strong spot. Chapter 5 gives the diagrams.")
    d.bullets([
        "**Continuous measurement:** three round trips every 5 to 60 seconds plus an adaptive speed test; nodes post compact batches.",
        "**Complaints with evidence:** a frozen bundle of readings, times, operator, map position and summary; CSV and JSON export.",
        "**Nearby better signal:** a Gaussian process on 10 m cells within 1.5 km, a 25 m grid, P(strong) of at least 80%.",
        "**Checked fixes:** verification needs new readings with at least 70% Strong; reopening at 50% Weak or Dead.",
        "**Works without a connection:** IndexedDB queue, idempotent batch sync, offline suggestions from saved spots.",
    ])
    d.p("Several components in the batch documents were replaced or left out: MQTT [27] (HTTP(S) only), Spring Boot and PostgreSQL (one FastAPI service and SQLite [24]), Raspberry Pi and GSM sensors (a phone probe and "
        "optional ESP32), and the SMS gateway (own database and Telegram or Gmail notices). The gaps remain stated in Chapter 1.")


def sec_requirements_functional(d):
    d.h2("Functional Requirements")
    d.table([["ID", "Requirement", "Satisfied by"],
             ["FR1", "A visitor shall register and log in; new accounts are field users; passwords have at least 8 characters; a signed token is issued", "POST /api/auth/register, login, token; Register and Login screens"],
             ["FR2", "The phone probe shall measure round-trip time, jitter, loss, download and upload speed and position, every 5 to 60 s", "Field probe (Live tab); GET /api/probe ping, download, POST upload"],
             ["FR3", "Readings shall be queued on the device when offline and sent in batches of up to 200, without duplicates", "IndexedDB queue; POST /api/ingest/readings (idempotent by client_uuid)"],
             ["FR4", "An ESP32 node or the simulator shall post compact batches with a device key", "POST /api/ingest/node; X-Device-Key; firmware; simulator"],
             ["FR5", "Each reading shall be classified Strong, Weak or Dead with a confidence; out-of-range values shall be refused", "Classifier service; Pydantic range checks"],
             ["FR6", "The operator shall be inferred from the connection address; Wi-Fi readings shall be excluded from mobile coverage", "iptoasn lookup in the ingest service"],
             ["FR7", "Readings shall roll up to H3 zones per operator and appear on a live map within seconds", "GET /api/coverage hex, heat, points, stream (SSE)"],
             ["FR8", "The system shall suggest the nearest predicted strong spot with distance and bearing, online and from saved spots offline", "GET /api/suggest; probe Better-signal tab"],
             ["FR9", "The zone engine shall detect, register, dismiss, verify and reopen complaints by configurable thresholds", "Zone engine; sweep every 30 s; admin settings"],
             ["FR10", "A complaint shall carry frozen evidence and a summary; a user may also report a problem directly", "POST /api/complaints/report; evidence.json, evidence.csv"],
             ["FR11", "An engineer shall acknowledge, work, resolve, assign and annotate complaints; each change shall be a timeline event", "POST /api/complaints/{id}/transition, assign, notes; Operator desk"],
             ["FR12", "New readings shall verify a resolved complaint automatically or reopen it", "Zone engine verification"],
             ["FR13", "The desk shall be notified by email and Telegram through a retrying queue", "Notifier; POST /api/admin/notifications/test"],
             ["FR14", "Analytics shall show trends, worst areas, time of day, operators and the complaint funnel", "GET /api/analytics/*; Dashboard, Analytics"],
             ["FR15", "Model performance and field validation shall be shown", "GET /api/ml/models, field-validation; Model performance screen"],
             ["FR16", "Users shall manage their devices and rotate device keys", "GET/POST/PATCH/DELETE /api/devices; Devices screen"],
             ["FR17", "An administrator shall manage users and roles, detection settings, notifications and sample data", "GET/PATCH /api/admin/users; settings; Settings and Users screens"],
             ["FR18", "Readings shall be exportable as CSV with the list filters; an anonymised field-sample export (rounded positions, pseudonymous devices) shall also exist", "GET /api/readings/export.csv; field-sample export (tested)"]],
            "Functional requirements", widths=[0.07, 0.58, 0.35], font=9)


def sec_requirements_nonfunctional(d):
    d.h2("Non-Functional Requirements")
    d.table([["Area", "Requirement", "How it is met or measured"],
             ["Performance", "Interactive calls shall answer within a fraction of a second on the development PC", "Medians on loopback: 1.5 to 34.2 ms for ordinary calls, 74.5 ms for a 200-reading batch, 259.2 ms for the zone map, 208.6 ms for login; no concurrent-user test"],
             ["Security", "Passwords hashed, tokens signed, devices keyed, roles enforced", "bcrypt [26]; JWT of 12 hours by default [25]; SHA-256 hash of device keys, rotation; roles user, engineer, admin"],
             ["Reliability", "No loss of readings when the connection fails; retries for notifications", "Offline queue and idempotent sync; retry with back-off every 15 s"],
             ["Usability", "Plain labels; colour never the only signal; works on a phone", "State words with every colour; responsive layout; axe-core and 360 px checks reported in docs/09, not repeated"],
             ["Portability", "Runs on Windows with Python and Node", "Python 3.11.9, Node v24.19.0; started with setup.bat and run.bat"],
             ["Maintainability", "Configuration outside the code; automated tests", "Settings table and environment file; 61 passing tests"],
             ["Privacy", "Secrets out of version control; exports anonymised", "`.env` is git-ignored, though it is tracked in this repository's history; the anonymised export test passes"],
             ["Scalability", "Not required for the prototype", "Not measured; SQLite is single-writer"]],
            "Non-functional requirements", widths=[0.16, 0.34, 0.5], font=9)


def sec_requirements_platform(d):
    d.h2("Hardware and Software Requirements")
    d.table([["Item", "Requirement"],
             ["Machine used for every measurement", "Windows 11 Pro, Intel Core i5-12500 (6 cores), 15.7 GB RAM, CPU only (no GPU)"],
                          ["Phone and node", "A phone with Chrome and location permission (tests used an emulated session); an optional ESP32 board, not run here. Minimum machine not measured"],
                          ["Python and Node", "Python 3.11.9; Node v24.19.0"],
             ["Machine-learning libraries", "PyTorch 2.14.0+cpu, scikit-learn 1.9.1, XGBoost 3.2.0, NumPy 2.4.6, pandas 3.0.6, h3 4.5.0"],
             ["Backend libraries", "FastAPI 0.141.1, SQLAlchemy 2.0.54, Pydantic 2.13.5"],
             ["Frontend libraries", "React 18.3.1, Vite 8.3, TypeScript 5.9, Tailwind CSS 3.4, TanStack Query 5, Leaflet 1.9.4, Recharts 3.10"],
             ["Database", "SQLite file (data/app.db), 10 tables"],
             ["Network services", "Cloudflare quick tunnel (HTTPS for browser GPS), OpenStreetMap tiles, Telegram Bot API and Gmail SMTP (optional)"],
             ["Ports", "API 8202, dashboard 5202"]],
            "Hardware and software requirements", widths=[0.3, 0.7], font=9.5)


def sec_roles(d):
    d.h2("User Roles and Constraints")
    d.p("SignalScout has three roles in increasing rank: user (field user), engineer and administrator. A route that needs a role "
        "accepts that role and any higher one. Devices (phones and ESP32 nodes) authenticate with a device key, not a login.")
    d.table([["Actor", "Can do", "Cannot do"],
             ["Field user", "Register; measure with a phone; see the coverage map, analytics and model performance; manage own devices; report a problem; see own complaints and complaints in zones where own phone readings exist", "Work the desk (assign, resolve, annotate); change settings or users (403)"],
             ["Network engineer", "Everything a field user can do; see all complaints; acknowledge, assign, resolve and annotate; list engineers", "Manage users, settings or sample data (403)"],
             ["Administrator", "Everything an engineer can do; manage users and roles, enable or disable accounts, edit detection settings and presets, test notifications, link Telegram, load or delete sample data", "Change the password of a demo account"],
             ["Device (phone or node)", "Post readings with its device key; keys are stored as SHA-256 hashes and can be rotated", "Log in, or read data"],
             ["Visitor", "See the landing page with live counters; register; log in", "Call any other protected route (401)"]],
            "Actors and permissions", widths=[0.18, 0.5, 0.32], font=9.5)
    d.paras(
        "**Constraints.** New accounts are field users and an administrator promotes them. A disabled account is refused at sign-in. "
        "Passwords need at least eight characters. Forwarding headers that carry the carrier address are trusted only from the loopback "
        "address. Readings over Wi-Fi do not count towards mobile coverage. Complaint transitions follow the lifecycle rules, so a "
        "complaint cannot jump from detected to verified.",
        "**Known gaps.** Role checks are by rank in the application code; no penetration test was run. Roles and device keys are covered by the "
        "automated tests (11 authentication tests among 61) and were not exercised by users in the field.")
