"""DFD level 1 for SignalScout."""
from __future__ import annotations

from diagram_kit import BLUE_L, GREEN_L, GREY_L, INDIGO, INDIGO_L, Canvas


def _proc(c, cx, cy, num, name, w=16, h=10):
    c.ellipse(cx, cy, w, h, f"{num}\n{name}", fs=6.4)


def _store(c, x, y, w, label, h=4.6):
    c.rect(x, y, w, h, fc="#fff8e8", ec="#c9a45a", lw=1.0)
    c.line((x + 5, y), (x + 5, y + h), color="#c9a45a")
    c.text(x + 2.5, y + h / 2, label.split()[0], fs=6, bold=True)
    c.text(x + 5 + (w - 5) / 2, y + h / 2, " ".join(label.split()[1:]), fs=6)


def dfd1(out):
    c = Canvas(9.2, 8.2)
    c.box(1, 52, 12, 9, "Field user\n(phone)", fc=BLUE_L, fs=6.6, bold=True)
    c.box(1, 33, 12, 9, "ESP32 node /\nsimulator", fc=BLUE_L, fs=6.4, bold=True)
    c.box(79, 40, 12, 10, "Network\nengineer", fc=BLUE_L, fs=6.6, bold=True)
    c.box(79, 62, 12, 9, "Administrator", fc=BLUE_L, fs=6.4, bold=True)
    c.box(79, 8, 12, 9, "Telegram /\nGmail", fc=GREY_L, fs=6.6, bold=True)
    _proc(c, 24, 70, "1.0", "Authenticate,\npair devices")
    _proc(c, 62, 70, "7.0", "Analytics, map,\nmodel performance")
    _proc(c, 24, 46, "2.0", "Ingest and classify\n(models in-process)")
    _proc(c, 43, 46, "3.0", "Evaluate zones,\ndetect complaints")
    _proc(c, 62, 46, "4.0", "Manage complaint\nlifecycle")
    _proc(c, 24, 18, "5.0", "Suggest better\nsignal (GP)")
    _proc(c, 46, 17, "6.0", "Notify\n(queue, retry)", h=9)
    _store(c, 35, 63.5, 12, "D1 Users")
    _store(c, 18, 31, 16, "D2 Readings")
    _store(c, 38, 31, 14, "D3 Zones")
    _store(c, 62, 31, 15, "D4 Complaints")
    _store(c, 60, 10, 14, "D5 Notices")
    _store(c, 44, 55.2, 15, "D6 Settings")
    # entities <-> processes
    c.arrow((13, 59), (17, 68), label="credentials,\npairing", fs=5.2, loff=(-1, 3.5))
    c.arrow((13, 54), (18, 48.5), label="phone batches", fs=5.2, loff=(-2, 2.6))
    c.arrow((13, 38), (18, 43.5), label="Wi-Fi batches", fs=5.2, loff=(-2, -2.6))
    c.arrow((18, 44), (13, 36), ls="--", label="classes", fs=5.2, loff=(5.5, -4.2))
    c.path([(4, 52), (4, 18), (15.5, 18)], label="location query", fs=5.2, seg=1, loff=(-6.6, 3.4))
    c.path([(15.5, 16), (6.5, 16), (6.5, 33)], ls="--", label="spot", fs=5.2, seg=1, head=False, loff=(0, 1.8))
    c.path([(62, 75), (62, 78), (7, 78), (7, 61)], ls="--", label="live map, dashboard", fs=5.4, seg=1, loff=(0, 1.8))
    c.arrow((70, 47), (79, 47), ls="--", label="queue, evidence", fs=5.2, loff=(0, 2.4))
    c.arrow((79, 43), (70, 43), label="assign, resolve, notes", fs=5.2, loff=(0, -2.4))
    c.arrow((70, 70), (79, 66), ls="--", label="charts, models", fs=5.2, loff=(0, 2.6))
    c.arrow((79, 64), (59.5, 59.5), label="thresholds,\nusers, sample", fs=5.2, loff=(5, 2.8))
    c.arrow((74, 15), (79, 12.5), ls="--", label="messages", fs=5.2, loff=(0, 2.6))
    # process <-> process / store flows
    c.arrow((32, 70), (35, 68.2), ls=":")
    c.arrow((24, 41), (24, 35.6), ls=":")
    c.arrow((32, 46), (35, 46), label="(cell, op)", fs=5.0, loff=(0, 3.3))
    c.arrow((43, 41), (43, 35.6), ls=":")
    c.arrow((34, 35), (36.5, 41.5), ls=":")
    c.arrow((51, 46), (54, 46), label="bad zone", fs=5.0, loff=(0, 3.3))
    c.arrow((62, 41), (62, 35.6), ls=":")
    c.arrow((52, 55.2), (47, 51), ls=":")
    c.arrow((58, 41), (51.5, 21), label="events", fs=5.2, loff=(-8, 2.5))
    c.arrow((54, 17), (60, 14.5), ls=":")
    c.path([(46, 12.5), (46, 6), (85, 6), (85, 8)], ls="--", head=True)
    c.arrow((26, 31), (24, 23.2), ls=":")
    c.arrow((54, 66), (49, 63.8), ls=":")
    c.text(46, 1.2, "Level 1.  Solid: data in.  Dashed: data out.  Dotted: reads and writes of a data store.", fs=6.4, italic=True)
    c.save(out)


def dfd2(out):
    c = Canvas(9.2, 6.4)
    c.text(46, 61, "Level 2: process 2.0 Ingest and classify readings", fs=8.2, bold=True)
    c.box(1, 36, 11, 9, "Phone /\nESP32 node", fc=BLUE_L, fs=6.6, bold=True)
    _store(c, 14, 50, 16, "D1 Devices")
    for cx, cy, num, name in [(24, 38, "2.1", "Validate, check\ndevice key,\nde-duplicate"), (46, 38, "2.2", "Detect carrier\n(IP -> ASN),\nlink type"),
                              (68, 38, "2.3", "Choose category:\nradio / probe /\nWi-Fi"), (68, 18, "2.4", "Classify:\nMLP / service\nrules / Wi-Fi"),
                              (46, 18, "2.5", "Add radio\nestimate\n(speed tests)"), (24, 18, "2.6", "Store reading,\nH3 cell, log\nsync batch")]:
        c.ellipse(cx, cy, 19, 14, f"{num}\n{name}", fs=6.0)
    _store(c, 4, 1.5, 18, "D2 Readings")
    c.box(62, 1.5, 28, 5.2, "Models: zone MLP, XGBoost", fc=GREEN_L, fs=6, r=1)
    c.box(31, 1, 27, 6.2, "2.7  Publish to the live stream\n(SSE), call zone engine 3.0", fc=INDIGO_L, ec=INDIGO, fs=6.2, bold=True)
    c.arrow((12, 43), (15.5, 41), label="batch + device key", fs=5.4, loff=(-1, 5.8))
    c.arrow((14.5, 33), (12, 40), ls="--", head=True, label="result per reading", fs=5.4, loff=(-1, -4))
    c.arrow((22, 50), (22, 43.6), ls=":")
    c.arrow((33.5, 38), (36.5, 38), label="new readings", fs=5.2, loff=(0, 3.8))
    c.arrow((55.5, 38), (58.5, 38), label="operator, link", fs=5.2, loff=(0, 3.8))
    c.arrow((68, 31), (68, 25), label="category", fs=5.2, loff=(5, 0))
    c.arrow((58.5, 18), (55.5, 18), label="class", fs=5.2, loff=(0, 3.8))
    c.arrow((36.5, 18), (33.5, 18), label="verdict", fs=5.2, loff=(0, 3.8))
    c.arrow((19, 11), (13, 6.6), label="insert", fs=5.2, loff=(-2.6, 0))
    c.arrow((28, 11), (36, 7.2), label="stored readings", fs=5.2, loff=(-1.5, -1.8))
    c.arrow((72, 11), (74, 6.7), ls=":")
    c.save(out)
