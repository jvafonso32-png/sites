#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Keep an official Google Chrome session open with remote debugging on port 9222 for WhatsApp Web."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

CHROME_EXE = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
PROFILE_DIR = Path(r"D:\agentes\workspace\chrome_wpp_profile")
CDP_URL = "http://127.0.0.1:9222"


def launch_persistent_chrome(port: int = 9222, start_url: str = "https://web.whatsapp.com/") -> int:
    """Launch official Chrome with a dedicated workspace profile and wait until Chrome exits."""
    if not CHROME_EXE.exists():
        print(f"ERRO: Chrome não encontrado em {CHROME_EXE}", file=sys.stderr)
        return 1
    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(CHROME_EXE),
        f"--remote-debugging-port={port}",
        f"--user-data-dir={PROFILE_DIR}",
        "--no-first-run",
        "--no-default-browser-check",
        start_url,
    ]
    proc = subprocess.Popen(cmd)
    print(f"CHROME_STARTED pid={proc.pid} port={port} profile={PROFILE_DIR}", flush=True)
    return proc.wait()


def check_whatsapp_status(port: int = 9222) -> int:
    """Attach via CDP without closing Chrome and report WhatsApp Web login status."""
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    try:
        browser = pw.chromium.connect_over_cdp(f"http://127.0.0.1:{port}")
        ctx = browser.contexts[0]
        pages = [pg for pg in ctx.pages if "whatsapp" in pg.url]
        pg = pages[0] if pages else ctx.pages[0]
        if "whatsapp" not in pg.url:
            pg.goto("https://web.whatsapp.com/", wait_until="domcontentloaded", timeout=20000)
        pg.bring_to_front()
        pg.wait_for_timeout(3000)
        body = pg.inner_text("body")
        if "Escaneie para entrar" in body or "Use a câmera do seu celular" in body or "Conectar com número" in body:
            print("STATUS: AWAITING_QR")
        elif pg.locator('[data-testid="chat-list"], [aria-label*="Lista de conversas"], #pane-side').count() > 0:
            print("STATUS: LOGGED_IN")
        else:
            print(f"STATUS: LOADING_OR_OTHER title={pg.title()!r} snippet={body[:160]!r}")
        return 0
    finally:
        pw.stop()


def main() -> int:
    parser = argparse.ArgumentParser(description="Manage persistent Chrome CDP session for WhatsApp Web.")
    parser.add_argument("--status", action="store_true", help="Check WhatsApp Web login state over CDP.")
    parser.add_argument("--port", type=int, default=9222)
    args = parser.parse_args()
    return check_whatsapp_status(port=args.port) if args.status else launch_persistent_chrome(port=args.port)


if __name__ == "__main__":
    raise SystemExit(main())
