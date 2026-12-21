"""Run the actual UI in Chromium against a clean temporary SQLite database."""
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
out = root / "browser-screenshots"
out.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    server = subprocess.Popen([sys.executable, "-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", "8765"], cwd=root, env=dict(os.environ, DEMO_DB=tmp+"/demo.sqlite3"))
    url = "http://127.0.0.1:8765"
    try:
        for _ in range(100):
            try:
                with urllib.request.urlopen(url+"/health", timeout=1):
                    break
            except OSError:
                time.sleep(.1)
        else:
            raise RuntimeError("Server did not start")
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width":1440,"height":1050}, device_scale_factor=1)
            errors = []
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.goto(url)
            page.get_by_role("button", name="Run workflow").click()
            page.locator(".result-content").wait_for()
            assert page.locator("#error").inner_text() == ""
            page.screenshot(path=str(out/"workflow.png"), full_page=True, animations="disabled")
            action = page.locator("button.action").first
            before = page.locator(".result-status").inner_text()
            action.click()
            page.wait_for_function("(old)=>document.querySelector('.result-status')?.textContent !== old", arg=before)
            assert page.locator("#error").inner_text() == ""
            page.screenshot(path=str(out/"confirmed.png"), full_page=True, animations="disabled")
            with page.expect_download() as download:
                page.locator("a.download").click()
            assert download.value.suggested_filename.endswith((".pdf",".json"))
            page.reload()
            page.locator(".record").first.wait_for()
            assert page.locator(".record").count() == 1
            page.locator(".record").first.click()
            page.locator(".result-content").wait_for()
            assert page.locator(".result-status").inner_text() != before
            page.set_viewport_size({"width":390,"height":844})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.screenshot(path=str(out/"mobile.png"),full_page=True,animations="disabled")
            assert not errors, errors
            browser.close()
        print("Browser workflow, confirmation, export, persistence and mobile layout passed.")
    finally:
        server.terminate()
        server.wait(timeout=10)
