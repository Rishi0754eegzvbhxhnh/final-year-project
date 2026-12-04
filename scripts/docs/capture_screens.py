"""Capture every dashboard screen at 1440x900 into docs/screenshots (the app must be running on :5202 / :8202).

Run scripts/docs/demo_scenario.py first so the phone session, its complaint and the live zones are in the data.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
SHOTS = ROOT / "docs" / "screenshots"
WEB, API = "http://127.0.0.1:5202", "http://127.0.0.1:8202"


def shot(page, name, full=False, wait=2.5):
    time.sleep(wait)
    page.screenshot(path=str(SHOTS / f"{name}.png"), full_page=full)
    print("saved", name, flush=True)


def login(page, email):
    page.goto(f"{WEB}/login")
    page.get_by_label("Email").fill(email)
    page.locator("#password").fill("Scout@2026")
    page.get_by_role("button", name="Sign in", exact=True).click()
    page.wait_for_url("**/app**", timeout=20000)


def main():
    SHOTS.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", headless=True, args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        page.on("console", lambda m: print("[console error]", m.text[:200]) if m.type == "error" else None)

        page.goto(WEB + "/")
        shot(page, "01_landing", wait=8)           # the counters count up for a few seconds
        page.goto(WEB + "/login")
        shot(page, "02_login", wait=2)

        login(page, "admin@signalscout.demo")
        page.goto(f"{WEB}/app")
        shot(page, "03_dashboard", wait=6)

        # --- coverage map: the area where the phone measured, then the sample city
        page.goto(f"{WEB}/app/map")
        shot(page, "04_coverage_map_field_area", wait=9)
        sel = page.get_by_label("Area shown on the map")
        if sel.count():
            sel.click()
            opts = page.get_by_role("option")
            labels = [opts.nth(i).inner_text() for i in range(opts.count())]
            print("areas:", labels)
            for i, t in enumerate(labels):
                if t.startswith("Sample"):
                    opts.nth(i).click()
                    break
            else:
                page.keyboard.press("Escape")
            time.sleep(6)
        shot(page, "05_coverage_map_sample_city", wait=3)
        paths = page.locator("path.leaflet-interactive")
        print("hexagons on screen:", paths.count())
        if paths.count():
            paths.nth(min(paths.count() // 2, paths.count() - 1)).click(force=True)
            shot(page, "06_map_zone_details", wait=2.5)

        page.goto(f"{WEB}/app/analytics")
        shot(page, "07_analytics", wait=6)
        page.goto(f"{WEB}/app/analytics")
        page.mouse.wheel(0, 900)
        shot(page, "07b_analytics_lower", wait=3)

        page.goto(f"{WEB}/app/models")
        shot(page, "08_model_performance", wait=6)
        for i, y in enumerate((850, 1750, 2650), 1):
            page.goto(f"{WEB}/app/models")
            time.sleep(3)
            page.evaluate(f"window.scrollTo(0,{y})")
            shot(page, f"08{'bcd'[i-1]}_model_performance_{i}", wait=2.5)

        page.goto(f"{WEB}/app/connect")
        shot(page, "09_connect_phone", wait=4)
        page.goto(f"{WEB}/app/devices")
        shot(page, "10_devices", wait=4)
        page.goto(f"{WEB}/app/complaints")
        shot(page, "11_complaints_list", wait=4)
        page.goto(f"{WEB}/app/desk")
        shot(page, "12_operator_desk_all", wait=4)
        page.goto(f"{WEB}/app/settings")
        shot(page, "18_settings", wait=4)
        page.goto(f"{WEB}/app/admin/users")
        shot(page, "19_users", wait=3)
        page.goto(f"{API}/docs")
        shot(page, "29_api_docs", wait=4)

        # a field user's view of the dashboard
        ctx2 = browser.new_context(viewport={"width": 1440, "height": 900})
        p2 = ctx2.new_page()
        login(p2, "user@signalscout.demo")
        p2.goto(f"{WEB}/app")
        shot(p2, "30_dashboard_field_user", wait=6)
        browser.close()


if __name__ == "__main__":
    sys.exit(main())
