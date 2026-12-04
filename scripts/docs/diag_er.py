"""Entity-relationship diagram of the SignalScout database (backend/app/models)."""
from __future__ import annotations

from diagram_kit import GREY_L, INDIGO, INDIGO_L, Canvas

ROW = 2.6


def _table(c, x, y, w, name, cols, fs=5.5):
    h = ROW * (len(cols) + 1.4)
    c.box(x, y, w, h, "", fc="white", r=1.0)
    c.rect(x, y + h - ROW * 1.4, w, ROW * 1.4, fc=INDIGO_L, ec=INDIGO, lw=1.0, z=2)
    c.text(x + w / 2, y + h - ROW * 0.7, name, fs=6.6, bold=True)
    for i, col in enumerate(cols):
        c.text(x + 1.2, y + h - ROW * 1.4 - ROW * (i + 0.5), col, fs=fs, ha="left")
    return {"x": x, "y": y, "w": w, "h": h}


def er(out):
    c = Canvas(9.2, 8.4)
    _table(c, 2, 60, 25, "users", ["PK id", "email (unique)", "name, role", "password_hash", "is_active, is_demo", "notify_email", "created_at, last_login_at"])
    _table(c, 35, 56, 27, "devices", ["PK id", "FK owner_id -> users", "kind, name", "api_key_hash (unique)", "api_key_prefix", "fixed_lat, fixed_lon", "config (JSON), is_active", "last_seen_at, readings_count"])
    _table(c, 68, 62, 23, "sync_batches", ["PK id", "FK device_id -> devices", "ts, received, accepted", "duplicates, rejected", "oldest_reading"])
    _table(c, 35, 4, 29, "readings", ["PK id", "client_uuid (unique)", "FK device_id -> devices", "source, ts, received_at", "lat, lon, accuracy_m, h3_cell", "operator, operator_source, asn, link", "rsrp, rsrq, sinr, rssi, cqi", "latency, jitter, loss, dl/ul Mbps", "wifi_rssi, ble_rssi", "zone_label, zone_confidence", "label_method, reasons (JSON)", "radio_estimate, model_version"], fs=5.3)
    _table(c, 68, 36, 23, "zone_states", ["PK h3_cell + operator", "label, confidence", "readings_window, bad_share", "median rsrp / latency / dl", "first_bad_at, last_reading_at", "open_complaint_id"])
    _table(c, 2, 26, 27, "complaints", ["PK id", "ref_code (unique)", "h3_cell, operator, lat, lon", "status, severity, origin, source", "FK reporter_user_id -> users", "FK assigned_to_id -> users", "evidence, suggestion (JSON)", "verification (JSON)", "summary, reopen_count", "detected_at ... dismissed_at"], fs=5.3)
    _table(c, 2, 2, 27, "complaint_events", ["PK id", "FK complaint_id -> complaints", "ts, kind, from/to_status", "FK actor_user_id -> users", "actor_label, note"])
    c.box(68, 8, 23, 16, "Also in the database:\nnotifications (complaint_id,\nchannel, status, attempts,\nnext_attempt_at), settings\n(key, JSON value), cell_towers\n(OpenCelliD cache)", fs=5.3, fc=GREY_L, r=1)
    c.arrow((27, 70), (35, 70), head=False)
    c.text(31, 72.2, "1 : N", fs=5.8)
    c.arrow((62, 70), (68, 70), head=False)
    c.text(65, 72.2, "1 : N", fs=5.8)
    c.arrow((48, 56), (48, 38.8), head=False)
    c.text(50, 47, "1 : N", fs=5.8, ha="left")
    c.arrow((14, 60), (14, 55.6), head=False)
    c.text(16, 58, "reporter, assignee", fs=5.4, ha="left")
    c.arrow((14, 26), (14, 22.2), head=False)
    c.text(16, 24, "1 : N", fs=5.6, ha="left")
    c.arrow((29, 38), (35, 34), head=False, ls="--")
    c.text(32.5, 38.8, "(cell, operator)", fs=5.0)
    c.arrow((64, 24), (68, 40), head=False, ls="--")
    c.text(64.5, 33, "(cell,\noperator)", fs=5.0, ha="left")
    c.text(46, 1.0, "Solid: foreign key.  Dashed: logical link by (h3_cell, operator), not a database foreign key.", fs=6, italic=True)
    c.save(out)
