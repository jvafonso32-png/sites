#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Safe Personal-WhatsApp Batch Dispatcher over Chrome DevTools Protocol (port 9222).
Path: D:\agentes\scripts_autonomos\outbound_engine\wpp_cdp_sender.py

- Reads pending approved mobile leads from D:\agentes\workspace\leads_extraidos\b2b_leads_crm.csv
- Never sends duplicate messages (checks CSV status + existing outgoing messages in chat)
- Spaces sends with human jitter delays and persists CSV state after each lead
- Detaches cleanly via pw.stop() without closing the user's Chrome window
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import time
import urllib.parse
from datetime import datetime
from pathlib import Path
from typing import Any

CRM_CSV_PATH = Path(r"D:\agentes\workspace\leads_extraidos\b2b_leads_crm.csv")
SEND_LOG_PATH = Path(r"D:\agentes\workspace\outbound_logs\wpp_dispatch_log.jsonl")

BATCH_1_PRIORITY = (
    "Clínica Impactar Odontologia Moderna (Dentista em Lagoa Santa)",
    "Odontolago Lagoa Santa",
    "Clínica Odontológica Camila Keturin (CK Odontologia Especializada)",
    "Cristina P Marques",
    "JL Móveis e Imóveis",
)


def is_mobile_br_wa(digits: str) -> bool:
    return len(digits) >= 12 and digits.startswith("55") and digits[4] in ("9", "8", "7")


def load_crm_rows(csv_path: Path = CRM_CSV_PATH) -> tuple[list[str], list[dict[str, str]]]:
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader.fieldnames or []), list(reader)


def save_crm_rows(fieldnames: list[str], rows: list[dict[str, str]], csv_path: Path = CRM_CSV_PATH) -> None:
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def select_pending_mobile_leads(rows: list[dict[str, str]], limit: int = 5) -> list[dict[str, str]]:
    """Return pending approved mobile leads, prioritizing the approved Batch 1 showcase set first."""
    pending = [
        r for r in rows
        if r.get("approved") == "True"
        and r.get("status") == "PRONTO_PARA_ABORDAGEM"
        and is_mobile_br_wa(r.get("whatsapp", ""))
    ]
    priority_rank = {name: idx for idx, name in enumerate(BATCH_1_PRIORITY)}
    pending.sort(key=lambda r: (0 if r.get("name") in priority_rank else 1, priority_rank.get(r.get("name", ""), 999)))
    return pending[:limit]


def append_dispatch_log(entry: dict[str, Any]) -> None:
    SEND_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with SEND_LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def run_batch(
    port: int = 9222,
    limit: int = 5,
    min_delay: int = 45,
    max_delay: int = 75,
    dry_run: bool = True,
) -> dict[str, Any]:
    from playwright.sync_api import sync_playwright

    fieldnames, rows = load_crm_rows()
    targets = select_pending_mobile_leads(rows, limit=limit)

    if not targets:
        return {"ok": True, "dry_run": dry_run, "selected": 0, "results": [], "message": "Nenhum lead móvel pendente."}

    pw = sync_playwright().start()
    results: list[dict[str, Any]] = []
    try:
        browser = pw.chromium.connect_over_cdp(f"http://127.0.0.1:{port}")
        ctx = browser.contexts[0]
        wp_pages = [pg for pg in ctx.pages if "whatsapp" in pg.url]
        pg = wp_pages[0] if wp_pages else ctx.pages[0]
        if "whatsapp" not in pg.url:
            pg.goto("https://web.whatsapp.com/", wait_until="domcontentloaded", timeout=25000)

        pg.bring_to_front()
        logged_in = False
        for _ in range(15):
            if pg.locator('#pane-side, [data-testid="chat-list"], [aria-label*="Lista de conversas"]').count() > 0:
                logged_in = True
                break
            pg.wait_for_timeout(1000)
        if not logged_in:
            return {"ok": False, "error": "WHATSAPP_NOT_LOGGED_IN", "selected": len(targets), "results": []}

        if dry_run:
            return {
                "ok": True,
                "dry_run": True,
                "logged_in": True,
                "selected": len(targets),
                "targets": [
                    {
                        "name": t["name"],
                        "city": t["city"],
                        "whatsapp": t["whatsapp"],
                        "body_preview": t["first_touch_body"][:110] + "...",
                    }
                    for t in targets
                ],
            }

        for idx, lead in enumerate(targets):
            wa = lead["whatsapp"]
            body = lead["first_touch_body"]
            send_url = f"https://web.whatsapp.com/send?phone={wa}&text={urllib.parse.quote(body)}"
            pg.goto(send_url, wait_until="domcontentloaded", timeout=30000)

            composer_sel = 'footer div[contenteditable="true"][role="textbox"], div[contenteditable="true"][data-tab="10"]'
            invalid_sel = '[data-testid="popup-controls-ok"]'

            outcome = "TIMEOUT"
            for _ in range(45):
                if pg.locator(invalid_sel).count() > 0:
                    dialog_txt = pg.locator('[role="dialog"]').inner_text() if pg.locator('[role="dialog"]').count() > 0 else ""
                    if "inválid" in dialog_txt.lower() or "invalid" in dialog_txt.lower():
                        outcome = "INVALID_NUMBER"
                        pg.locator(invalid_sel).first.click()
                        break
                if pg.locator(composer_sel).count() > 0:
                    comp_txt = pg.locator(composer_sel).first.inner_text().strip()
                    if comp_txt:
                        outcome = "READY_TO_SEND"
                        break
                pg.wait_for_timeout(400)

            if outcome == "READY_TO_SEND":
                # Guard: never send a second outreach if outgoing messages already exist in chat
                has_outgoing = pg.locator(
                    '#main [data-id] [data-icon*="check"], '
                    '#main [data-id] [data-icon="msg-time"], '
                    '#main [data-id] [aria-label*="Enviad"], '
                    '#main [data-id] [aria-label*="Entregue"], '
                    '#main [data-id] [aria-label*="Lida"]'
                ).count() > 0
                if has_outgoing or pg.locator(".message-out").count() > 0:
                    outcome = "SKIP_ALREADY_CONTACTED"
                    lead["status"] = f"PULADO_JA_CONTATADO ({datetime.now().strftime('%Y-%m-%d %H:%M')})"
                else:
                    pg.wait_for_timeout(500)
                    send_btn = pg.locator('button[aria-label="Enviar"], button[aria-label="Send"], span[data-icon="send"], span[data-icon="wds-ic-send-filled"]')
                    if send_btn.count() > 0:
                        send_btn.first.click(timeout=3000)
                    else:
                        pg.locator(composer_sel).first.focus()
                        pg.keyboard.press("Enter")
                    remaining = "pending"
                    for _ in range(12):
                        pg.wait_for_timeout(300)
                        remaining = pg.locator(composer_sel).first.inner_text().strip() if pg.locator(composer_sel).count() > 0 else ""
                        if not remaining:
                            break
                    if not remaining:
                        outcome = "SENT"
                        lead["status"] = f"ENVIADO_WPP ({datetime.now().strftime('%Y-%m-%d %H:%M')})"
                        try:
                            import wpp_list_organizer
                            list_res = wpp_list_organizer.add_open_chat_to_list(pg, "Negócios")
                            if list_res in ("ADDED", "ALREADY_IN_LIST"):
                                cache = wpp_list_organizer.load_negocios_cache()
                                cache[wa] = datetime.now().isoformat(timespec="seconds")
                                wpp_list_organizer.save_negocios_cache(cache)
                        except Exception:
                            pass
                    else:
                        outcome = "SEND_NOT_CONFIRMED"
            elif outcome == "INVALID_NUMBER":
                lead["status"] = f"NUMERO_SEM_WHATSAPP ({datetime.now().strftime('%Y-%m-%d %H:%M')})"

            save_crm_rows(fieldnames, rows)
            record = {
                "ts": datetime.now().isoformat(timespec="seconds"),
                "name": lead["name"],
                "whatsapp": wa,
                "outcome": outcome,
                "status": lead["status"],
            }
            append_dispatch_log(record)
            results.append(record)

            if outcome == "SENT" and idx < len(targets) - 1:
                delay = random.randint(min_delay, max_delay)
                time.sleep(delay)

        return {"ok": True, "dry_run": False, "selected": len(targets), "results": results}
    finally:
        pw.stop()


def main() -> int:
    parser = argparse.ArgumentParser(description="Safe WhatsApp Web CDP batch dispatcher.")
    parser.add_argument("--port", type=int, default=9222)
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--min-delay", type=int, default=45)
    parser.add_argument("--max-delay", type=int, default=75)
    parser.add_argument("--send", action="store_true", help="Actually send messages (omit for dry-run).")
    args = parser.parse_args()
    res = run_batch(
        port=args.port,
        limit=args.limit,
        min_delay=args.min_delay,
        max_delay=args.max_delay,
        dry_run=not args.send,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
