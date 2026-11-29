"""Full viewer screenshots in a visible Chrome window (real GPU), paused after round 23 of seed 1."""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(sys.argv[1])
SEED, RD, CAM = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
CONDS = sys.argv[5:] or ["control", "red_only", "evaluation"]
URL = "http://127.0.0.1:8799/index.html?trace=traces/seed%04d_{}.json&round=%d" % (SEED, RD)

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=False, args=["--window-position=0,0"])
    page = browser.new_page(viewport={"width": 1600, "height": 1000}, device_scale_factor=2)
    for c in CONDS:
        page.goto(URL.format(c))
        page.wait_for_function("window.hawthorne && window.hawthorne.S && window.hawthorne.S.k >= %d" % (RD + 1), timeout=30000)
        page.wait_for_timeout(1500)                      # intro fade, bar animations
        page.get_by_role("button", name=CAM).click()     # camera mode: "Overview" or "Follow target"
        page.wait_for_timeout(4500)                      # camera flies in and settles
        page.screenshot(path=str(OUT / f"full_s{SEED}r{RD}_{CAM.split()[0].lower()}_{c}.png"))
        print(c, "saved")
    browser.close()
