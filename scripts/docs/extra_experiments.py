"""Extra measurements for the documents (results go to experiments/study/*.json).

    python scripts/docs/extra_experiments.py seeds        # 5 trace-split seeds: zone classifier robustness (venv python)
    python scripts/docs/extra_experiments.py thresholds   # detection-rule sensitivity on the replayed sample readings
    python scripts/docs/extra_experiments.py latency      # API response times on 127.0.0.1 (app must be running)
    python scripts/docs/extra_experiments.py errors       # where the zone classifier is wrong (venv python)

`seeds` and `errors` import the project's training code, so run them with venv\\Scripts\\python.
"""
from __future__ import annotations

import json
import sqlite3
import statistics
import sys
import time
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STUDY = ROOT / "experiments" / "study"
STUDY.mkdir(parents=True, exist_ok=True)


def save(name, data):
    (STUDY / name).write_text(json.dumps(data, indent=2), encoding="utf-8")
    print("saved", name, flush=True)


# ------------------------------------------------------------------------------------------ 1. seeds
def seeds():
    sys.path.insert(0, str(ROOT / "ml"))
    sys.path.insert(0, str(ROOT / "backend"))
    import numpy as np
    import pandas as pd
    import torch
    from sklearn.ensemble import RandomForestClassifier

    import train_classifier as T
    from _common import PROCESSED, seed_everything
    from app.ml.features import PROFILES

    torch.set_num_threads(4)
    df = pd.read_csv(PROCESSED / "lte_speed_clean.csv.gz", parse_dates=["ts"])
    out = {"seeds": [], "note": "each seed re-splits the 135 traces 70/15/15 (stratified by mobility), refits the model and scores the new held-out test traces"}
    for seed in (42, 1, 2, 3, 4):
        t = time.time()
        seed_everything(seed)
        split = T.split_traces(df, seed, False)
        dev_keys = split["train"] + split["val"]
        dev_f, Xdev_df, ydev = T.augmented(df, dev_keys)
        Xdev = Xdev_df.to_numpy()
        tr = dev_f.trace.isin(split["train"]).to_numpy()
        te_f, Xte_df, yte = T.augmented(df, split["test"])
        Xte = Xte_df.to_numpy()
        res = {"seed": seed, "test_traces": len(split["test"]), "test_rows": int(len(yte))}
        mlp = T.fit_model("PyTorch MLP", T.make_model("PyTorch MLP", seed, False, True), Xdev[tr], ydev[tr], Xdev[~tr], ydev[~tr])
        rf = RandomForestClassifier(n_estimators=100, min_samples_leaf=5, max_features="sqrt", max_samples=0.5,
                                    class_weight="balanced_subsample", n_jobs=-1, random_state=seed).fit(Xdev[tr], ydev[tr])
        preds = {"PyTorch MLP": mlp.predict_proba(Xte).argmax(axis=1), "Random Forest": rf.predict(Xte),
                 "Ranges on reported metrics": T.rule_on_reported(te_f)}
        for name, p in preds.items():
            by = T.by_profile(te_f, yte, p)
            res[name] = {"mean_macro_f1": by["mean_macro_f1"], "overall_accuracy": float((p == yte).mean()),
                         **{prof: by[prof]["macro_f1"] for prof in PROFILES}}
        res["seconds"] = round(time.time() - t, 1)
        out["seeds"].append(res)
        print(seed, {k: round(v["mean_macro_f1"], 3) for k, v in res.items() if isinstance(v, dict)}, res["seconds"], "s", flush=True)
    summary = {}
    for name in ("PyTorch MLP", "Random Forest", "Ranges on reported metrics"):
        vals = [r[name]["mean_macro_f1"] for r in out["seeds"]]
        accs = [r[name]["overall_accuracy"] for r in out["seeds"]]
        summary[name] = {"mean": float(np.mean(vals)), "std": float(np.std(vals)), "min": float(min(vals)), "max": float(max(vals)),
                         "accuracy_mean": float(np.mean(accs)), "accuracy_std": float(np.std(accs)),
                         "per_profile_mean": {p: float(np.mean([r[name][p] for r in out["seeds"]])) for p in PROFILES},
                         "per_profile_std": {p: float(np.std([r[name][p] for r in out["seeds"]])) for p in PROFILES}}
    out["summary"] = summary
    save("seed_study.json", out)


# ------------------------------------------------------------------------------------------ 2. errors
def errors():
    sys.path.insert(0, str(ROOT / "ml"))
    sys.path.insert(0, str(ROOT / "backend"))
    import joblib
    import numpy as np
    import pandas as pd

    import train_classifier as T
    from _common import MODELS, PROCESSED
    from app.ml.features import PROFILES
    from app.ml.signal_ranges import CLASSES

    meta = json.loads((ROOT / "experiments" / "classifier_20260922_163745" / "metrics.json").read_text(encoding="utf-8"))
    test_keys = meta["dataset"]["trace_files"]["test"]
    df = pd.read_csv(PROCESSED / "lte_speed_clean.csv.gz", parse_dates=["ts"])
    model = joblib.load(MODELS / "zone_classifier.joblib")
    obj = model["model"] if isinstance(model, dict) and "model" in model else model
    te_f, X, y = T.augmented(df, [k for k in test_keys if k in set(df.device_key)])
    p = obj.predict_proba(X.to_numpy()).argmax(axis=1)
    out = {"rows": int(len(y)), "overall_accuracy": float((p == y).mean())}
    # error by mobility and by technology family, and distance to the class boundary
    te_f = te_f.assign(y=y, p=p, wrong=(p != y))
    out["error_rate_by_profile"] = {pr: float(te_f[te_f.profile == pr].wrong.mean()) for pr in PROFILES}
    out["error_rate_by_mobility"] = {m: float(g.wrong.mean()) for m, g in te_f.groupby("mobility")}
    out["error_rate_by_family"] = {m: {"rate": float(g.wrong.mean()), "rows": int(len(g))} for m, g in te_f.groupby("family")}
    cm = np.zeros((3, 3), int)
    for a, b in zip(y, p):
        cm[a, b] += 1
    out["confusion_all_profiles"] = cm.tolist()
    adj = int(cm[0, 1] + cm[1, 0] + cm[1, 2] + cm[2, 1])
    far = int(cm[0, 2] + cm[2, 0])
    out["errors_adjacent_classes"] = adj
    out["errors_strong_vs_dead"] = far
    out["share_adjacent"] = adj / max(adj + far, 1)
    out["dead_predicted_as_strong"] = int(cm[2, 0])
    out["strong_predicted_as_dead"] = int(cm[0, 2])
    out["classes"] = list(CLASSES)
    save("error_analysis.json", out)
    print(json.dumps(out, indent=1)[:1500])


# ------------------------------------------------------------------------------------------ 3. thresholds
def thresholds():
    con = sqlite3.connect(ROOT / "data" / "app.db")
    rows = con.execute("select h3_cell, operator, ts, zone_label from readings where source='sample_dataset' and zone_label is not null order by h3_cell, operator, ts").fetchall()
    zones = defaultdict(list)
    for cell, op, ts, label in rows:
        zones[(cell, op)].append((datetime.fromisoformat(ts), label in ("Weak", "Dead")))
    actual = dict(con.execute("select status, count(*) from complaints where source='sample_dataset' group by 1").fetchall())

    def replay(win_min, min_n, share, persist_min):
        reg = dis = det = 0
        for series in zones.values():
            i0, state, start, detected = 0, None, None, None
            for i, (t, _) in enumerate(series):
                while series[i0][0] < t - timedelta(minutes=win_min):
                    i0 += 1
                win = series[i0:i + 1]
                n = len(win)
                bad = sum(b for _, b in win)
                is_bad = n >= min_n and bad / n >= share
                if state is None:
                    if is_bad:
                        state, detected = "detected", t
                        start = min(tt for tt, b in win if b)
                elif state == "detected":
                    if is_bad and t - start >= timedelta(minutes=persist_min):
                        reg += 1
                        state = "registered"
                        break
                    if n >= min_n and not is_bad and t > detected:
                        dis += 1
                        state = None
            if state == "detected":
                det += 1
        return {"registered": reg, "dismissed": dis, "still_detected": det}

    out = {"zones_with_readings": len(zones), "sample_readings": len(rows), "actual_engine_complaints_sample": actual, "grid": []}
    for share in (0.5, 0.6, 0.7, 0.8, 0.9):
        out["grid"].append({"param": "bad_share", "value": share, **replay(30, 8, share, 15)})
    for persist in (5, 15, 30, 60):
        out["grid"].append({"param": "persist_min", "value": persist, **replay(30, 8, 0.7, persist)})
    for min_n in (4, 8, 12, 20):
        out["grid"].append({"param": "min_readings", "value": min_n, **replay(30, min_n, 0.7, 15)})
    for win in (10, 30, 60):
        out["grid"].append({"param": "window_min", "value": win, **replay(win, 8, 0.7, 15)})
    save("threshold_study.json", out)
    for r in out["grid"]:
        print(r)


# ------------------------------------------------------------------------------------------ 4. latency
def _req(method, path, token=None, body=None, headers=None):
    h = {"Content-Type": "application/json", **(headers or {}), **({"Authorization": f"Bearer {token}"} if token else {})}
    req = urllib.request.Request("http://127.0.0.1:8202" + path, method=method, data=json.dumps(body).encode() if body is not None else None, headers=h)
    t = time.perf_counter()
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    return (time.perf_counter() - t) * 1000, (json.loads(data) if data else None)


def latency():
    import uuid
    tok = _req("POST", "/api/auth/login", body={"email": "engineer@signalscout.demo", "password": "Scout@2026"})[1]["access_token"]
    dev = _req("POST", "/api/devices", tok, {"name": "latency-test", "kind": "simulator"})[1]
    key, dev_id = dev["api_key"], dev["device"]["id"]
    now = datetime.utcnow()

    def readings(n, lat=18.9, lon=73.9):
        return {"readings": [{"client_uuid": uuid.uuid4().hex, "ts": (now - timedelta(seconds=i)).isoformat() + "Z", "lat": lat + i * 1e-5, "lon": lon,
                              "connected": True, "probes_sent": 3, "probes_ok": 3, "latency_ms": 60 + i % 40, "dl_mbps": 5.0, "ul_mbps": 2.0,
                              "operator": "Latency-Test"} for i in range(n)]}

    tests = [("GET /api/health", lambda: _req("GET", "/api/health")),
             ("GET /api/probe/ping", lambda: _req("GET", "/api/probe/ping")),
             ("POST /api/auth/login (bcrypt)", lambda: _req("POST", "/api/auth/login", body={"email": "engineer@signalscout.demo", "password": "Scout@2026"})),
             ("GET /api/coverage/hex", lambda: _req("GET", "/api/coverage/hex?days=3650", tok)),
             ("GET /api/analytics/summary", lambda: _req("GET", "/api/analytics/summary", tok)),
             ("GET /api/complaints", lambda: _req("GET", "/api/complaints?limit=50", tok)),
             ("GET /api/suggest (GP fit)", lambda: _req("GET", "/api/suggest?lat=51.8985&lon=-8.4756&operator=Operator%20A", tok)),
             ("GET /api/ml/models", lambda: _req("GET", "/api/ml/models", tok))]
    out = {"host": "127.0.0.1 (loopback, same PC as the server)", "runs": {}}
    for name, fn in tests:
        ms = [fn()[0] for _ in range(30 if "suggest" not in name else 15)]
        out["runs"][name] = {"n": len(ms), "median_ms": round(statistics.median(ms), 1), "p95_ms": round(sorted(ms)[int(len(ms) * 0.95) - 1], 1), "max_ms": round(max(ms), 1)}
        print(name, out["runs"][name], flush=True)
    for n in (1, 20, 200):
        ms = []
        for _ in range(10):
            ms.append(_req("POST", "/api/ingest/readings", None, readings(n), {"X-Device-Key": key})[0])
        out["runs"][f"POST /api/ingest/readings x{n}"] = {"n": len(ms), "median_ms": round(statistics.median(ms), 1), "p95_ms": round(sorted(ms)[int(len(ms) * 0.95) - 1], 1),
                                                           "max_ms": round(max(ms), 1), "ms_per_reading": round(statistics.median(ms) / n, 2)}
        print(n, out["runs"][f"POST /api/ingest/readings x{n}"], flush=True)
    try:
        _req("DELETE", f"/api/devices/{dev_id}", tok)
    except Exception as e:  # noqa: BLE001
        print("cleanup:", e)
    save("api_latency.json", out)


if __name__ == "__main__":
    {"seeds": seeds, "errors": errors, "thresholds": thresholds, "latency": latency}[sys.argv[1]]()
