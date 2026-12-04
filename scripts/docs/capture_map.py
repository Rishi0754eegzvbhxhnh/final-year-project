"""Re-capture the map screens: the sample city (Cork replay) and a zone-detail panel."""
import sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
SHOTS = ROOT / "docs" / "screenshots"
WEB = "http://127.0.0.1:5202"

with sync_playwright() as pw:
    b = pw.chromium.launch(channel="chrome", headless=True, args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    p = b.new_context(viewport={"width": 1440, "height": 900}).new_page()
    p.goto(f"{WEB}/login")
    p.get_by_label("Email").fill("admin@signalscout.demo")
    p.locator("#password").fill("Scout@2026")
    p.get_by_role("button", name="Sign in", exact=True).click()
    p.wait_for_url("**/app**")
    p.goto(f"{WEB}/app/map")
    time.sleep(9)
    p.mouse.click(745, 585)
    time.sleep(3)
    p.screenshot(path=str(SHOTS / "06_map_zone_details.png"))
    p.get_by_label("Close zone details").click()
    p.get_by_label("Area shown on the map").click()
    p.get_by_role("option", name="51.91").click()
    time.sleep(9)
    p.screenshot(path=str(SHOTS / "05_coverage_map_sample_city.png"))
    b.close()
