#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Targeted Reactivation Batch for Warm/Pending Vetor Norte Prospects.
Path: D:\agentes\scripts_autonomos\outbound_engine\wpp_monday_reactivation.py

Sends the approved zero-meeting R$ 790 / R$ 690 Pix reactivation messages
strictly once per target (updating CRM status to REATIVACAO_ANCORA_ENVIADA).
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


def _msg_post_mockup(short_name: str) -> str:
    return (
        f"Olá, equipe da {short_name}! Passando rapidinho só para facilitar caso tenha ficado corrido ou em dúvida sobre valores:\n\n"
        f"Não precisa marcar reunião nem ligação — consigo adaptar aquele esboço visual com as fotos e dados reais de vocês "
        f"e colocar no ar em domínio próprio + pré-triagem no WhatsApp em até *5 dias úteis* por *R$ 790* (ou *R$ 690 à vista no Pix*, sem mensalidade — condição de parceiros aqui da região).\n\n"
        f"Faz sentido fecharmos ainda este mês ou querem ajustar algum detalhe do visual?"
    )


REACTIVATION_QUEUE: list[dict[str, str]] = [
    {
        "name": "Clínica Impactar Odontologia Moderna (Dentista em Lagoa Santa)",
        "whatsapp": "5531992522751",
        "message": _msg_post_mockup("Clínica Impactar"),
    },
    {
        "name": "Clínica de Estética Prisma Lagoa Santa",
        "whatsapp": "5531996775274",
        "message": _msg_post_mockup("Clínica Prisma"),
    },
    {
        "name": "Clínica Veterinária Saúde Animal",
        "whatsapp": "5531983443921",
        "message": _msg_post_mockup("Clínica Saúde Animal"),
    },
    {
        "name": "Exattos Contabilidade",
        "whatsapp": "5531997789558",
        "message": _msg_post_mockup("Exattos Contabilidade"),
    },
    {
        "name": "Cristina P Marques",
        "whatsapp": "5531988551817",
        "message": (
            "Olá, pessoal! Passando só para deixar um dado prático caso a Dra. Cristina ainda esteja avaliando: "
            "como o site cadastrado no Google hoje está fora do ar, consigo colocar a nova página completa no ar em até *5 dias úteis* "
            "na condição da região por *R$ 790* (ou *R$ 690 à vista no Pix*, sem mensalidade).\n\n"
            "Se ela quiser ver uma prévia visual gratuita aqui pelo WhatsApp mesmo antes de decidir, é só me dar um ok!"
        ),
    },
    {
        "name": "BFS Advogados",
        "whatsapp": "5531985911342",
        "message": (
            "Olá, equipe da BFS Advogados! Passando só para deixar uma referência objetiva caso o Gustavo ainda queira avaliar: "
            "entregamos a página completa + triagem automática no WhatsApp em até *5 dias úteis*, sem mensalidade e sem precisar de reunião, "
            "por *R$ 790* (ou *R$ 690 à vista no Pix* — condição para empresas aqui da região).\n\n"
            "Se quiserem receber o esboço visual gratuito no WhatsApp antes de qualquer compromisso, só me avisar por aqui!"
        ),
    },
    {
        "name": "Primar Clinic Saúde e Estética",
        "whatsapp": "5531998161374",
        "message": (
            "Olá, equipe da Primar Clinic! Passando só para deixar uma referência objetiva caso a Diretoria ainda queira avaliar: "
            "entregamos a página completa + triagem automática no WhatsApp em até *5 dias úteis*, sem mensalidade e sem precisar de reunião, "
            "por *R$ 790* (ou *R$ 690 à vista no Pix* — condição para empresas aqui da região).\n\n"
            "Se quiserem receber o esboço visual gratuito no WhatsApp antes de qualquer compromisso, só me avisar por aqui!"
        ),
    },
    {
        "name": "Estúdio Corpo em Movimento",
        "whatsapp": "5531984177047",
        "message": (
            "Olá, pessoal do Estúdio Corpo em Movimento! Como vocês já estão desenvolvendo o site, "
            "se precisarem acoplar depois só a *pré-triagem inteligente no WhatsApp* (para o aluno já escolher modalidade e horário sem sobrecarregar a recepção, sem mensalidade), fico à disposição!"
        ),
    },
]


def load_crm() -> tuple[list[str], list[dict[str, str]]]:
    with CRM_CSV_PATH.open("r", encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f)
        return list(r.fieldnames or []), list(r)


def save_crm(fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    with CRM_CSV_PATH.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def run_reactivation(port: int = 9222, execute: bool = False, min_delay: int = 35, max_delay: int = 55) -> dict[str, Any]:
    fieldnames, rows = load_crm()
    by_name = {r["name"]: r for r in rows}

    pending = [
        item for item in REACTIVATION_QUEUE
        if not by_name.get(item["name"], {}).get("status", "").startswith(("REATIVACAO_ANCORA_ENVIADA", "RECUSOU"))
    ]

    if not execute:
        return {
            "ok": True,
            "execute": False,
            "pending_count": len(pending),
            "targets": [{"name": i["name"], "whatsapp": i["whatsapp"], "preview": i["message"][:95] + "..."} for i in pending],
        }

    from playwright.sync_api import sync_playwright

    composer_sel = 'footer div[contenteditable="true"][role="textbox"], div[contenteditable="true"][data-tab="10"]'
    pw = sync_playwright().start()
    results: list[dict[str, Any]] = []
    try:
        b = pw.chromium.connect_over_cdp(f"http://127.0.0.1:{port}")
        pg = [x for x in b.contexts[0].pages if "whatsapp" in x.url][0]
        pg.bring_to_front()

        for idx, item in enumerate(pending):
            wa = item["whatsapp"]
            pg.goto(f"https://web.whatsapp.com/send?phone={wa}&text={urllib.parse.quote(item['message'])}", wait_until="domcontentloaded", timeout=25000)
            outcome = "TIMEOUT"
            for _ in range(30):
                if pg.locator(composer_sel).count() > 0 and pg.locator(composer_sel).first.inner_text().strip():
                    outcome = "READY"
                    break
                pg.wait_for_timeout(900)

            if outcome == "READY":
                pg.wait_for_timeout(700)
                send_btn = pg.locator('button[aria-label="Enviar"], button[aria-label="Send"], span[data-icon="send"], span[data-icon="wds-ic-send-filled"]')
                if send_btn.count() > 0:
                    send_btn.first.click()
                else:
                    pg.locator(composer_sel).first.focus()
                    pg.keyboard.press("Enter")
                pg.wait_for_timeout(3500)
                rem = pg.locator(composer_sel).first.inner_text().strip() if pg.locator(composer_sel).count() > 0 else ""
                outcome = "SENT" if not rem else "SEND_NOT_CONFIRMED"

            now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
            status_str = (
                f"REATIVACAO_ANCORA_ENVIADA ({now_str})"
                if outcome == "SENT"
                else by_name.get(item["name"], {}).get("status", "")
            )
            if item["name"] in by_name and outcome == "SENT":
                by_name[item["name"]]["status"] = status_str
                save_crm(fieldnames, rows)

            rec = {"ts": datetime.now().isoformat(timespec="seconds"), "name": item["name"], "whatsapp": wa, "outcome": outcome, "status": status_str}
            results.append(rec)
            if outcome == "SENT":
                SEND_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
                with SEND_LOG_PATH.open("a", encoding="utf-8") as lf:
                    lf.write(json.dumps(rec, ensure_ascii=False) + "\n")
                if idx < len(pending) - 1:
                    time.sleep(random.randint(min_delay, max_delay))

        return {"ok": True, "execute": True, "results": results}
    finally:
        pw.stop()


def main() -> int:
    parser = argparse.ArgumentParser(description="Monday reactivation batch with R$ 790 / R$ 690 Pix anchor.")
    parser.add_argument("--port", type=int, default=9222)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--min-delay", type=int, default=35)
    parser.add_argument("--max-delay", type=int, default=55)
    args = parser.parse_args()
    res = run_reactivation(port=args.port, execute=args.execute, min_delay=args.min_delay, max_delay=args.max_delay)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
