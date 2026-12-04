"""Result charts (PNG, 150 dpi) for the SignalScout documents, written to docs/charts/.

Every number is read from experiments/<run>/metrics.json and experiments/study/*.json (nothing is typed in by hand except
the confusion matrix check against docs/REPORT_FACTS.md).

    python scripts/docs/make_charts.py            (system python with matplotlib)

Colours are the Okabe-Ito colour-blind-safe palette; every class and method is also named in a legend or an axis label.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from doc_common import CHARTS, CLASSIFIER_RUN, GP_RUN, RADIO_RUN, exp, study  # noqa: E402

CHARTS.mkdir(parents=True, exist_ok=True)
BLUE, ORANGE, SKY, GREEN, VERM, PURPLE, YELLOW, GREY = "#0072B2", "#E69F00", "#56B4E9", "#009E73", "#D55E00", "#CC79A7", "#F0E442", "#8A8A8A"
CLASS_COL = {"Strong": GREEN, "Weak": ORANGE, "Dead": VERM}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 10, "axes.titleweight": "bold", "axes.labelsize": 9, "legend.frameon": False,
                     "axes.grid": True, "grid.color": "#E3E3E3", "grid.linewidth": 0.6, "axes.axisbelow": True})


def save(fig, name):
    fig.savefig(CHARTS / name, dpi=150, facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print("wrote", name)


C = exp(CLASSIFIER_RUN)
R = exp(RADIO_RUN)
G = exp(GP_RUN)
SEEDS = study("seed_study.json")
ERR = study("error_analysis.json")
THR = study("threshold_study.json")
LAT = study("api_latency.json")

# 01 cross-validated macro-F1 by device profile --------------------------------------------------------------------------
cv = C["cross_validation"]["results"]
profiles = [("full", "All metrics"), ("no_sinr_cqi", "No SINR / CQI"), ("level_only", "Level only"), ("rssi_only", "RSSI only")]
methods = [("Random Forest", BLUE), ("XGBoost", SKY), ("PyTorch MLP", GREEN), ("Ranges on reported metrics", VERM), ("Tuned single threshold", ORANGE)]
fig, ax = plt.subplots(figsize=(6.4, 3.5))
w = 0.16
x = np.arange(len(profiles))
for i, (m, col) in enumerate(methods):
    means = [cv[m][p]["mean"] for p, _ in profiles]
    stds = [cv[m][p]["std"] for p, _ in profiles]
    ax.bar(x + (i - 2) * w, means, w, yerr=stds, color=col, label=m + (" (chosen)" if m == "PyTorch MLP" else ""), capsize=2, error_kw={"lw": 0.8})
ax.set_xticks(x, [n for _, n in profiles])
ax.set_ylabel("Macro-F1 (mean over 5 folds, bars = std)")
ax.set_xlabel("Device profile (which metrics the device reports)")
ax.set_ylim(0, 1.2)
ax.set_yticks(np.arange(0, 1.01, 0.2))
ax.set_title("Cross-validated macro-F1 by method and device profile")
ax.legend(fontsize=7.5, ncol=3, loc="upper center")
save(fig, "01_cv_macro_f1_by_profile.png")

# 02 five-split study ----------------------------------------------------------------------------------------------------
sd = SEEDS["seeds"]
order = [s["seed"] for s in sd]
fig, ax = plt.subplots(figsize=(6.0, 3.4))
xs = np.arange(len(sd))
ax.axvspan(-0.4, 0.4, color="#FFF3CC", zorder=0)
for key, col, mk in (("PyTorch MLP", GREEN, "o"), ("Random Forest", BLUE, "s"), ("Ranges on reported metrics", VERM, "^")):
    ys = [s[key]["mean_macro_f1"] for s in sd]
    ax.plot(xs, ys, marker=mk, color=col, lw=1.4, ms=5, label=key)
    if key != "Ranges on reported metrics":
        for xi, yv in zip(xs, ys):
            ax.annotate(f"{yv:.3f}", (xi, yv), textcoords="offset points", xytext=(0, 6 if key == "PyTorch MLP" else -12), ha="center", fontsize=7, color=col)
sm = SEEDS["summary"]
ax.set_xticks(xs, [f"seed {s}" + ("\n(headline split)" if s == 42 else "") + f"\n{d['test_rows']:,} test rows" for s, d in zip(order, sd)], fontsize=7.5)
ax.set_ylabel("Macro-F1 (mean of the 4 device profiles)")
ax.set_xlabel("Random split of the 135 traces")
ax.set_ylim(0.5, 0.9)
ax.set_title("Zone classifier on five re-splits of the traces")
ax.text(0.99, 0.03, f"mean +/- std: MLP {sm['PyTorch MLP']['mean']:.3f} +/- {sm['PyTorch MLP']['std']:.3f}; RF {sm['Random Forest']['mean']:.3f} +/- {sm['Random Forest']['std']:.3f}; ranges {sm['Ranges on reported metrics']['mean']:.3f} +/- {sm['Ranges on reported metrics']['std']:.3f}",
        transform=ax.transAxes, ha="right", fontsize=7, color="#444")
ax.legend(fontsize=8, loc="lower left", bbox_to_anchor=(0.0, 0.1))
save(fig, "02_seed_study.png")

# 03 confusion matrix (test, MLP, all 81,859 rows) ----------------------------------------------------------------------
cm = np.array(C["test_overall_chosen"]["confusion"])
assert cm.tolist() == [[33962, 2799, 102], [5533, 22490, 1560], [756, 2794, 11863]], "confusion matrix differs from REPORT_FACTS.md"
norm = cm / cm.sum(axis=1, keepdims=True)
fig, ax = plt.subplots(figsize=(4.4, 3.8))
ax.grid(False)
ax.imshow(norm, cmap="Blues", vmin=0, vmax=1)
names = ["Strong", "Weak", "Dead"]
for i in range(3):
    for j in range(3):
        ax.text(j, i, f"{cm[i, j]:,}\n{norm[i, j] * 100:.1f} %", ha="center", va="center", fontsize=8.5, color="white" if norm[i, j] > 0.5 else "#222")
ax.set_xticks(range(3), names)
ax.set_yticks(range(3), names)
ax.set_xlabel("Predicted class")
ax.set_ylabel("True class (rule-derived label)")
ax.set_title("Zone classifier on the held-out test traces\n(81,859 rows, all four device profiles)")
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
save(fig, "03_confusion_matrix.png")

# 04 per-class precision / recall / F1 ----------------------------------------------------------------------------------
pc = C["test_overall_chosen"]["per_class"]
fig, ax = plt.subplots(figsize=(5.4, 3.2))
w = 0.26
for i, (k, col) in enumerate((("precision", BLUE), ("recall", ORANGE), ("f1", GREEN))):
    vals = [pc[c][k] for c in names]
    ax.bar(np.arange(3) + (i - 1) * w, vals, w, color=col, label={"f1": "F1"}.get(k, k.capitalize()))
    for xi, v in enumerate(vals):
        ax.text(xi + (i - 1) * w, v + 0.012, f"{v:.2f}", ha="center", fontsize=7)
ax.set_xticks(range(3), [f"{c}\n({pc[c]['support']:,} rows)" for c in names])
ax.set_ylim(0, 1.12)
ax.set_ylabel("Score")
ax.set_title("Precision, recall and F1 per class (test traces)")
ax.legend(fontsize=8, ncol=3, loc="upper center")
save(fig, "04_per_class_prf.png")

# 05 reliability diagram -------------------------------------------------------------------------------------------------
rel = C["calibration"]["reliability"]
fig, ax = plt.subplots(figsize=(4.6, 3.9))
ax.plot([0, 1], [0, 1], "--", color=GREY, lw=1, label="perfect calibration")
cnt = np.array([b["count"] for b in rel], dtype=float)
ax.plot([b["confidence"] for b in rel], [b["accuracy"] for b in rel], "-", color=BLUE, lw=1.2)
ax.scatter([b["confidence"] for b in rel], [b["accuracy"] for b in rel], s=20 + 160 * cnt / cnt.max(), color=BLUE, zorder=3,
           label=f"after temperature scaling (T = {C['temperature']:.2f}); size ~ rows")
ax.set_xlim(0.3, 1.0)
ax.set_ylim(0.3, 1.0)
ax.set_xlabel("Mean predicted confidence in the bin")
ax.set_ylabel("Observed accuracy in the bin")
ax.set_title("Reliability of the confidence (test traces)")
ax.text(0.98, 0.45, ha="right", s=f"ECE before scaling {C['calibration']['ece_before']:.3f}\nECE after scaling {C['calibration']['ece_after']:.3f}", fontsize=8.5, va="top",
        bbox={"boxstyle": "round", "fc": "#F4F4F4", "ec": "#CCCCCC"})
ax.legend(fontsize=7, loc="upper left")
save(fig, "05_calibration.png")

# 06 GP RMSE comparison --------------------------------------------------------------------------------------------------
fig, axs = plt.subplots(1, 2, figsize=(6.8, 3.3))
order_m = ["Gaussian Process", "Inverse distance", "Nearest neighbours", "Local mean", "Area mean"]
cols = [GREEN, BLUE, SKY, GREY, "#BBBBBB"]
for ax, tgt, ttl, unit in ((axs[0], "rsrp", "Signal level (RSRP)", "RMSE (dB)"), (axs[1], "log_dl", "Download speed", "RMSE (log10 Mbps)")):
    s = G["targets"][tgt]["block_cv_summary"]
    vals = [s[m]["rmse"] for m in order_m]
    ax.barh(order_m[::-1], vals[::-1], color=cols[::-1])
    for yi, v in enumerate(vals[::-1]):
        ax.text(v * 1.01, yi, f"{v:.2f}" if tgt == "rsrp" else f"{v:.3f}", va="center", fontsize=8)
    ax.set_xlim(0, max(vals) * 1.18)
    ax.set_xlabel(unit + " (lower is better)")
    ax.set_title(ttl)
    ax.grid(axis="y", visible=False)
axs[1].set_yticklabels([])
fig.suptitle("Better-signal predictor: 5-fold spatial block cross-validation (200 m blocks)", fontsize=9.5, fontweight="bold", y=1.02)
save(fig, "06_gp_rmse_comparison.png")

# 07 GP interval coverage ------------------------------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(4.8, 3.6))
nom = [50, 68, 80, 90, 95]
ax.plot([45, 100], [45, 100], "--", color=GREY, lw=1, label="ideal (empirical = nominal)")
for tgt, col, lab in (("rsrp", BLUE, "Signal level (RSRP)"), ("log_dl", ORANGE, "Download speed (log10)")):
    cov = G["targets"][tgt]["gp_interval_coverage"]
    ys = [cov[f"{n}%"] * 100 for n in nom]
    ax.plot(nom, ys, "o-", color=col, label=lab)
    for n, y in zip(nom, ys):
        ax.annotate(f"{y:.1f}", (n, y), textcoords="offset points", xytext=(0, 6 if tgt == "rsrp" else -12), ha="center", fontsize=7, color=col)
ax.set_xlabel("Nominal coverage of the predictive interval (%)")
ax.set_ylabel("Share of held-out points inside it (%)")
ax.set_xlim(45, 100)
ax.set_ylim(45, 100)
ax.set_title("Are the Gaussian Process uncertainty bands honest?")
ax.legend(fontsize=8, loc="upper left")
save(fig, "07_gp_interval_coverage.png")

# 08 radio-condition estimate against baselines --------------------------------------------------------------------------
pt, pz = R["test_per_speed_test"], R["test_per_zone"]
bl = R["baselines"]
items = [("XGBoost\nper test\n(1,200)", pt["accuracy"], pt["macro_f1"], GREEN), ("XGBoost\nper zone\n(52 zones)", pz["accuracy"], pz["macro_f1"], BLUE),
         ("Tuned speed\nthreshold\n(1,200)", bl["tuned_speed_threshold"]["accuracy"], bl["tuned_speed_threshold"]["macro_f1"], ORANGE),
         ("Always\nStrong\n(1,200)", bl["always_majority"]["accuracy"], bl["always_majority"]["macro_f1"], GREY)]
fig, ax = plt.subplots(figsize=(5.8, 3.4))
w = 0.34
for i, (lab, acc, f1, col) in enumerate(items):
    ax.bar(i - w / 2, acc, w, color=col)
    ax.bar(i + w / 2, f1, w, color=col, alpha=0.55, hatch="//", edgecolor="white")
    ax.text(i - w / 2, acc + 0.012, f"{acc * 100:.1f} %", ha="center", fontsize=7.5)
    ax.text(i + w / 2, f1 + 0.012, f"{f1:.3f}", ha="center", fontsize=7.5)
ax.bar([], [], color="#666", label="accuracy (solid)")
ax.bar([], [], color="#666", alpha=0.55, hatch="//", edgecolor="white", label="macro-F1 (hatched)")
ax.set_xticks(range(4), [it[0] for it in items], fontsize=7.5)
ax.set_ylim(0, 0.75)
ax.set_ylabel("Score on the held-out test traces")
ax.set_title("Radio condition estimated from phone speed tests")
ax.legend(fontsize=8, loc="upper right")
save(fig, "08_radio_estimate_baselines.png")

# 09 detection-rule sensitivity ------------------------------------------------------------------------------------------
grid = THR["grid"]
fig, axs = plt.subplots(1, 2, figsize=(6.8, 3.1), sharey=True)
for ax, par, std, ttl, xl in ((axs[0], "bad_share", 0.7, "Bad-share threshold", "Share of Weak or Dead readings needed"),
                              (axs[1], "persist_min", 15, "Persistence", "Minutes the zone must stay bad")):
    pts = [(g["value"], g["registered"]) for g in grid if g["param"] == par]
    xs_, ys_ = zip(*pts)
    ax.plot(xs_, ys_, "o-", color=BLUE)
    for xv, yv in pts:
        ax.annotate(str(yv), (xv, yv), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=8)
    sy = dict(pts)[std]
    ax.scatter([std], [sy], s=90, facecolors="none", edgecolors=VERM, linewidths=1.6, zorder=4, label="standard setting")
    ax.set_xlabel(xl)
    ax.set_title(ttl)
    ax.set_xticks(xs_)
    ax.set_ylim(0, 18)
axs[0].set_ylabel("Complaints registered (replay of 15,601 readings)")
axs[0].legend(fontsize=8, loc="upper right")
fig.suptitle("How many complaints the zone rules register when one setting changes", fontsize=9.5, fontweight="bold", y=1.02)
save(fig, "09_threshold_sensitivity.png")

# 10 API latency ---------------------------------------------------------------------------------------------------------
runs = LAT["runs"]
short = {"GET /api/health": "GET health", "GET /api/probe/ping": "GET probe ping", "POST /api/auth/login (bcrypt)": "POST login (bcrypt)",
         "GET /api/coverage/hex": "GET coverage/hex (95 zones)", "GET /api/analytics/summary": "GET analytics summary", "GET /api/complaints": "GET complaints (50)",
         "GET /api/suggest (GP fit)": "GET suggest (GP fit)", "GET /api/ml/models": "GET ml/models", "POST /api/ingest/readings x1": "POST ingest, 1 reading",
         "POST /api/ingest/readings x20": "POST ingest, 20 readings", "POST /api/ingest/readings x200": "POST ingest, 200 readings"}
rows = [(short[k], v["median_ms"], v["p95_ms"]) for k, v in runs.items()]
fig, ax = plt.subplots(figsize=(6.2, 4.2))
y = np.arange(len(rows))[::-1]
ax.barh(y + 0.2, [r[1] for r in rows], height=0.38, color=BLUE, label="median")
ax.barh(y - 0.2, [r[2] for r in rows], height=0.38, color=ORANGE, label="95th percentile")
ax.set_xscale("log")
ax.set_yticks(y, [r[0] for r in rows], fontsize=8)
for yi, r in zip(y, rows):
    ax.text(r[1] * 1.08, yi + 0.2, f"{r[1]:.1f}", va="center", fontsize=7)
    ax.text(r[2] * 1.08, yi - 0.2, f"{r[2]:.1f}", va="center", fontsize=7)
ax.set_xlim(0.8, 900)
ax.set_xlabel("Milliseconds (log scale), server and client on 127.0.0.1")
ax.set_title("API response time (10 to 30 calls per endpoint)")
ax.grid(axis="y", visible=False)
ax.legend(fontsize=8, loc="upper right")
save(fig, "10_api_latency.png")

# 11 error by profile and mobility --------------------------------------------------------------------------------------
fig, axs = plt.subplots(1, 2, figsize=(6.8, 3.2), sharey=True)
ep = ERR["error_rate_by_profile"]
labs = [("full", "All\nmetrics"), ("no_sinr_cqi", "No SINR\n/ CQI"), ("level_only", "Level\nonly"), ("rssi_only", "RSSI\nonly")]
vals = [ep[k] * 100 for k, _ in labs]
axs[0].bar([n for _, n in labs], vals, color=[GREEN, SKY, ORANGE, VERM])
for xi, v in enumerate(vals):
    axs[0].text(xi, v + 0.7, f"{v:.1f} %", ha="center", fontsize=8)
axs[0].set_title("By device profile")
axs[0].set_ylabel("Error rate on the test traces (%)")
em = ERR["error_rate_by_mobility"]
mob = sorted(em.items(), key=lambda kv: kv[1])
vals = [v * 100 for _, v in mob]
axs[1].bar([k.capitalize() for k, _ in mob], vals, color=BLUE)
for xi, v in enumerate(vals):
    axs[1].text(xi, v + 0.7, f"{v:.1f} %", ha="center", fontsize=8)
axs[1].set_title("By mode of travel")
axs[1].set_xlabel("")
for ax in axs:
    ax.set_ylim(0, 36)
    ax.grid(axis="x", visible=False)
fig.suptitle(f"Where the zone classifier is wrong (overall error {100 - ERR['overall_accuracy'] * 100:.1f} %)", fontsize=9.5, fontweight="bold", y=1.02)
save(fig, "11_error_by_profile_and_mobility.png")
