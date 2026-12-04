"""End-to-end demo scenario with an emulated Android phone, captured as screenshots for the documents.

Mirrors docs/09_TESTING.md section 4: the REAL field-probe page runs in Chrome with scripted GPS positions and a
switchable connection; its requests carry a mobile-network address (Airtel range) as they do through the tunnel.
An engineer then works the complaint on the operator desk and new readings verify the fix.

    python scripts/docs/demo_scenario.py            (the API on :8202 and the dashboard on :5202 must be running)
"""
from __future__ import annotations

import json
import re
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
SHOTS = ROOT / "docs" / "screenshots"
SHOTS.mkdir(parents=True, exist_ok=True)
WEB, API = "http://127.0.0.1:5202", "http://127.0.0.1:8202"
AIRTEL_IP = "27.57.220.10"          # inside AS45609 (Bharti Airtel mobile), found in the committed iptoasn table
P0 = (17.38500, 78.48670)            # strong spot
P1 = (17.38180, 78.48350)            # about 480 m south-west: the dead spot
LOG = []


def say(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)
    LOG.append(msg)


def api(method, path, token=None, body=None):
    req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json", **({"Authorization": f"Bearer {token}"} if token else {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read()
        return json.loads(raw) if raw else None


def login(email):
    return api("POST", "/api/auth/login", body={"email": email, "password": "Scout@2026"})["access_token"]


def shot(page, name, full=False):
    path = SHOTS / f"{name}.png"
    page.screenshot(path=str(path), full_page=full)
    say(f"saved {path.name}")


def tab(pg, name):
    """Click a bottom-bar tab of the probe (its label may carry a badge such as 'Sync 28')."""
    pg.get_by_role("navigation", name="Probe").get_by_role("button", name=re.compile(rf"(^|\s){name}$")).click()


def walk(ctx, start, end, seconds, step_s=5, jitter=0.00003):
    """Move the emulated GPS from start to end over `seconds` (a reading is taken every ~5 s)."""
    n = max(int(seconds / step_s), 1)
    for i in range(n):
        f = (i + 1) / n
        lat = start[0] + (end[0] - start[0]) * f + (jitter if i % 2 else -jitter)
        lon = start[1] + (end[1] - start[1]) * f + (jitter if i % 2 else -jitter)
        ctx.set_geolocation({"latitude": lat, "longitude": lon, "accuracy": 8})
        time.sleep(step_s)


def main():
    admin = login("admin@signalscout.demo")
    before = api("GET", "/api/admin/settings", admin)
    api("POST", "/api/admin/settings/preset/demo", admin)
    say("demo thresholds applied")

    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", headless=True,
                                     args=["--use-gl=swiftshader", "--disable-gpu-vsync", "--enable-unsafe-swiftshader"])
        phone = browser.new_context(
            viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True,
            user_agent="Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Mobile Safari/537.36",
            geolocation={"latitude": P0[0], "longitude": P0[1], "accuracy": 8}, permissions=["geolocation"],
            extra_http_headers={"X-Forwarded-For": AIRTEL_IP}, reduced_motion="no-preference")
        pg = phone.new_page()
        pg.on("console", lambda m: say(f"[phone console {m.type}] {m.text[:160]}") if m.type in ("error",) else None)

        # --- sign in on the phone and register it
        pg.goto(f"{WEB}/login?next=/probe")
        pg.get_by_label("Email").fill("user@signalscout.demo")
        pg.locator("#password").fill("Scout@2026")
        pg.get_by_role("button", name="Sign in", exact=True).click()
        pg.get_by_role("button", name="Register and continue").wait_for(timeout=20000)
        shot(pg, "20_probe_register")
        pg.get_by_role("button", name="Register and continue").click()
        pg.get_by_role("button", name="Start measuring").wait_for(timeout=20000)

        # --- probe settings: a reading every 5 s
        tab(pg, "Settings")
        pg.get_by_role("combobox").nth(1).click()
        pg.get_by_role("option", name="5 seconds").click()
        pg.get_by_role("combobox").nth(2).click()
        pg.get_by_role("option", name="30 s").click()
        time.sleep(0.5)
        shot(pg, "27_probe_settings")
        tab(pg, "Live")

        # --- measure in the strong area
        pg.get_by_role("button", name="Start measuring").click()
        say("phone: measuring in the strong area")
        walk(phone, P0, (P0[0] + 0.0002, P0[1] + 0.0002), 55)
        shot(pg, "21_probe_live_strong")
        tab(pg, "Readings")
        time.sleep(1.5)
        shot(pg, "24_probe_readings")
        tab(pg, "Live")

        # --- walk to the dead spot and lose the connection
        walk(phone, (P0[0] + 0.0002, P0[1] + 0.0002), P1, 30)
        phone.set_offline(True)
        say("phone: offline in the dead spot")
        walk(phone, P1, P1, 140, jitter=0.00001)
        shot(pg, "22_probe_live_dead")
        tab(pg, "Better signal")
        time.sleep(2)
        shot(pg, "25_probe_better_signal")
        tab(pg, "Sync")
        time.sleep(1)
        shot(pg, "26_probe_sync_queue")

        # --- connection returns: the queue syncs with the original times
        phone.set_offline(False)
        say("phone: back online")
        time.sleep(14)
        shot(pg, "28_probe_sync_done")
        tab(pg, "Live")

        # --- the complaint should now be registered
        eng = login("engineer@signalscout.demo")
        cid = None
        for _ in range(20):
            page = api("GET", "/api/complaints?limit=100&source=phone", eng)
            items = page["items"] if isinstance(page, dict) else page
            for c in items:
                if c.get("source") == "phone" and c["status"] in ("registered", "detected"):
                    cid = c["id"]
            if cid and any(c["id"] == cid and c["status"] == "registered" for c in items):
                break
            time.sleep(3)
        say(f"complaint under test: id={cid}")
        if not cid:
            raise SystemExit("no phone complaint appeared")

        # --- engineer works the complaint
        desk = browser.new_context(viewport={"width": 1440, "height": 900})
        dp = desk.new_page()
        dp.goto(f"{WEB}/login")
        dp.get_by_label("Email").fill("engineer@signalscout.demo")
        dp.locator("#password").fill("Scout@2026")
        dp.get_by_role("button", name="Sign in", exact=True).click()
        dp.wait_for_url("**/app**", timeout=20000)
        dp.goto(f"{WEB}/app/desk")
        time.sleep(4)
        shot(dp, "13_operator_desk")
        dp.goto(f"{WEB}/app/complaints/{cid}")
        time.sleep(5)
        shot(dp, "14_complaint_registered")
        for label in ("Acknowledge", "Start work", "Mark resolved"):
            dp.get_by_role("button", name=label).first.click()
            time.sleep(1)
            if label == "Mark resolved":
                dp.get_by_placeholder("What was done").fill("Antenna tilt corrected on sector 2 (demonstration entry)")
                shot(dp, "15_complaint_resolve_dialog")
            dp.get_by_role("dialog").get_by_role("button", name=label).click()
            time.sleep(2)
        say("engineer: resolved")
        shot(dp, "16_complaint_resolved_waiting")

        # --- the phone measures the zone again with good service
        tab(pg, "Live")
        walk(phone, P1, P1, 40, jitter=0.00001)
        time.sleep(6)
        dp.reload()
        time.sleep(5)
        shot(dp, "17_complaint_verified")
        shot(dp, "17b_complaint_verified_full", full=True)
        state = api("GET", f"/api/complaints/{cid}", eng)
        say(f"final status: {state['status']} verification: {state.get('verification')}")
        shot(pg, "23_probe_live_after_fix")
        browser.close()

    (ROOT / "docs" / "screenshots" / "_scenario_log.json").write_text(json.dumps({"complaint_id": cid, "status": state["status"],
                                                                                  "verification": state.get("verification"), "log": LOG}, indent=1), encoding="utf-8")
    # leave the thresholds as the app ships them
    api("POST", "/api/admin/settings/preset/standard", admin)
    say("standard thresholds restored")


if __name__ == "__main__":
    sys.exit(main())
