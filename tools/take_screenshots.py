"""Take the README pictures and the demo GIF from the running app, with real searches.

Needs: pip install playwright (it drives the Chrome already installed on the computer).
"""
import io
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import urlopen

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
PORT = 8599
URL = f"http://localhost:{PORT}"
IDEA = "A janitor turns out to be a mathematical genius and gets help from a therapist"
ARABIC_IDEA = "نحلة ترفع دعوى قضائية ضد البشر لأنهم يسرقون العسل"
SIZE = {"width": 1280, "height": 800}
WAIT = 240_000  # Gemini can be slow

frames: list[tuple[Image.Image, int]] = []


def frame(page, milliseconds: int) -> None:
    picture = Image.open(io.BytesIO(page.screenshot())).convert("RGB")
    frames.append((picture.resize((960, 600), Image.LANCZOS), milliseconds))


def scroll(page, top: int) -> None:
    page.mouse.move(2, 2)  # keep hover effects out of the pictures
    page.evaluate("y => document.querySelector('.stMain').scrollTo(0, y)", top)
    page.wait_for_timeout(500)


def full_page(page, name: str) -> None:
    height = page.evaluate("document.querySelector('.stMain').scrollHeight")
    page.set_viewport_size({"width": SIZE["width"], "height": height})
    page.wait_for_timeout(800)
    page.screenshot(path=DOCS / name)
    page.set_viewport_size(SIZE)
    page.wait_for_timeout(500)


def open_app(browser, scale: float):
    page = browser.new_page(viewport=SIZE, device_scale_factor=scale)
    page.goto(URL)
    page.wait_for_selector(".st-key-screen")
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(2500)
    return page


def search(page, idea: str) -> None:
    page.fill("textarea", idea)
    page.click(".st-key-yellow_find button")
    page.wait_for_selector(".ff-text h3", timeout=WAIT)
    page.wait_for_timeout(1500)


def main() -> None:
    DOCS.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel=None if "--bundled" in sys.argv else "chrome")
        page = open_app(browser, 1.5)
        page.screenshot(path=DOCS / "search.png")
        frame(page, 1500)
        box = page.locator("textarea")
        for end in range(8, len(IDEA) + 8, 8):
            box.fill(IDEA[:end])
            frame(page, 130)
        frame(page, 900)
        search(page, IDEA)
        scroll(page, 0)
        frame(page, 2200)
        scroll(page, 260)
        frame(page, 3000)
        scroll(page, 0)
        full_page(page, "results.png")
        print("comparison done", flush=True)
        page.click(".st-key-yellow_lines button")
        page.wait_for_selector(".st-key-card_2", timeout=WAIT)
        page.wait_for_timeout(1500)
        scroll(page, 5000)
        frame(page, 3500)
        page.locator(".st-key-band_lines").screenshot(path=DOCS / "loglines.png")
        print("loglines done", flush=True)
        page.click(".st-key-nav_off button")
        page.wait_for_selector(".ff-chart")
        page.wait_for_timeout(1000)
        frame(page, 2200)
        full_page(page, "collection.png")
        page.close()

        page = open_app(browser, 1.5)
        page.click("text=العربية")
        page.wait_for_timeout(1500)
        frame(page, 1500)
        search(page, ARABIC_IDEA)
        scroll(page, 0)
        frame(page, 3000)
        full_page(page, "arabic.png")
        browser.close()
    colours = [f.quantize(128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for f, _ in frames]
    colours[0].save(DOCS / "demo.gif", save_all=True, append_images=colours[1:],
                    duration=[ms for _, ms in frames], loop=0, optimize=True)
    for f in sorted(DOCS.iterdir()):
        print(f.name, f"{f.stat().st_size / 1e6:.2f} MB")
    print("SCREENSHOTS OK")


if __name__ == "__main__":
    app = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "app.py", "--server.headless", "true",
                            "--server.address", "localhost", "--server.port", str(PORT)], cwd=ROOT)
    try:
        for _ in range(60):
            try:
                urlopen(URL, timeout=2)
                break
            except OSError:
                time.sleep(1)
        main()
    finally:
        app.terminate()
