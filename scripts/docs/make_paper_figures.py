"""Figures for the IEEE paper, sized for one 3.4 in column: architecture, main flow, a results chart and two cropped screens.

    python scripts/docs/make_paper_figures.py      -> docs/paper_figs/p_*.png   (system python with matplotlib + Pillow)
Numbers come from docs/REPORT_FACTS.md (cross-validation and GP tables) and experiments/study/seed_study.json (per-split scores).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from PIL import Image  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from diagram_kit import AMBER_L, BLUE_L, GREEN_L, GREY_L, INDIGO_L, ROSE_L, Canvas, anchor  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "paper_figs"
SHOTS = ROOT / "docs" / "screenshots"
STUDY = ROOT / "experiments" / "study"


def architecture(path):
    c = Canvas(3.45, 3.25)
    c.zone(0.8, 13.0, 12.3, 19.0, "Clients", fc=BLUE_L, fs=5.2)
    c.box(1.5, 25.0, 10.9, 3.4, "Phone probe (PWA)\nIndexedDB queue,\nWake Lock", fs=4.5, r=0.8, lw=0.8)
    c.box(1.5, 20.6, 10.9, 3.4, "ESP32 node or\nPython simulator\n(device key)", fs=4.5, r=0.8, lw=0.8)
    c.box(1.5, 15.6, 10.9, 3.8, "Dashboard: React,\nLeaflet :5202\n(/api proxy)", fs=4.5, r=0.8, lw=0.8)
    c.zone(14.2, 9.2, 19.5, 22.8, "Windows PC: one FastAPI service (:8202)", fc="#f1f7f2", fs=5.0)
    c.box(15.0, 26.2, 17.9, 2.8, "Routes: auth, devices, ingest, coverage,\nprobe, suggest, complaints, analytics, ml, admin", fc=INDIGO_L, fs=4.4, r=0.8, lw=0.9)
    c.box(15.0, 20.0, 5.6, 4.6, "Ingest\nde-dupe,\ncarrier, H3\ncell, classify", fs=4.3, r=0.7, lw=0.8)
    c.box(21.4, 20.0, 5.6, 4.6, "Zone engine\nwindow, 70 %\nbad share,\nsweep 30 s", fs=4.3, r=0.7, lw=0.8)
    c.box(27.8, 20.0, 5.1, 4.6, "Complaints\nlifecycle,\nevidence,\nverify", fs=4.3, r=0.7, lw=0.8)
    c.box(15.0, 13.8, 9.0, 4.4, "Models in-process\nMLP zone classifier,\nXGBoost, Gaussian proc.", fc=GREEN_L, fs=4.2, r=0.7, lw=0.8)
    c.box(24.8, 13.8, 8.1, 4.4, "Notifier + SSE bus\nretry queue;\nlive map, desk", fc=AMBER_L, fs=4.2, r=0.7, lw=0.8)
    c.box(15.0, 10.0, 9.0, 2.8, "SQLite app.db (10 tables)", fc=GREY_L, fs=4.3, r=0.7, lw=0.8)
    c.zone(14.2, 0.6, 19.5, 6.6, "External services (optional)", fc="#f6f6f8", fs=4.8)
    c.box(15.0, 1.0, 17.9, 2.4, "OSM tiles, Telegram Bot, Gmail SMTP, Gemini", fs=4.3, r=0.6, lw=0.8)
    c.arrow((12.4, 26.7), (15.0, 27.9), lw=0.8, label="HTTPS", fs=4.0, loff=(-0.2, 1.5))
    c.arrow((12.4, 22.3), (15.0, 27.1), lw=0.8)
    c.arrow((12.4, 17.5), (15.0, 26.5), lw=0.8)
    for x in (17.8, 24.2, 30.3):
        c.arrow((x, 26.2), (x, 24.6), lw=0.7)
    c.arrow((19.5, 20.0), (19.5, 18.2), lw=0.6, ls=":")
    c.arrow((29.0, 20.0), (29.0, 18.2), lw=0.6, ls=":")
    c.arrow((24.0, 16.0), (24.8, 16.0), lw=0.7, both=True)
    c.arrow((19.5, 13.8), (19.5, 12.8), lw=0.7, both=True)
    c.arrow((28.9, 13.8), (28.9, 3.4), lw=0.7, ls="--")
    c.save(path)


def flow(path):
    c = Canvas(3.45, 2.7)
    w, h = 15.6, 5.2
    xs = [1.2, 18.0]
    steps = [
        (0, 20.4, "1 Measure\nprobe every 5-60 s;\nGPS; queued on device", BLUE_L),
        (0, 13.6, "2 Sync\nbatch upload, original\ntimes, no duplicates", BLUE_L),
        (0, 6.8, "3 Classify\nStrong / Weak / Dead\n+ confidence, reasons", INDIGO_L),
        (0, 0.4, "4 Zone\nH3 cell per operator;\n70 % bad in window", INDIGO_L),
        (1, 0.4, "5 Register\nstill bad after 15 min:\nevidence frozen, notify", ROSE_L),
        (1, 6.8, "6 Work it\nacknowledge, start,\nresolve with a note", AMBER_L),
        (1, 13.6, "7 Verify\n>= 70 % Strong in new\nreadings = Verified", GREEN_L),
    ]
    boxes = []
    for col, y, t, fc in steps:
        boxes.append(c.box(xs[col], y, w, h, t, fc=fc, fs=4.8, r=0.9, lw=0.9))
    for a, b in zip(boxes[:3], boxes[1:4]):
        c.arrow(anchor(a, "b"), anchor(b, "t"), lw=0.8)
    c.arrow(anchor(boxes[3], "r"), anchor(boxes[4], "l"), lw=0.8)
    for a, b in zip(boxes[4:6], boxes[5:7]):
        c.arrow(anchor(a, "t"), anchor(b, "b"), lw=0.8)
    # dismiss/reopen annotations
    c.box(18.0, 20.4, 15.6, 5.2, "Reopened if still bad\n(back to step 5); dismissed\nif readings stop for 24 h", fc="white", ec="#44506b", fs=4.4, r=0.9, lw=0.8, ls="--")
    c.arrow(anchor(boxes[6], "t"), (25.8, 20.4), lw=0.7, ls="--")
    c.save(path)


def results_chart(path):
    S = json.loads((STUDY / "seed_study.json").read_text(encoding="utf-8"))
    fig = plt.figure(figsize=(3.45, 3.45))
    gs = fig.add_gridspec(3, 1, height_ratios=[1, 1, 1], hspace=0.95)
    a1, a2, a3 = (fig.add_subplot(gs[i]) for i in range(3))
    # (a) 5-fold grouped CV macro-F1 by device profile (REPORT_FACTS 4.1)
    prof = ["No SINR/CQI", "Level only", "RSSI only"]
    data = {"MLP": [0.838, 0.688, 0.619], "RF": [0.836, 0.678, 0.609], "XGBoost": [0.835, 0.681, 0.620],
            "Ranges": [0.698, 0.692, 0.185], "Threshold": [0.674, 0.674, 0.635]}
    cols = {"MLP": "#2f6fb0", "RF": "#6aa84f", "XGBoost": "#e0a030", "Ranges": "#c8453c", "Threshold": "#8a8fa0"}
    bw = 0.16
    for j, (k, v) in enumerate(data.items()):
        a1.bar([i + (j - 2) * bw for i in range(3)], v, bw, color=cols[k], label=k)
    a1.set_xticks(range(3), prof, fontsize=5.4)
    a1.set_ylim(0, 1.18)
    a1.set_ylabel("macro-F1", fontsize=5.5)
    a1.tick_params(axis="y", labelsize=5.2)
    a1.legend(fontsize=4.6, frameon=False, ncol=5, loc="upper center", columnspacing=0.8, handlelength=1.0, handletextpad=0.3)
    a1.set_title("(a) 5-fold CV by trace, by device profile (mean)", fontsize=5.6)
    # (b) macro-F1 per split
    seeds = [r["seed"] for r in S["seeds"]]
    order = ["PyTorch MLP", "Random Forest", "Ranges on reported metrics"]
    lab = {"PyTorch MLP": "MLP", "Random Forest": "RF", "Ranges on reported metrics": "Ranges"}
    col2 = {"PyTorch MLP": "#2f6fb0", "Random Forest": "#6aa84f", "Ranges on reported metrics": "#c8453c"}
    for k in order:
        ys = [r[k]["mean_macro_f1"] for r in S["seeds"]]
        a2.plot(range(len(seeds)), ys, "o-", ms=2.4, lw=0.9, color=col2[k], label=lab[k])
    a2.text(0, 0.86, "headline 0.820 (seed 42)", fontsize=4.8, ha="left")
    a2.set_xticks(range(len(seeds)), [f"seed {s}" for s in seeds], fontsize=5.2)
    a2.set_ylim(0.5, 1.0)
    a2.set_ylabel("mean macro-F1", fontsize=5.5)
    a2.tick_params(axis="y", labelsize=5.2)
    a2.legend(fontsize=4.8, frameon=False, ncol=3, loc="upper right")
    a2.set_title("(b) held-out test, five re-splits of the 135 traces", fontsize=5.6)
    # (c) GP RMSE
    m = ["Gaussian process", "Inverse distance", "Nearest neighbours", "Local mean", "Area mean"]
    v = [6.34, 6.83, 7.43, 10.95, 10.97]
    a3.bar(range(5), v, 0.6, color=["#2f6fb0", "#8a8fa0", "#8a8fa0", "#c9ccd6", "#c9ccd6"])
    for i, x in enumerate(v):
        a3.text(i, x + 0.25, f"{x:.2f}", ha="center", fontsize=5)
    a3.set_xticks(range(5), ["GP", "IDW", "k-NN", "Local\nmean", "Area\nmean"], fontsize=5.2)
    a3.set_ylim(0, 13)
    a3.set_ylabel("RSRP RMSE (dB)", fontsize=5.5)
    a3.tick_params(axis="y", labelsize=5.2)
    a3.set_title("(c) better-signal map, 5-fold spatial block CV (812 points)", fontsize=5.6)
    for a in (a1, a2, a3):
        a.spines[["top", "right"]].set_visible(False)
    fig.savefig(path, dpi=300, facecolor="white", bbox_inches="tight")
    plt.close(fig)


def crop(src, box, dst, width=1100):
    im = Image.open(src).convert("RGB").crop(box)
    ratio = width / im.size[0]
    im.resize((width, int(im.size[1] * ratio)), Image.LANCZOS).save(dst, optimize=True)


def verified(dst, width=1000):
    """Header, the last four timeline steps and the complaint text of the verified complaint, stacked into one picture."""
    im = Image.open(SHOTS / "17_complaint_verified.png").convert("RGB")
    parts = [im.crop((288, 88, 1030, 175)), im.crop((700, 190, 1408, 296)).resize((742, 111), Image.LANCZOS), im.crop((288, 318, 1030, 492))]
    gap = 6
    sheet = Image.new("RGB", (742, sum(p.size[1] for p in parts) + gap * 2), "white")
    y = 0
    for part in parts:
        sheet.paste(part, (0, y))
        y += part.size[1] + gap
    sheet.resize((width, int(sheet.size[1] * width / 742)), Image.LANCZOS).save(dst, optimize=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    architecture(OUT / "p_arch.png")
    flow(OUT / "p_flow.png")
    results_chart(OUT / "p_results.png")
    crop(SHOTS / "06_map_zone_details.png", (660, 330, 1392, 750), OUT / "p_zone.png", width=1000)
    verified(OUT / "p_verified.png")
    print("done")
