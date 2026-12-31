"""使用 Playwright 调用本机 Chrome 生成网站运行截图。"""

from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SHOT_DIR = ROOT / "screenshots"
SHOT_DIR.mkdir(exist_ok=True)
BASE_URL = (ROOT / "index.html").as_uri()

DESKTOP_PAGES = [
    ("desktop-home.png", "home"),
    ("desktop-about.png", "about"),
    ("desktop-skills.png", "skills"),
    ("desktop-projects.png", "projects"),
    ("desktop-awards.png", "awards"),
    ("desktop-experience.png", "experience"),
    ("desktop-contact.png", "contact"),
]


def scroll_to(page, section):
    if section == "home":
        page.evaluate("window.scrollTo(0, 0)")
    else:
        page.evaluate(
            """(id) => {
                const el = document.getElementById(id);
                const top = el.getBoundingClientRect().top + window.scrollY - 82;
                window.scrollTo(0, Math.max(top, 0));
            }""",
            section,
        )
    page.wait_for_timeout(650)


with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)

    page = browser.new_page(viewport={"width": 1440, "height": 1000}, device_scale_factor=1)
    page.goto(f"{BASE_URL}?shot=1", wait_until="load")
    page.wait_for_timeout(1000)

    for filename, section in DESKTOP_PAGES:
        scroll_to(page, section)
        page.screenshot(path=str(SHOT_DIR / filename))
        print(f"OK {filename}")

    scroll_to(page, "awards")
    page.locator(".award-card").first.click()
    page.wait_for_selector(".modal.open", timeout=5000)
    page.wait_for_timeout(500)
    page.screenshot(path=str(SHOT_DIR / "desktop-award-modal.png"))
    print("OK desktop-award-modal.png")
    page.keyboard.press("Escape")
    page.wait_for_timeout(300)

    scroll_to(page, "contact")
    page.locator(".form-submit").click()
    page.wait_for_selector(".form-row.invalid", timeout=5000)
    page.wait_for_timeout(400)
    page.screenshot(path=str(SHOT_DIR / "desktop-form-validation.png"))
    print("OK desktop-form-validation.png")

    page.close()

    mobile = browser.new_page(
        viewport={"width": 390, "height": 844},
        device_scale_factor=2,
        is_mobile=True,
        has_touch=True,
    )
    mobile.goto(f"{BASE_URL}?shot=1", wait_until="load")
    mobile.wait_for_timeout(900)
    mobile.screenshot(path=str(SHOT_DIR / "mobile-home.png"))
    print("OK mobile-home.png")

    mobile.locator("#menuBtn").click()
    mobile.wait_for_selector(".mobile-menu.open", timeout=5000)
    mobile.wait_for_timeout(400)
    mobile.screenshot(path=str(SHOT_DIR / "mobile-menu.png"))
    print("OK mobile-menu.png")
    mobile.close()

    browser.close()
