#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
B2B Lead Technical Auditor, Pain-Point Scorer & Assertive First-Touch Engine.
Path: D:\agentes\scripts_autonomos\outbound_engine\lead_auditor.py

Reuses compliance/sanitization helpers from outbound_automator.py.
Audits real target business URLs for concrete digital gaps (no site, SSL/HTTP failure,
missing mobile viewport, slow load, no WhatsApp integration, no clear CTA), scores
budget + pain fit, and generates personalized first-touch Portuguese outreach.
"""

from __future__ import annotations

import csv
import json
import re
import ssl
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any

import outbound_automator

LEADS_DIR = Path(r"D:\agentes\workspace\leads_extraidos")
LOGS_DIR = Path(r"D:\agentes\workspace\outbound_logs")
CRM_CSV_PATH = LEADS_DIR / "b2b_leads_crm.csv"

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
WA_RE = re.compile(r"(?:wa\.me/|api\.whatsapp\.com/send|whatsapp\.com/send)", re.IGNORECASE)
VIEWPORT_RE = re.compile(r'<meta[^>]+name=["\']viewport["\']', re.IGNORECASE)
TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)

IGNORED_EMAIL_DOMAINS = ("sentry.io", "wixpress.com", "example.com", "googleapis.com", "w3.org")
DIRECTORY_DOMAINS = (
    "instagram.com", "facebook.com", "linktr.ee", "beacons.ai", "bio.site",
    "sandwiche.me", "linkedin.com", "wa.me", "whatsapp.com", "linkdowhats.app",
    "my.canva.site", "doctoralia.com", "jusbrasil.com", "google.com",
)


def is_directory_or_social_url(url: str) -> bool:
    """Return True when a business relies only on social media / link-in-bio instead of its own site."""
    u = (url or "").lower()
    return any(dom in u for dom in DIRECTORY_DOMAINS)


def audit_website(url: str, timeout: int = 8) -> dict[str, Any]:
    """Perform a live lightweight technical audit on a candidate business website."""
    clean_url = (url or "").strip()
    if not clean_url or clean_url.lower() in ("sem site", "nenhum", "não possui", "nao possui", "-"):
        return {
            "has_own_site": False,
            "status": "NO_WEBSITE",
            "http_code": None,
            "ssl_ok": False,
            "mobile_viewport": False,
            "has_whatsapp_link": False,
            "load_ms": None,
            "extracted_emails": [],
            "page_title": "",
            "gap_summary": "Empresa listada no Google sem site próprio (apenas ficha/redes).",
        }

    if is_directory_or_social_url(clean_url):
        return {
            "has_own_site": False,
            "status": "SOCIAL_ONLY_NO_SITE",
            "http_code": None,
            "ssl_ok": clean_url.startswith("https://"),
            "mobile_viewport": False,
            "has_whatsapp_link": "wa.me" in clean_url.lower() or "whatsapp" in clean_url.lower(),
            "load_ms": None,
            "extracted_emails": [],
            "page_title": "",
            "gap_summary": f"Usa apenas link externo ({clean_url}) em vez de site/landing page própria no Google.",
        }

    if not clean_url.startswith(("http://", "https://")):
        clean_url = f"https://{clean_url}"

    req = urllib.request.Request(
        clean_url,
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/125.0 Safari/537.36"},
    )
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read(250_000).decode("utf-8", errors="replace")
            elapsed_ms = int((time.perf_counter() - t0) * 1000)
            final_url = resp.geturl()
            code = getattr(resp, "status", 200)
    except (ssl.SSLError, urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError) as exc:
        elapsed_ms = int((time.perf_counter() - t0) * 1000)
        return {
            "has_own_site": True,
            "status": "SITE_ERROR_OR_SSL",
            "http_code": getattr(exc, "code", None),
            "ssl_ok": False,
            "mobile_viewport": False,
            "has_whatsapp_link": False,
            "load_ms": elapsed_ms,
            "extracted_emails": [],
            "page_title": "",
            "gap_summary": f"Site próprio retornou erro/instabilidade técnica ao acessar ({str(exc)[:90]}).",
        }

    ssl_ok = final_url.startswith("https://")
    mobile_ok = bool(VIEWPORT_RE.search(raw))
    has_wa = bool(WA_RE.search(raw))
    title_match = TITLE_RE.search(raw)
    title = re.sub(r"\s+", " ", title_match.group(1)).strip()[:100] if title_match else ""

    raw_emails = sorted(set(EMAIL_RE.findall(raw)))
    emails = [
        e for e in raw_emails
        if not any(bad in e.lower() for bad in IGNORED_EMAIL_DOMAINS)
        and not e.lower().endswith((".png", ".jpg", ".jpeg", ".svg", ".webp"))
    ][:3]

    gaps: list[str] = []
    if not ssl_ok:
        gaps.append("site sem HTTPS ativo")
    if not mobile_ok:
        gaps.append("layout sem meta viewport responsivo para celular")
    if not has_wa:
        gaps.append("sem botão/link direto para WhatsApp")
    if elapsed_ms >= 2500:
        gaps.append(f"carregamento lento ({elapsed_ms}ms)")

    return {
        "has_own_site": True,
        "status": "SITE_WITH_GAPS" if gaps else "SITE_OK",
        "http_code": code,
        "ssl_ok": ssl_ok,
        "mobile_viewport": mobile_ok,
        "has_whatsapp_link": has_wa,
        "load_ms": elapsed_ms,
        "extracted_emails": emails,
        "page_title": title,
        "gap_summary": "; ".join(gaps) if gaps else "Site funcional com HTTPS, viewport mobile e WhatsApp.",
    }


def score_b2b_lead(lead: dict[str, Any], audit: dict[str, Any]) -> dict[str, Any]:
    """Score B2B lead conversion potential based on business traction + concrete digital gap."""
    reviews = int(lead.get("reviews_count") or 0)
    rating = float(lead.get("rating") or 0.0)
    raw_phone = (lead.get("whatsapp") or lead.get("phone") or "").strip()
    _, is_mobile_wa = normalize_br_whatsapp(raw_phone)
    has_email = bool((lead.get("email") or "").strip() or audit.get("extracted_emails"))

    if raw_phone and not is_mobile_wa:
        return {"approved": False, "score": 15, "offer_type": "SKIP", "reason": "Telefone fixo (somente WhatsApp móvel é aprovado)."}

    if not (is_mobile_wa or has_email):
        return {"approved": False, "score": 15, "offer_type": "SKIP", "reason": "Sem canal direto verificável (WhatsApp móvel/e-mail)."}

    status = audit.get("status", "")
    if status == "SITE_OK":
        return {"approved": False, "score": 30, "offer_type": "SKIP", "reason": "Empresa já possui site responsivo com HTTPS e WhatsApp."}

    score = 35
    if reviews >= 20:
        score += 20
    elif reviews >= 5:
        score += 10
    if rating >= 4.2:
        score += 10

    if status in ("NO_WEBSITE", "SOCIAL_ONLY_NO_SITE", "SITE_ERROR_OR_SSL"):
        score += 30
        offer_type = "LANDING_PAGE_OR_SITE_PLUS_WHATSAPP"
    elif status == "SITE_WITH_GAPS":
        score += 22
        offer_type = "REDESIGN_AND_WHATSAPP_AUTOMATION" if not audit.get("has_whatsapp_link") else "SITE_SPEED_MOBILE_UPGRADE"
    else:
        offer_type = "CUSTOM"

    final_score = min(100, score)
    return {
        "approved": final_score >= 60,
        "score": final_score,
        "offer_type": offer_type,
        "reason": f"Gap concreto detectado: {audit.get('gap_summary')}",
    }


def clean_business_name(raw_name: str) -> str:
    """Strip Google Maps SEO stuffing like '(Dentista em ...)' or trailing '| ...' for natural outreach."""
    cleaned = re.sub(r"\s*\([^)]*\)", "", raw_name or "")
    cleaned = re.sub(r"\s*\|.*$", "", cleaned)
    cleaned = re.sub(r"^(?:DENTISTA|CLÍNICA\s+ODONTOL[ÓO]GICA)\s+", "", cleaned, flags=re.IGNORECASE).strip()
    return outbound_automator.sanitize_brand(cleaned or raw_name or "Equipe")


def normalize_br_whatsapp(raw: str) -> tuple[str, bool]:
    """Return (digits_with_55, is_probable_mobile_whatsapp)."""
    digits = re.sub(r"\D+", "", str(raw or ""))
    if not digits:
        return "", False
    if not digits.startswith("55") and len(digits) in (10, 11):
        digits = "55" + digits
    # Brazilian mobile numbers with country code 55 + 2-digit DDD + 9-digit mobile start with 9 (or 8-digit old 9xxx)
    local = digits[4:] if digits.startswith("55") and len(digits) >= 12 else digits[2:]
    is_mobile = local.startswith(("9", "8", "7")) if local else False
    return digits, is_mobile


def build_first_touch_message(lead: dict[str, Any], audit: dict[str, Any], scoring: dict[str, Any]) -> dict[str, str]:
    """Generate hyper-specific, human-sounding Portuguese first-touch subject + message (no WEEDVERSO)."""
    biz = clean_business_name(lead.get("name") or "Equipe")
    city = (lead.get("city") or "sua região").replace(" - MG", "")
    reviews = int(lead.get("reviews_count") or 0)
    rating = lead.get("rating")
    status = audit.get("status", "")
    website = (lead.get("website") or "").strip()

    reputation_hook = (
        f"Vi que vocês têm {reviews} avaliações ({rating:.1f}★) no Google em {city}"
        if reviews >= 5 and rating
        else f"Vi o trabalho da {biz} em {city}"
    )

    if status == "NO_WEBSITE":
        pain_obs = (
            "mas hoje quem busca pelo serviço de vocês no Google não encontra um site próprio com informações rápidas e agendamento direto."
        )
        solution = (
            "desenvolvo páginas rápidas para celular com botão direto e pré-atendimento automático no WhatsApp "
            "para transformar essas buscas do Google em agendamentos."
        )
        subject = f"{biz}: página própria para captar clientes no Google em {city}"
    elif status == "SOCIAL_ONLY_NO_SITE":
        u_low = website.lower()
        channel_map = (
            (("sites.google.com",), "um site gratuito no Google Sites"),
            (("my.canva.site",), "uma página gratuita no Canva"),
            (("linkedin.com",), "um perfil do LinkedIn"),
            (("sandwiche.me", "linktr.ee", "beacons.ai", "bio.site", "linkdowhats.app"), "um cartão de links externo"),
            (("instagram.com",), "o perfil do Instagram"),
            (("facebook.com",), "uma página do Facebook"),
        )
        channel_kind = next(
            (label for doms, label in channel_map if any(d in u_low for d in doms)),
            "um link externo",
        )
        pain_obs = (
            f"mas o link cadastrado hoje no Google leva para {channel_kind} em vez de um domínio e página própria profissional."
        )
        solution = (
            "crio páginas rápidas para celular com apresentação clara dos serviços + pré-atendimento automático no WhatsApp "
            "para transformar visitas em contatos prontos."
        )
        subject = f"Ideia rápida para aumentar atendimentos da {biz}"
    elif status == "SITE_ERROR_OR_SSL":
        pain_obs = (
            "mas ao abrir o site cadastrado no Google hoje ele está fora do ar ou com falha técnica — "
            "o que faz potenciais clientes desistirem antes de chamar no WhatsApp."
        )
        solution = (
            "posso colocar uma nova página rápida e segura no ar em poucos dias, já conectada ao atendimento organizado no WhatsApp."
        )
        subject = f"Aviso rápido: site da {biz} fora do ar"
    else:
        human_gap = str(audit.get("gap_summary") or "").replace(
            "layout sem meta viewport responsivo para celular",
            "layout desalinhado na tela do celular",
        )
        pain_obs = (
            f"e ao testar o site cadastrado no Google notei pontos simples que derrubam conversão: {human_gap}."
        )
        solution = (
            "trabalho construindo páginas otimizadas para celular + pré-atendimento automático no WhatsApp "
            "para responder interessados na hora."
        )
        subject = f"Melhoria rápida no site/WhatsApp da {biz}"

    body = f"""Olá, equipe da {biz}! Tudo bem?

{reputation_hook}, {pain_obs}

Me chamo João Victor, sou desenvolvedor web aqui de Lagoa Santa (Vetor Norte) — {solution}

Posso te enviar um esboço visual gratuito de como ficaria para a {biz}, sem compromisso?"""

    return {
        "subject": outbound_automator.sanitize_brand(subject),
        "body": outbound_automator.sanitize_brand(body),
    }


def export_b2b_campaign(leads: list[dict[str, Any]], campaign_name: str = "b2b_ofensiva") -> dict[str, Any]:
    """Audit a batch of raw leads, score them, generate outreach, and save CSV CRM + Markdown log."""
    LEADS_DIR.mkdir(parents=True, exist_ok=True)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    existing_keys: set[str] = set()
    if CRM_CSV_PATH.exists():
        with CRM_CSV_PATH.open("r", encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                existing_keys.add((row.get("name", "") + "|" + row.get("city", "")).lower())

    audited_rows: list[dict[str, Any]] = []
    report_records: list[dict[str, Any]] = []

    for lead in leads:
        audit = lead.get("_prefetched_audit") or audit_website(lead.get("website", ""))
        scoring = score_b2b_lead(lead, audit)
        msg = build_first_touch_message(lead, audit, scoring) if scoring["approved"] else {"subject": "", "body": ""}
        email = (lead.get("email") or "").strip() or (audit["extracted_emails"][0] if audit.get("extracted_emails") else "")
        wa_raw, is_wa_mobile = normalize_br_whatsapp(lead.get("whatsapp") or lead.get("phone") or "")
        contact_channel = (
            f"E-mail: {email}" if email
            else (f"WhatsApp: +{wa_raw}" if is_wa_mobile else f"Telefone fixo: +{wa_raw}")
        )

        row = {
            "captured_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "name": outbound_automator.sanitize_brand(lead.get("name", "")),
            "niche": lead.get("niche", ""),
            "city": lead.get("city", ""),
            "rating": lead.get("rating", ""),
            "reviews_count": lead.get("reviews_count", 0),
            "website": lead.get("website", ""),
            "audit_status": audit.get("status", ""),
            "gap_summary": audit.get("gap_summary", ""),
            "email": email,
            "whatsapp": wa_raw,
            "score": scoring["score"],
            "approved": scoring["approved"],
            "offer_type": scoring["offer_type"],
            "subject": msg["subject"],
            "first_touch_body": msg["body"],
            "status": "PRONTO_PARA_ABORDAGEM" if scoring["approved"] else f"DESCARTADO ({scoring['reason']})",
            "source_url": lead.get("source_url", ""),
        }
        audited_rows.append(row)

        if scoring["approved"]:
            report_records.append({
                "company": row["name"],
                "title": f"{row['niche']} · {row['offer_type']}",
                "estimated_value": "R$ 800 – R$ 2.500 (Site / Bot WhatsApp)",
                "score": row["score"],
                "url": row["source_url"] or row["website"] or (f"https://wa.me/{wa_raw}" if wa_raw else "#"),
                "status": f"Pronto ({contact_channel})",
                "pitch": f"Assunto: {msg['subject']}\n\n{msg['body']}",
            })

    write_header = not CRM_CSV_PATH.exists()
    fieldnames = [
        "captured_at", "name", "niche", "city", "rating", "reviews_count",
        "website", "audit_status", "gap_summary", "email", "whatsapp",
        "score", "approved", "offer_type", "subject", "first_touch_body",
        "status", "source_url",
    ]
    with CRM_CSV_PATH.open("a", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if write_header:
            writer.writeheader()
        for r in audited_rows:
            k = (r["name"] + "|" + r["city"]).lower()
            if k not in existing_keys:
                existing_keys.add(k)
                writer.writerow(r)

    report_path = outbound_automator.write_outbound_report(report_records, campaign_name=campaign_name)
    return {
        "total_input": len(leads),
        "approved_count": len(report_records),
        "rejected_count": len(leads) - len(report_records),
        "crm_csv": str(CRM_CSV_PATH),
        "report_md": report_path,
        "leads": audited_rows,
    }
