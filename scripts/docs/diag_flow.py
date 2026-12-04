"""DFD level 1 and 2 and the two algorithm flowcharts for SignalScout (drawn from services/ingest.py, zone_engine.py, service_quality.py)."""
from __future__ import annotations

from diag_dfd1 import dfd1, dfd2  # noqa: F401
from diag_zone import flowchart  # noqa: F401
from diagram_kit import AMBER_L, BLUE_L, GREEN_L, GREY_L, INDIGO, INDIGO_L, ROSE_L, Canvas, anchor


def _proc(c, cx, cy, num, name, w=17, h=11):
    c.ellipse(cx, cy, w, h, f"{num}\n{name}", fs=6.6)
    return (cx, cy)


def _store(c, x, y, w, label, h=4.6):
    c.rect(x, y, w, h, fc="#fff8e8", ec="#c9a45a", lw=1.0)
    c.line((x + 5, y), (x + 5, y + h), color="#c9a45a")
    c.text(x + 2.4, y + h / 2, label.split()[0], fs=6, bold=True)
    c.text(x + 5 + (w - 5) / 2, y + h / 2, " ".join(label.split()[1:]), fs=6.2)


def probe_flowchart(out):
    """Service-quality classification of one phone reading (ml/service_quality.classify_probe)."""
    c = Canvas(9.2, 7.4)
    cx = 30
    c.terminal(cx, 68, 28, 4.6, "One phone reading: connected?\n3 round trips, speed test (optional)", fs=6.2)
    c.diamond(cx, 56, 30, 9, "Offline, or >= 2 of 3\nround trips lost?", fs=6.4)
    c.arrow((cx, 65.7), (cx, 60.5))
    c.box(54, 52, 26, 8, "Dead\nconfidence 0.8-1.0\n(reason recorded)", fs=6.4, fc=ROSE_L, bold=True)
    c.arrow((cx + 15, 56), (54, 56), label="yes", fs=6, loff=(0, 1.8))
    c.diamond(cx, 41, 30, 9, "1 round trip lost, or\nmedian RTT > 400 ms, or\ndownload < 2 Mbps?", fs=6.0)
    c.arrow((cx, 51.5), (cx, 45.5), label="no", fs=6, loff=(2.5, 0))
    c.box(54, 37, 26, 8, "Weak\nconfidence from the\nlargest margin", fs=6.4, fc=AMBER_L, bold=True)
    c.arrow((cx + 15, 41), (54, 41), label="yes", fs=6, loff=(0, 1.8))
    c.box(cx - 13, 24, 26, 8, "Strong\nconfidence 0.55 - 1.0 from\ndistance to the band edges", fs=6.2, fc=GREEN_L, bold=True)
    c.arrow((cx, 36.5), (cx, 32), label="no", fs=6, loff=(2.5, 0))
    c.box(2, 6, 86, 12, "Thresholds (admin settings probe_weak_rtt_ms = 400, probe_weak_dl_mbps = 2): 400 ms is the ITU-T G.114 limit for interactive\nvoice; 2 Mbps is the minimum broadband speed in India since 2024.  The phone labels each reading at once (provisional);\nthe server repeats the same rule on sync and adds the radio-condition estimate from the speed-test history.",
          fs=6.0, fc=GREY_L, ec="#9aa5ba", r=1.5)
    c.save(out)
