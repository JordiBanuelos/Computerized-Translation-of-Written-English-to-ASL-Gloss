#!/usr/bin/env python3
"""Send ASL gloss to Deborah signing avatar page.

Usage:
    # Direct input:
    python scripts/send_to_deborah.py "NOW YOU GO WHERE"

    # From stdin (piped):
    echo "NOW YOU GO WHERE" | python scripts/send_to_deborah.py

    # Full pipeline:
    python scripts/english_to_gloss.py "Where are you going now?" | python scripts/send_to_deborah.py

    # Choose browser:
    python scripts/send_to_deborah.py --browser firefox "NOW YOU GO WHERE"
    python scripts/send_to_deborah.py -b safari "HELLO WORLD"

Supported browsers:
    chrome   - Google Chrome (default)
    firefox  - Mozilla Firefox
    safari   - Safari (macOS only)
    edge     - Microsoft Edge
    chromium - Chromium (downloaded by Playwright)

Configuration:
    Set DEBORAH_URL environment variable to override the default URL.
    Example: DEBORAH_URL="http://example.com/deborah" python scripts/send_to_deborah.py "HELLO"
"""

from __future__ import annotations

import argparse
import os
import sys

from playwright.sync_api import sync_playwright, Playwright


# ─── Configuration ───
DEBORAH_URL = "https://sign2me.aslproject.com/index.html"

# DOM selectors
TEXTAREA_SELECTOR = "#signInput"
BUTTON_SELECTOR = "#btnGenerate"

# Supported browsers
SUPPORTED_BROWSERS = ["chrome", "firefox", "safari", "edge", "chromium"]


def get_browser(p: Playwright, browser_name: str, headless: bool):
    """Get the appropriate browser instance based on browser name.
    
    Args:
        p: Playwright instance
        browser_name: Name of browser to launch
        headless: Whether to run headless
        
    Returns:
        Browser instance
    """
    browser_name = browser_name.lower()
    
    if browser_name == "chrome":
        return p.chromium.launch(headless=headless, channel="chrome")
    elif browser_name == "edge":
        return p.chromium.launch(headless=headless, channel="msedge")
    elif browser_name == "chromium":
        return p.chromium.launch(headless=headless)
    elif browser_name == "firefox":
        return p.firefox.launch(headless=headless)
    elif browser_name == "safari":
        return p.webkit.launch(headless=headless)
    else:
        print(f"❌ Unknown browser: {browser_name}", file=sys.stderr)
        print(f"   Supported: {', '.join(SUPPORTED_BROWSERS)}", file=sys.stderr)
        sys.exit(1)


def send_gloss_to_deborah(gloss: str, browser_name: str = "firefox", headless: bool = False) -> None:
    """Open Deborah page, fill gloss into textarea, click 'See it' button.

    Args:
        gloss: The ASL gloss string to send (e.g., "NOW YOU GO WHERE")
        browser_name: Browser to use (chrome, firefox, safari, edge, chromium)
        headless: If True, run browser without GUI (invisible)
    """
    print(f"🔤 Gloss: {gloss}", file=sys.stderr)
    print(f"🌐 Opening: {DEBORAH_URL}", file=sys.stderr)
    print(f"🖥️  Browser: {browser_name}", file=sys.stderr)

    with sync_playwright() as p:
        browser = get_browser(p, browser_name, headless)
        
        page = browser.new_page()
        
        # Navigate to the signing page
        page.goto(DEBORAH_URL, wait_until="domcontentloaded")
        print("✅ Page loaded", file=sys.stderr)

        # The page asynchronously fetches its vocabulary list on load, and the
        # callback that finishes loading the vocabulary also CLEARS the textarea
        # (signInput.value = ""). If we fill before that finishes, our text gets
        # wiped and the "See it" button has no vocabulary loaded. Wait for the
        # network to settle so that clearing has already happened.
        page.wait_for_selector(TEXTAREA_SELECTOR, state="visible")
        page.wait_for_selector(BUTTON_SELECTOR, state="visible")
        try:
            page.wait_for_load_state("networkidle", timeout=15000)
        except Exception:
            # Some assets (3D model streams) may keep the network busy; fall
            # back to a short fixed wait so the vocab fetch can complete.
            page.wait_for_timeout(3000)

        # Fill the gloss into the textarea, then confirm it stuck (re-fill once
        # if a late callback cleared it).
        page.fill(TEXTAREA_SELECTOR, gloss)
        if page.input_value(TEXTAREA_SELECTOR).strip() != gloss.strip():
            page.wait_for_timeout(1000)
            page.fill(TEXTAREA_SELECTOR, gloss)
        print(f"✅ Filled textarea with: {gloss}", file=sys.stderr)

        # Click the "See it" button
        page.click(BUTTON_SELECTOR)
        print("✅ Clicked 'See it' button", file=sys.stderr)

        # Wait for animation to play
        print("⏳ Waiting for animation...", file=sys.stderr)
        page.wait_for_timeout(5000)

        print("✅ Done!", file=sys.stderr)
        
        # Keep browser open for viewing
        input("Press Enter to close browser...")
        
        browser.close()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Send ASL gloss to Deborah signing avatar",
        epilog="Supported browsers: " + ", ".join(SUPPORTED_BROWSERS)
    )
    parser.add_argument(
        "gloss",
        nargs="*",
        help="ASL gloss string to send (or pipe via stdin)"
    )
    parser.add_argument(
        "-b", "--browser",
        choices=SUPPORTED_BROWSERS,
        default="chrome",
        help="Browser to use (default: chrome)"
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run browser in headless mode (no GUI)"
    )
    
    args = parser.parse_args()
    
    # Get gloss from args or stdin
    if args.gloss:
        gloss = " ".join(args.gloss)
    elif not sys.stdin.isatty():
        gloss = sys.stdin.read().strip()
    else:
        parser.print_help()
        sys.exit(1)

    if not gloss:
        print("Error: No gloss provided", file=sys.stderr)
        sys.exit(1)

    send_gloss_to_deborah(gloss, browser_name=args.browser, headless=args.headless)


if __name__ == "__main__":
    main()
