"""System architecture, high-level workflow and DFD level 0 for SignalScout (drawn from the real routers, services and screens)."""
from __future__ import annotations

import math

from diagram_kit import AMBER_L, BLUE_L, GREEN_L, GREY_L, INDIGO, INDIGO_L, ROSE_L, Canvas, anchor


def architecture(out):
    c = Canvas(9.2, 7.6)           # 92 x 76 units
    # ---------------------------------------------------------------- field
    c.zone(1, 56, 25, 19, "Field devices", fc="#eef4fe", fs=8)
    c.box(2.5, 65.5, 22, 6.2, "Phone (Chrome, PWA)\nfield probe, GPS, Wake Lock\nIndexedDB queue", fs=6.4, fc="white")
    c.box(2.5, 58.5, 10.4, 5.4, "ESP32 node\nWi-Fi/BLE RSSI,\nlatency, GPS", fs=5.6, fc="white")
    c.box(14.1, 58.5, 10.4, 5.4, "ESP32\nsimulator\n(Python)", fs=5.8, fc="white")
    # ---------------------------------------------------------------- pc
    c.zone(30, 3, 41, 72, "Windows PC  (run.bat -> scripts/launcher.py)", fc="#eef8f2", fs=8)
    c.box(31.5, 66.5, 17.5, 5.6, "cloudflared quick tunnel\n(HTTPS for phone GPS)", fs=6.2, fc=AMBER_L)
    c.box(51, 66.5, 18.5, 5.6, "Dashboard  Vite :5202\nReact 18 + Leaflet + Recharts", fs=6.2, fc="white")
    c.zone(31.5, 18, 38, 46, "FastAPI service  :8202", fc="white", fs=7.4)
    c.box(33, 53.5, 35, 6.6, "Routes /api: auth - devices - ingest - readings - coverage\nprobe - suggest - complaints - analytics - ml - admin - system",
          fc=INDIGO_L, ec=INDIGO, fs=5.8, bold=True)
    svc = [("Ingest\nde-dupe, carrier,\nclassify, H3", 33, 43.2), ("Zone engine\nwindow, bad share,\ndetect / register", 44.6, 43.2),
           ("Complaints\nlifecycle, evidence,\nsummary", 56.2, 43.2)]
    for t, x, y in svc:
        c.box(x, y, 10.8, 7.6, t, fs=5.6, fc="white")
        c.arrow((x + 5.4, 53.5), (x + 5.4, y + 7.6))
    c.box(33, 33, 17, 8.2, "Models (in-process)\nzone classifier (PyTorch MLP)\nradio estimate (XGBoost)\nbetter-signal (Gaussian Process)", fs=5.6, fc=GREEN_L)
    c.box(51.4, 33, 16.6, 8.2, "Notifier\nqueue + retry/backoff\nTelegram, e-mail", fs=5.6, fc="white")
    c.box(33, 20, 17, 9.6, "Background tasks\nzone sweep every 30 s\nnotification queue every 15 s\nsample replay at start-up", fs=5.6, fc=GREY_L)
    c.box(51.4, 20, 16.6, 9.6, "Event bus\nServer-Sent Events\n/api/coverage/stream\n(live map, desk)", fs=5.6, fc=GREY_L)
    c.zone(31.5, 4.5, 38, 11.5, "Storage", fc="#fff8e8", fs=7)
    c.box(33, 5.6, 16, 6.2, "SQLite data/app.db\n10 tables", fs=6, fc="white")
    c.box(51, 5.6, 17.5, 6.2, "models/*.joblib, experiments/,\ndata/raw, data/asn (iptoasn)", fs=5.4, fc="white")
    c.arrow((41.5, 18), (41.5, 11.8), both=True, label="SQLAlchemy", fs=5.6, loff=(6, 0))
    c.arrow((59.7, 18), (59.7, 11.8), label="load at start", fs=5.6, loff=(6, 0))
    c.arrow((50, 37), (51.4, 37), both=True)
    c.arrow((41.5, 33), (41.5, 29.6), ls=":")
    c.arrow((59.7, 33), (59.7, 29.6), ls=":")
    # ---------------------------------------------------------------- external
    c.zone(74.5, 3, 17, 72, "Internet services (free)", fc="#f6f6f9", fs=7.4)
    ex = [("OpenStreetMap\nmap tiles", 60.5), ("OpenCelliD\ntowers (optional)", 50), ("Gemini\nsummary rewrite\n(optional)", 38.5),
          ("Telegram Bot API", 28.5), ("Gmail SMTP", 19)]
    for t, y in ex:
        c.box(76, y, 14, 7.6 if "\n" in t else 6.0, t, fs=6, fc="white")
    c.arrow((69.5, 70), (76, 66), ls="--")
    c.arrow((68, 55), (76, 54.5), ls="--")
    c.arrow((67, 47), (76, 42), ls="--")
    c.arrow((68, 37.8), (76, 31.5), ls="--")
    c.arrow((68, 36.2), (76, 22), ls="--")
    # ---------------------------------------------------------------- links
    c.arrow((25.5, 68.7), (31.5, 69.3), label="HTTPS", fs=6, loff=(0, 2.4))
    c.arrow((40, 66.5), (40, 60.1))
    c.arrow((26, 61), (33, 56.8), label="device key", fs=5.8, loff=(1, -2.6))
    c.arrow((60, 66.5), (60, 60.1), label="/api proxy", fs=5.8, loff=(5, 0))
    c.save(out)


def workflow(out):
    c = Canvas(9.2, 5.9)
    steps = [("1  Measure", "phone probe every 5-60 s\nor ESP32 node; GPS tag;\nqueued on the device", BLUE_L),
             ("2  Sync", "batch upload with original\ntimes; duplicates skipped\n(client_uuid)", BLUE_L),
             ("3  Classify", "Strong / Weak / Dead with\nconfidence and reasons", INDIGO_L),
             ("4  Map + zone", "H3 hexagon per operator;\nlive map; 70 % bad share\nover a time window", INDIGO_L)]
    steps2 = [("5  Register", "still bad after the\npersistence time: evidence\nfrozen, desk notified", ROSE_L),
              ("6  Work it", "engineer acknowledges,\nstarts work, marks\nresolved with a note", AMBER_L),
              ("7  Verify", "new readings: mostly Strong\n= Verified; still bad =\nreopened", GREEN_L),
              ("Better signal", "GP predicts strong spots\nnearby; works offline from\nsaved spots", GREY_L)]
    bw, bh, gap = 18.6, 14, 3.6
    xs = [2.5 + i * (bw + gap) for i in range(4)]
    row1 = [c.box(x, 36, bw, bh, "", fc=f) for x, (_, _, f) in zip(xs, steps)]
    row2 = [c.box(x, 12, bw, bh, "", fc=f, ls="-" if i < 3 else "--") for i, (x, (_, _, f)) in enumerate(zip(xs, steps2))]
    for b, (h, t, _) in zip(row1 + row2, steps + steps2):
        c.text(b["x"] + bw / 2, b["y"] + bh - 3.0, h, fs=8.2, bold=True)
        c.text(b["x"] + bw / 2, b["y"] + 5.4, t, fs=6.3)
    for r, n in ((row1, 3), (row2, 2)):
        for a, b in zip(r[:n], r[1:n + 1]):
            c.arrow(anchor(a, "r"), anchor(b, "l"))
    last, first = anchor(row1[-1], "b"), anchor(row2[0], "t")
    c.path([last, (last[0], 31.5), (first[0], 31.5), first])
    back_a, back_b = anchor(row2[2], "b"), anchor(row2[0], "b")
    c.path([back_a, (back_a[0], 7.5), (back_b[0], 7.5), back_b], label="reopened: back to step 5", fs=6.2, seg=1, loff=(0, -2.2), ls="--")
    c.box(2.5, 53.5, 86, 4.6, "Offline-first: every reading is stored on the device first; a lost connection becomes Dead readings that sync later and still count at the time they were taken.",
          fc=AMBER_L, ec="#c9a45a", fs=6.3, r=1.5)
    c.save(out)


CX, CY, A, B = 46, 31, 13, 17


def edge_pt(px, py):
    dx, dy = px - CX, py - CY
    t = 1.0 / math.sqrt((dx / A) ** 2 + (dy / B) ** 2)
    return (CX + dx * t, CY + dy * t)


def dfd0(out):
    c = Canvas(9.2, 6.4)
    c.ellipse(CX, CY, 2 * A, 2 * B, "0\nSignalScout\nmeasure, classify,\nmap, complain,\nverify", fc=INDIGO_L, ec=INDIGO, fs=7.8)
    c.box(1, 45, 16, 10, "Field user\n(phone probe)", fc=BLUE_L, fs=7.6, bold=True)
    c.box(1, 22, 16, 10, "ESP32 node /\nsimulator", fc=BLUE_L, fs=7.6, bold=True)
    c.box(75, 45, 16, 10, "Network engineer\n(operator desk)", fc=BLUE_L, fs=7.2, bold=True)
    c.box(75, 22, 16, 10, "Administrator", fc=BLUE_L, fs=7.6, bold=True)
    c.box(14, 2.5, 22, 7.5, "Telegram Bot API +\nGmail SMTP", fc=GREY_L, fs=7, bold=True)
    c.box(56, 2.5, 22, 7.5, "OpenCelliD /\nOpenStreetMap", fc=GREY_L, fs=7, bold=True)
    c.arrow((17, 52), edge_pt(33, 49), label="readings (batches), login,\nreports, location queries", fs=5.8, loff=(0, 3.4))
    c.arrow(edge_pt(33, 42), (17, 46), ls="--", label="zone class, better-signal spot,\ncomplaint status", fs=5.8, loff=(0, -3.6))
    c.arrow((17, 27), edge_pt(33, 28), label="buffered Wi-Fi readings", fs=5.8, loff=(0, 2.4))
    c.arrow(edge_pt(33, 24), (17, 24.5), ls="--", label="classes, key checks", fs=5.8, loff=(0, -2.4))
    c.arrow((75, 52), edge_pt(59, 49), label="assign, status changes,\nnotes", fs=5.8, loff=(0, 3.2))
    c.arrow(edge_pt(59, 42), (75, 46), ls="--", label="queue, evidence, analytics,\nverification results", fs=5.8, loff=(0, -3.6))
    c.arrow((75, 27), edge_pt(59, 28), label="thresholds, users, sample data", fs=5.8, loff=(0, 2.4))
    c.arrow(edge_pt(59, 23), (75, 24), ls="--", label="settings, channel status", fs=5.8, loff=(0, -2.4))
    c.arrow(edge_pt(40, 17), (28, 10), ls="--", label="complaint messages", fs=5.8, loff=(-5, 1))
    c.arrow(edge_pt(50, 17), (60, 10), both=True, label="tower lookups, tiles", fs=5.8, loff=(6, 1))
    c.text(46, 62, "Context diagram (level 0).  Solid arrows: data in.  Dashed arrows: data out.", fs=7, italic=True)
    c.save(out)
