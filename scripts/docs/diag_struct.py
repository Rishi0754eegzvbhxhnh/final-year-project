"""ER, UML class, use-case and sequence diagrams for SignalScout (from backend/app/models, services and api)."""
from __future__ import annotations

from diagram_kit import AMBER_L, BLUE_L, GREEN_L, GREY_L, INDIGO, INDIGO_L, ROSE_L, Canvas, anchor


def _table(c, x, y, w, name, cols, fc="white", row=3.15, fs=5.7):
    h = row * (len(cols) + 1.4)
    c.box(x, y, w, h, "", fc=fc, r=1.0)
    c.rect(x, y + h - row * 1.4, w, row * 1.4, fc=INDIGO_L, ec=INDIGO, lw=1.0, z=2)
    c.text(x + w / 2, y + h - row * 0.7, name, fs=6.6, bold=True)
    for i, col in enumerate(cols):
        c.text(x + 1.2, y + h - row * 1.4 - row * (i + 0.5), col, fs=fs, ha="left")
    return {"x": x, "y": y, "w": w, "h": h}


def er(out):
    c = Canvas(9.2, 8.4)
    users = _table(c, 2, 55, 24, "users", ["PK id", "email (unique)", "name, role", "password_hash", "is_active, is_demo", "notify_email", "created_at, last_login_at"])
    devices = _table(c, 34, 55, 26, "devices", ["PK id", "FK owner_id -> users", "kind, name", "api_key_hash (unique)", "api_key_prefix", "fixed_lat, fixed_lon", "config (JSON), is_active", "last_seen_at, readings_count"])
    sync = _table(c, 66, 66, 24, "sync_batches", ["PK id", "FK device_id -> devices", "ts, received, accepted", "duplicates, rejected", "oldest_reading"])
    readings = _table(c, 34, 6, 30, "readings", ["PK id", "client_uuid (unique)", "FK device_id -> devices", "source, ts, received_at", "lat, lon, accuracy_m, h3_cell", "operator, operator_source, asn, link", "rsrp, rsrq, sinr, rssi, cqi", "latency, jitter, loss, dl/ul Mbps", "wifi_rssi, ble_rssi", "zone_label, zone_confidence", "label_method, reasons (JSON)", "radio_estimate, model_version"], row=2.75, fs=5.2)
    zones = _table(c, 67, 31, 23, "zone_states", ["PK h3_cell + operator", "label, confidence", "readings_window, bad_share", "median rsrp / latency / dl", "first_bad_at, last_reading_at", "open_complaint_id"])
    complaints = _table(c, 2, 14, 26, "complaints", ["PK id", "ref_code (unique)", "h3_cell, operator, lat, lon", "status, severity, origin, source", "FK reporter_user_id -> users", "FK assigned_to_id -> users", "evidence, suggestion (JSON)", "verification (JSON)", "summary, reopen_count", "detected_at ... dismissed_at"], row=2.85, fs=5.3)
    events = _table(c, 67, 8, 23, "complaint_events", ["PK id", "FK complaint_id -> complaints", "ts, kind", "from_status, to_status", "FK actor_user_id -> users", "actor_label, note"])
    c.box(69, 54, 21, 9.4, "Also: notifications\n(complaint_id, channel,\nstatus, attempts, next_attempt_at),\nsettings (key, JSON value),\ncell_towers (OpenCelliD cache)", fs=5.4, fc=GREY_L, r=1)
    # relations
    c.arrow((26, 66), (34, 66), head=False)
    c.text(30, 68.2, "1 : N", fs=6)
    c.arrow((60, 70), (66, 70), head=False)
    c.text(63, 72.2, "1 : N", fs=6)
    c.arrow((47, 55), (47, 41.2), head=False)
    c.text(49.5, 48, "1 : N", fs=6, ha="left")
    c.arrow((28, 33), (34, 33), head=False)
    c.text(30.6, 35.2, "(cell, operator)", fs=5.4)
    c.arrow((64, 27), (67, 36), head=False, ls="--")
    c.text(69.5, 28, "(cell, operator)", fs=5.4, ha="left")
    c.arrow((28, 18), (67, 16), head=False)
    c.text(46, 17.8, "1 : N events", fs=6)
    c.path([(14, 55), (14, 48), (14, 44.3)], head=False, ls=":")
    c.text(16, 49.5, "reporter, assignee (N : 1)", fs=5.6, ha="left")
    c.text(46, 1.4, "Solid: foreign key.  Dashed: logical link by (h3_cell, operator), not a database foreign key.", fs=6.2, italic=True)
    c.save(out)


def _cls(c, x, y, w, name, attrs, ops=(), fc="white", row=2.9, fs=5.5):
    n = len(attrs) + len(ops)
    h = row * (n + 1.6) + 1.0
    c.box(x, y, w, h, "", fc=fc, r=1.0)
    c.rect(x, y + h - row * 1.5, w, row * 1.5, fc=INDIGO_L, ec=INDIGO, lw=1.0, z=2)
    c.text(x + w / 2, y + h - row * 0.75, name, fs=6.5, bold=True)
    yy = y + h - row * 1.5
    for a in attrs:
        yy -= row
        c.text(x + 1, yy + row / 2, a, fs=fs, ha="left")
    if ops:
        c.line((x, yy - 0.2), (x + w, yy - 0.2), color=INDIGO, lw=0.8)
        for o in ops:
            yy -= row
            c.text(x + 1, yy + row / 2 - 0.2, o, fs=fs, ha="left", italic=True)
    return {"x": x, "y": y, "w": w, "h": h}


def uml(out):
    c = Canvas(9.2, 8.4)
    user = _cls(c, 1, 62, 20, "User", ["id, email, name", "role: user|engineer|admin", "password_hash"], ["verify_password()"])
    dev = _cls(c, 25, 62, 21, "Device", ["id, owner_id, kind", "api_key_hash", "fixed_lat, fixed_lon"], ["authenticate(key)"])
    rd = _cls(c, 50, 58, 22, "Reading", ["client_uuid, ts, lat, lon", "h3_cell, operator, link", "rsrp ... cqi | latency, dl_mbps", "wifi_rssi", "zone_label, zone_confidence"])
    zs = _cls(c, 75, 62, 16, "ZoneState", ["h3_cell, operator", "bad_share, label", "first_bad_at"])
    cp = _cls(c, 1, 33, 22, "Complaint", ["ref_code, status, severity", "origin, source", "evidence, verification", "reopen_count"], ["transition(to)"])
    ev = _cls(c, 1, 8, 22, "ComplaintEvent", ["ts, kind, from/to_status", "actor_label, note"])
    ing = _cls(c, 27, 40, 21, "IngestService", ["after_ingest_hooks[]"], ["ingest(device, items)", "_classify()", "_operator()"], fc=AMBER_L)
    ze = _cls(c, 52, 40, 20, "ZoneEngine", ["cfg: window, share, persist"], ["evaluate(cell, operator)", "verify(complaint)", "sweep()"], fc=AMBER_L)
    cs = _cls(c, 27, 12, 21, "ComplaintService", ["TRANSITIONS"], ["register(), transition()", "add_event(), publish()"], fc=AMBER_L)
    nt = _cls(c, 52, 12, 20, "Notifier", ["queue: Notification"], ["queue_for_complaint()", "deliver() retry/backoff"], fc=AMBER_L)
    reg = _cls(c, 75, 38, 16, "ModelRegistry", ["zone_classifier", "radio_estimate", "gp_signal"], ["classify_radio()", "classify_probes()", "classify_wifi()"], fc=GREEN_L, row=2.7)
    mlp = _cls(c, 75, 12, 16, "TorchMLP\nClassifier", ["hidden=(64, 32)", "classes_"], ["fit(), predict_proba()"], fc=GREEN_L, row=2.7)
    for a, b, lab, d in [(user, dev, "1..*", 0), (dev, rd, "1..*", 0)]:
        c.arrow(anchor(a, "r"), anchor(b, "l"), head=False)
        c.text((anchor(a, "r")[0] + anchor(b, "l")[0]) / 2, anchor(a, "r")[1] + 1.8, lab, fs=5.6)
    c.arrow(anchor(rd, "r"), anchor(zs, "l"), head=False, ls="--")
    c.text(73.5, 71.5, "(cell, op)", fs=5.2)
    c.arrow(anchor(ing, "t"), (anchor(rd, "b")[0] - 4, anchor(rd, "b")[1]), label="stores", fs=5.4, loff=(0, 1.6))
    c.arrow(anchor(ing, "r"), anchor(ze, "l"), label="hook", fs=5.4, loff=(0, 1.8))
    c.arrow(anchor(ing, "b"), (anchor(cs, "t")[0] - 3, anchor(cs, "t")[1]), ls=":")
    c.arrow(anchor(ze, "b"), (anchor(cs, "r")[0], anchor(cs, "r")[1] + 3), label="register / verify", fs=5.2, loff=(7, 2))
    c.arrow(anchor(ze, "t"), (anchor(zs, "l")[0], anchor(zs, "l")[1] - 4), label="updates", fs=5.4, loff=(4, 0))
    c.arrow(anchor(cs, "r"), anchor(nt, "l"), label="queues", fs=5.4, loff=(0, 1.8))
    c.arrow(anchor(cs, "l"), anchor(ev, "r"), ls="-", head=False)
    c.arrow(anchor(cp, "b"), anchor(ev, "t"), head=False)
    c.text(3.2, 29.6, "1", fs=5.6)
    c.text(3.2, 22, "0..*", fs=5.6)
    c.arrow(anchor(cs, "l"), (anchor(cp, "r")[0], anchor(cp, "r")[1] - 1), label="state", fs=5.4, loff=(0, 2.2))
    c.path([(anchor(ing, "b")[0] + 8, anchor(ing, "b")[1]), (anchor(ing, "b")[0] + 8, 33.5), (73.6, 33.5), (73.6, anchor(reg, "l")[1] - 5), (anchor(reg, "l")[0], anchor(reg, "l")[1] - 5)], ls="--", label="classify", fs=5.4, seg=1, loff=(-12, 1.8))
    c.arrow(anchor(reg, "b"), anchor(mlp, "t"), head=True)
    c.text(84.5, 33, "uses", fs=5.4)
    c.text(46, 2, "Domain entities (white), services (amber) and models (green). Solid: association; dashed: logical link; dotted: call.", fs=6.2, italic=True)
    c.save(out)


def usecase(out):
    c = Canvas(9.2, 7.6)
    c.zone(16, 2, 60, 71, "SignalScout", fc="#fafafe", fs=8)
    for t, y in [("Field user", 54), ("ESP32 node /\nsimulator", 24)]:
        c.box(1, y - 5, 13, 10, t, fc=BLUE_L, fs=6.6, bold=True)
    for t, y in [("Network\nengineer", 58), ("Administrator", 28)]:
        c.box(78, y - 5, 13, 10, t, fc=BLUE_L, fs=6.6, bold=True)
    ys = (66, 58.5, 51, 43.5, 36, 28.5)
    for (t, _), y in zip([("Register / sign in", 0), ("Measure with the phone probe", 0), ("View the coverage map", 0), ("Find better signal", 0), ("Report a problem", 0), ("Follow my complaints", 0)], ys):
        c.ellipse(33, y, 29, 6.4, t, fs=5.8)
    c.ellipse(33, 21, 29, 6.4, "Upload buffered Wi-Fi readings", fs=5.8)
    uc_right = ["Work the desk queue", "Change status, assign, note", "Download evidence (JSON, CSV)", "Verify or reopen (automatic)", "View analytics, model performance", "Manage devices and keys", "Set thresholds, users, sample data"]
    for t, y in zip(uc_right, (66, 58.5, 51, 43.5, 36, 28.5, 21)):
        c.ellipse(60, y, 29, 6.4, t, fs=5.6, fc=GREEN_L, ec="#3c9a63")
    c.ellipse(46, 11, 52, 6.4, "Detect bad zones, register complaints and notify the desk (system, automatic)", fs=5.6, fc=AMBER_L, ec="#c9a45a")
    for y in ys:
        c.arrow((14, 54), (18.6, y), head=False, lw=0.8)
    c.arrow((14, 24), (18.6, 21), head=False, lw=0.8)
    for y in (66, 58.5, 51, 43.5, 36):
        c.arrow((78, 58), (74.5, y), head=False, lw=0.8)
    for y in (36, 28.5, 21):
        c.arrow((78, 28), (74.5, y), head=False, lw=0.8)
    c.arrow((78, 58), (74.5, 28.5), head=False, lw=0.8)
    c.save(out)


def sequence(out):
    c = Canvas(9.2, 8.2)
    names = ["Phone probe", "API ingest", "Classifier", "Zone engine", "Complaints", "Notifier", "Engineer desk"]
    xs = [6, 19.5, 33, 46.5, 60, 73.5, 86]
    top = 76.5
    for n, x in zip(names, xs):
        c.box(x - 6, top, 12, 5.4, n, fc=INDIGO_L, ec=INDIGO, fs=6.3, bold=True)
        c.line((x, top), (x, 6.2), color="#9aa5ba", ls="--")
    steps = [
        (0, 1, 76.5, "POST /api/ingest/readings (batch, device key)", False),
        (1, 1, 73.5, "validate, drop duplicates, carrier from IP", None),
        (1, 2, 70.5, "classify (probe rules / MLP / Wi-Fi rules)", False),
        (2, 1, 67.5, "class, confidence, reasons", True),
        (1, 1, 64.5, "store readings (H3 cell), log sync batch", None),
        (1, 0, 61.5, "result per reading", True),
        (1, 3, 58.5, "after_ingest_hooks: evaluate(cell, operator)", False),
        (3, 3, 55.5, "window 30 min: share >= 70 % and n >= 8", None),
        (3, 4, 52.5, "detected, then register after 15 min", False),
        (4, 4, 49.5, "freeze evidence, write summary", None),
        (4, 5, 46.5, "queue_for_complaint", False),
        (5, 5, 43.5, "Telegram + e-mail (retry with backoff)", None),
        (4, 6, 40.5, "live event: complaint registered (SSE)", True),
        (6, 4, 37.0, "acknowledge, start work, mark resolved", False),
        (0, 1, 33.0, "new readings from the zone", False),
        (1, 3, 30.0, "evaluate", False),
        (3, 4, 27.0, ">= 5 new readings, >= 70 % Strong: verified", False),
        (4, 6, 24.0, "live event: verified (or reopened)", True),
    ]
    steps = [(a, b, 72.0 - 3.75 * i, label, ret) for i, (a, b, _, label, ret) in enumerate(steps)]
    for a, b, y, label, ret in steps:
        if a == b:
            x = xs[a]
            c.rect(x - 0.9, y - 2.1, 1.8, 3.6, fc=INDIGO_L, ec=INDIGO, lw=0.8, z=3)
            c.text(x + 2, y - 0.3, label, fs=5.6, ha="left", italic=True)
            continue
        c.arrow((xs[a], y), (xs[b], y), label=label, fs=5.5, lpos=0.5, loff=(0, 1.9), ls="--" if ret else "-")
    c.box(2, 0.6, 88, 5.2, "Alt: the connection was lost - the phone keeps storing Dead readings in IndexedDB and uploads them as one batch\nwith their original times when it is back; the zone engine judges them at the moment they were taken.",
          fc=AMBER_L, ec="#c9a45a", fs=5.8, r=1.5)
    c.save(out)
