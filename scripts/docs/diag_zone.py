"""Flowchart of the zone engine (backend/app/services/zone_engine.evaluate and verify)."""
from __future__ import annotations

from diagram_kit import AMBER_L, BLUE_L, GREEN_L, GREY_L, ROSE_L, Canvas


def flowchart(out):
    c = Canvas(9.2, 8.4)
    cx = 20
    c.terminal(cx, 79, 36, 4.6, "Readings arrive for (cell, operator)", fs=6.6)
    c.box(cx - 19, 65.5, 38, 7, "Window: readings of this zone in the\nlast 30 min, by the time they were taken", fs=6.3, fc=BLUE_L)
    c.box(cx - 19, 53.5, 38, 8, "n = readings in the window\nbad share = (Weak + Dead) / n\nbad zone = n >= 8 and share >= 70 %", fs=6.3, fc=BLUE_L)
    c.diamond(cx, 41, 34, 10, "Open complaint\nfor this zone?", fs=6.4)
    c.arrow((cx, 76.7), (cx, 72.5))
    c.arrow((cx, 65.5), (cx, 61.5))
    c.arrow((cx, 53.5), (cx, 46))
    # no open complaint
    c.diamond(cx, 24, 28, 9, "Bad zone?", fs=6.4)
    c.arrow((cx, 36), (cx, 28.5), label="no", fs=6.2, loff=(2.5, 0))
    c.box(2, 4, 26, 8.4, "Create complaint, status 'detected'\n(evidence snapshot, reporter)", fs=6.0, fc=AMBER_L)
    c.arrow((cx - 8, 22), (15, 12.4), label="yes", fs=6.2, loff=(-2.6, 0))
    c.terminal(45, 24, 14, 4.4, "Nothing to do", fs=6.0, fc=GREY_L)
    c.arrow((cx + 14, 24), (38, 24), label="no", fs=6.2, loff=(0, 2))
    # open complaint
    c.diamond(66, 44, 28, 9, "Status of the\nopen complaint?", fs=6.3)
    c.arrow((cx + 17, 41), (50, 44), label="yes", fs=6.2, loff=(0, 2.6))
    c.line((66, 39.5), (66, 38))
    c.line((52.5, 38), (66, 38))
    c.line((52.5, 38), (52.5, 9))
    boxes = [(25, 11, "detected: still a bad zone 15 min after the first\nbad reading -> REGISTER (freeze evidence, write\nsummary, queue Telegram + e-mail)\nrecovered with enough readings -> DISMISS", AMBER_L),
             (16, 7, "registered, acknowledged, in progress:\nrefresh the latest counts on the complaint", GREY_L),
             (4, 10.5, "resolved: take readings after the resolve time\n>= 5 new and >= 70 % Strong -> VERIFIED\n>= 5 new and >= 50 % Weak/Dead -> REOPENED\n(back to 'registered', reopen count + 1)", GREEN_L)]
    for y, h, t, fc in boxes:
        c.box(55, y, 36, h, t, fs=5.4, fc=fc)
        c.arrow((52.5, y + h / 2), (55, y + h / 2))
    c.text(46, 1.2, "Thresholds are admin settings. The demo preset uses 4 readings, 10 min window, 2 min persistence and 3 readings to verify.", fs=5.8, italic=True)
    c.save(out)
