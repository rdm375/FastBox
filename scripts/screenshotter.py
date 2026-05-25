#!/usr/bin/env python

from pathlib import Path
from playwright.sync_api import sync_playwright

BASE_URL = "http://127.0.0.1:8000"
ADMIN_PASSWORD = "fastbox"

OUT = Path("static/screenshots")
OUT.mkdir(exist_ok=True)

PUBLIC_PAGES = [
    ("homepage", "/"),
    ("files-gallery", "/files"),
    ("files-list", "/files?view=list"),
    ("board", "/board"),
    ("chat", "/chat"),
    ("search", "/search?q=fastbox"),
]

ADMIN_PAGES = [
    ("admin-portal", "/admin"),
    ("stats", "/stats"),
    ("config", "/config"),
    ("moderation", "/moderation"),
    ("health", "/health"),
]


def capture(page, name, path):
    print(f"Capturing {name}...")
    page.goto(f"{BASE_URL}{path}")
    page.wait_for_load_state("networkidle")
    page.screenshot(path=str(OUT / f"{name}.png"), full_page=True)


with sync_playwright() as p:
    #browser = p.chromium.launch()
    browser = p.firefox.launch()
    page = browser.new_page(viewport={"width": 1440, "height": 1100})

    for name, path in PUBLIC_PAGES:
        capture(page, name, path)

    print("Logging into admin portal...")
    page.goto(f"{BASE_URL}/admin")
    page.fill('input[name="password"]', ADMIN_PASSWORD)
    page.click('button[type="submit"]')
    page.wait_for_load_state("networkidle")

    for name, path in ADMIN_PAGES:
        capture(page, name, path)

    browser.close()

print(f"Saved screenshots to {OUT.resolve()}")
