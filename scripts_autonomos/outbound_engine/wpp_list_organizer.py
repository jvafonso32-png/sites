#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fast WhatsApp Web chat navigator, Negócios list organizer, and declined-chat cleaner.
Path: D:\agentes\scripts_autonomos\outbound_engine\wpp_list_organizer.py
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

CRM_CSV_PATH = Path(r"D:\agentes\workspace\leads_extraidos\b2b_leads_crm.csv")
CACHE_PATH = Path(r"D:\agentes\workspace\outbound_logs\wpp_negocios_cache.json")


def format_br_tail(wa: str) -> str:
    """Return last 8 digits formatted as XXXX-XXXX for instant WhatsApp Web sidebar search."""
    digits = re.sub(r"\D", "", wa or "")
    if len(digits) < 8:
        return digits
    tail8 = digits[-8:]
    return f"{tail8[:4]}-{tail8[4:]}"


def open_chat_fast(pg: Any, wa: str, fallback_goto: bool = True) -> bool:
    """Open an existing WhatsApp chat via sidebar search (~1s) instead of full page reload."""
    if pg.locator("[role='application'] ul, [role='menu'], [role='dialog']").count() > 0:
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(150)

    tail = format_br_tail(wa)
    sb = pg.locator("#side [role='textbox']")
    if sb.count() > 0 and tail:
        try:
            clear_btn = pg.locator("#side button[aria-label*='Limpar'], #side button[aria-label*='Cancelar']")
            if clear_btn.count() > 0:
                clear_btn.first.click(timeout=1500)
                pg.wait_for_timeout(100)
            sb.first.click(timeout=3000)
            pg.keyboard.press("Control+A")
            pg.keyboard.press("Backspace")
            sb.first.type(tail, delay=2)
            match = pg.locator(f"#pane-side span[title*='{tail}']")
            try:
                match.first.wait_for(state="visible", timeout=2400)
                match.first.click(timeout=2500)
                if clear_btn.count() > 0:
                    clear_btn.first.click(timeout=1500)
                pg.locator("#main header").first.wait_for(state="visible", timeout=2500)
                pg.wait_for_timeout(200)
                return True
            except Exception:
                if clear_btn.count() > 0:
                    clear_btn.first.click(timeout=1500)
        except Exception:
            pass

    if not fallback_goto:
        return False

    pg.goto(f"https://web.whatsapp.com/send?phone={wa}", wait_until="domcontentloaded", timeout=15000)
    try:
        pg.locator("#main header button[aria-label='Mais opções']").first.wait_for(state="visible", timeout=9000)
        pg.wait_for_timeout(300)
        return True
    except Exception:
        return False


def load_negocios_cache(cache_path: Path = CACHE_PATH) -> dict[str, str]:
    if not cache_path.exists():
        return {}
    try:
        data = json.loads(cache_path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save_negocios_cache(cache: dict[str, str], cache_path: Path = CACHE_PATH) -> None:
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")


def select_contacted_leads(csv_path: Path = CRM_CSV_PATH) -> list[dict[str, str]]:
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    return [
        r for r in rows
        if (r.get("whatsapp") or "").strip()
        and not (r.get("status") or "").startswith(("PRONTO_PARA_ABORDAGEM", "DESCARTADO", "RECUSOU"))
    ]


def select_declined_leads(csv_path: Path = CRM_CSV_PATH) -> list[dict[str, str]]:
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    return [
        r for r in rows
        if (r.get("whatsapp") or "").strip()
        and (r.get("status") or "").startswith("RECUSOU")
    ]


def add_open_chat_to_list(pg: Any, list_name: str = "Negócios") -> str:
    """Add currently open #main WhatsApp chat to `list_name` idempotently."""
    more_btn = pg.locator("#main header button[aria-label='Mais opções']")
    if more_btn.count() == 0:
        return "NO_MENU_BUTTON"

    more_btn.first.click(timeout=3000)
    pg.wait_for_timeout(300)

    add_opt = pg.get_by_text("Adicionar à lista", exact=True)
    mudar_opt = pg.get_by_text("Mudar lista", exact=True)

    if add_opt.count() > 0:
        add_opt.first.click(timeout=3000)
        pg.wait_for_timeout(350)
        target = pg.get_by_text(list_name, exact=True)
        if target.count() == 0:
            return "LIST_NOT_FOUND"
        target.last.click(timeout=3000)
        pg.wait_for_timeout(250)
        return "ADDED"

    if mudar_opt.count() > 0:
        mudar_opt.first.click(timeout=3000)
        pg.wait_for_timeout(350)
        is_checked = pg.evaluate("""(listName) => {
            const spans = Array.from(document.querySelectorAll(`span[title="${listName}"]`));
            if (!spans.length) return null;
            const s = spans[spans.length - 1];
            const btn = s.closest('button');
            const color = getComputedStyle(s).color || '';
            const bg = btn ? (getComputedStyle(btn).backgroundColor || '') : '';
            const parseRgb = (str) => {
                const m = str.match(/\\d+/g);
                return m ? m.slice(0, 3).map(Number) : [0, 0, 0];
            };
            const [cr, cg] = parseRgb(color);
            const [br, bg_] = parseRgb(bg);
            return (cg > cr + 20) || (bg_ > br + 15);
        }""", list_name)
        if is_checked is None:
            return "LIST_NOT_FOUND"
        if is_checked:
            if pg.locator("[role='application'] ul, [role='menu']").count() > 0:
                pg.keyboard.press("Escape")
                pg.wait_for_timeout(120)
            return "ALREADY_IN_LIST"
        pg.get_by_text(list_name, exact=True).last.click(timeout=3000)
        pg.wait_for_timeout(250)
        if pg.locator("[role='application'] ul, [role='menu']").count() > 0:
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(120)
        return "ADDED"

    return "LIST_OPTION_NOT_FOUND"


def delete_open_chat(pg: Any) -> str:
    """Delete currently open #main WhatsApp chat permanently."""
    more_btn = pg.locator("#main header button[aria-label='Mais opções']")
    if more_btn.count() == 0:
        return "NO_MENU_BUTTON"
    more_btn.first.click(timeout=3000)
    pg.wait_for_timeout(300)
    del_opt = pg.get_by_text("Apagar conversa", exact=True)
    if del_opt.count() == 0:
        return "DELETE_OPTION_NOT_FOUND"
    del_opt.first.click(timeout=3000)
    pg.wait_for_timeout(350)
    dlg = pg.locator("[role='dialog']").last
    confirm_btn = dlg.locator("button:has-text('Apagar')")
    if confirm_btn.count() == 0:
        return "CONFIRM_BUTTON_NOT_FOUND"
    confirm_btn.first.click(timeout=3000)
    pg.wait_for_timeout(500)
    return "DELETED"


def organize_contacted_leads(
    list_name: str = "Negócios",
    port: int = 9222,
    execute: bool = False,
    force: bool = False,
) -> dict[str, Any]:
    all_targets = select_contacted_leads()
    cache = load_negocios_cache()
    targets = all_targets if force else [t for t in all_targets if t["whatsapp"].strip() not in cache]

    if not execute:
        return {
            "ok": True,
            "execute": False,
            "list_name": list_name,
            "total_contacted": len(all_targets),
            "pending_to_move": len(targets),
            "cached": len(all_targets) - len(targets),
            "sample": [{"name": t["name"], "whatsapp": t["whatsapp"], "status": t["status"]} for t in targets[:10]],
        }

    if not targets:
        return {"ok": True, "execute": True, "list_name": list_name, "total": 0, "summary": {"CACHED_SKIP": len(all_targets)}, "results": []}

    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    results: list[dict[str, str]] = []
    try:
        b = pw.chromium.connect_over_cdp(f"http://127.0.0.1:{port}")
        pg = [x for x in b.contexts[0].pages if "whatsapp" in x.url][0]
        pg.bring_to_front()

        for lead in targets:
            wa = lead["whatsapp"].strip()
            if not open_chat_fast(pg, wa, fallback_goto=True):
                results.append({"name": lead["name"], "whatsapp": wa, "outcome": "CHAT_LOAD_TIMEOUT"})
                continue
            outcome = add_open_chat_to_list(pg, list_name=list_name)
            if outcome in ("ADDED", "ALREADY_IN_LIST"):
                cache[wa] = datetime.now().isoformat(timespec="seconds")
                save_negocios_cache(cache)
            results.append({"name": lead["name"], "whatsapp": wa, "outcome": outcome})

        summary: dict[str, int] = {}
        for r in results:
            summary[r["outcome"]] = summary.get(r["outcome"], 0) + 1
        return {"ok": True, "execute": True, "list_name": list_name, "total": len(targets), "summary": summary, "results": results}
    finally:
        pw.stop()


def delete_declined_leads(port: int = 9222, execute: bool = False) -> dict[str, Any]:
    targets = select_declined_leads()
    if not execute:
        return {
            "ok": True,
            "execute": False,
            "count": len(targets),
            "targets": [{"name": t["name"], "whatsapp": t["whatsapp"], "status": t["status"]} for t in targets],
        }

    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    results: list[dict[str, str]] = []
    cache = load_negocios_cache()
    try:
        b = pw.chromium.connect_over_cdp(f"http://127.0.0.1:{port}")
        pg = [x for x in b.contexts[0].pages if "whatsapp" in x.url][0]
        pg.bring_to_front()

        for lead in targets:
            wa = lead["whatsapp"].strip()
            if not open_chat_fast(pg, wa, fallback_goto=True):
                results.append({"name": lead["name"], "whatsapp": wa, "outcome": "CHAT_LOAD_TIMEOUT"})
                continue
            outcome = delete_open_chat(pg)
            if outcome == "DELETED" and wa in cache:
                cache.pop(wa, None)
                save_negocios_cache(cache)
            results.append({"name": lead["name"], "whatsapp": wa, "outcome": outcome})

        return {"ok": True, "execute": True, "total": len(targets), "results": results}
    finally:
        pw.stop()


def main() -> int:
    parser = argparse.ArgumentParser(description="Move contacted CRM leads into Negócios or delete declined chats.")
    parser.add_argument("--list-name", default="Negócios")
    parser.add_argument("--port", type=int, default=9222)
    parser.add_argument("--delete-declined", action="store_true")
    parser.add_argument("--force", action="store_true", help="Re-check even already cached leads.")
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    if args.delete_declined:
        res = delete_declined_leads(port=args.port, execute=args.execute)
    else:
        res = organize_contacted_leads(list_name=args.list_name, port=args.port, execute=args.execute, force=args.force)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
