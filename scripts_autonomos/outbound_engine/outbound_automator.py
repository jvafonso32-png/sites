#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AGENTE MASTER — SKILL 6: OUTBOUND AUTOMATOR (PROSPECÇÃO E NEGOCIAÇÃO ATIVA)
Caminho: D:\agentes\scripts_autonomos\outbound_engine\outbound_automator.py

Responsabilidades:
1. Scoring & Valuation de oportunidades (descarte de vagas/projetos com budget irrisório).
2. Geração de Cover Letters / Cold Emails de alta autoridade posicionando João Victor:
   - Desenvolvedor Full-Stack & Analista de Sistemas
   - Background sólido em regras de negócio do mercado financeiro e bancário
   - Domínio em fluxos de ensino bilíngue (Inglês)
   - Especialista em Micro-SaaS, Automação (Python/Playwright), Dashboards Financeiros, Landing Pages e Sistemas de Gestão.
3. Disparo autônomo via SMTP (Gmail) quando credenciais estiverem configuradas em variáveis de ambiente (.env).
4. Registro estruturado em tabela Markdown dentro de D:\agentes\workspace\outbound_logs\.
"""

import os
import re
import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from pathlib import Path

LOG_DIR = Path(r"D:\agentes\workspace\outbound_logs")
LOG_DIR.mkdir(parents=True, exist_ok=True)

PRIORITY_KEYWORDS = [
    "automação", "automation", "playwright", "scraping", "python", "react",
    "node", "api", "dashboard", "financeiro", "fintech", "saas", "micro-saas",
    "landing page", "sistema", "gestão", "erp", "crm", "bot", "ia", "ai",
    "english", "contractor", "freelance", "rpa", "llm", "bilingual", "remote"
]

LOWBALL_SIGNALS = [
    "voluntário", "parceria sem remuneração", "pagamento por comissão apenas",
    "orçamento: r$ 50", "orçamento: r$ 100", "unpaid", "equity only"
]

CLT_ONSITE_BLOCK_SIGNALS = [
    r"\bexclusivamente\s+clt\b", r"\bregime\s+clt\b", r"\bcontrata[çc][ãa]o\s+clt\b",
    r"\b100%\s+presencial\b", r"\bon[- ]site\s+only\b", r"\bfull[- ]time\s+on[- ]site\b",
    r"\bus\s+citizens?\s+only\b", r"\bus[- ]only\b", r"\bunited\s+states\s+only\b"
]

ALLOWED_CONTRACT_SIGNALS = [
    r"\bfreelance", r"\bcontractor\b", r"\bpj\b", r"\bb2b\b", r"\bhourly\b",
    r"\bpart[- ]time\b", r"\bcontract\b", r"\bai\s+trainer\b", r"\bcode\s+reviewer\b"
]


def sanitize_brand(text: str) -> str:
    """Enforce corporate compliance: never emit the forbidden token."""
    return re.sub(r"weedverso", "ELT - Finance Advisor", text or "", flags=re.IGNORECASE)


def score_opportunity(item: dict) -> dict:
    """Calcula a viabilidade financeira, compliance anti-CLT e aderência técnica."""
    title = (item.get("title") or "").lower()
    desc = (item.get("description") or "").lower()
    budget_raw = item.get("budget_value", 0)
    full_text = f"{title} {desc}"

    if any(sig in full_text for sig in LOWBALL_SIGNALS):
        return {"approved": False, "score": 10, "reason": "Budget irrisório / vaga sem remuneração descartada"}

    has_blocked = any(re.search(p, full_text, re.IGNORECASE) for p in CLT_ONSITE_BLOCK_SIGNALS)
    has_contract = any(re.search(p, full_text, re.IGNORECASE) for p in ALLOWED_CONTRACT_SIGNALS)
    if has_blocked and not has_contract:
        return {"approved": False, "score": 5, "reason": "Bloqueado: CLT exclusivo / presencial / restrição geográfica"}

    if budget_raw and 0 < budget_raw < 300:
        return {"approved": False, "score": 25, "reason": f"Budget abaixo do piso mínimo (R$ {budget_raw})"}

    hits = sum(1 for kw in PRIORITY_KEYWORDS if kw in full_text)
    contract_bonus = 15 if has_contract else 0
    score = min(100, 40 + (hits * 10) + contract_bonus)
    approved = score >= 55

    return {
        "approved": approved,
        "score": score,
        "reason": "Aprovado (Alta aderência: Automação / Full-Stack / Contractor)" if approved else "Baixa aderência ao escopo prioritário"
    }


def generate_pitch(item: dict, lang: str = "auto") -> str:
    """Gera Cover Letter / Cold Pitch em EN ou PT adaptado à stack da vaga e 100% em compliance."""
    company = sanitize_brand(item.get("company") or "Hiring Team")
    project_title = sanitize_brand(item.get("title") or "your engineering project")
    desc_lower = ((item.get("description") or "") + " " + project_title).lower()

    if lang == "auto":
        en_hits = sum(1 for w in ("remote", "engineer", "developer", "contractor", "python", "freelance", "hourly") if w in desc_lower)
        pt_hits = sum(1 for w in ("desenvolvedor", "vaga", "remoto", "automação", "sistema", "orçamento", "pj") if w in desc_lower)
        lang = "en" if en_hits >= pt_hits else "pt"

    if lang == "en":
        focus_bullets = []
        if any(k in desc_lower for k in ("python", "playwright", "automation", "rpa", "scrap", "bot", "api")):
            focus_bullets.append("- **Python, APIs & Automation (RPA):** Production HTTP backends (thread-safe `RLock`, `HMAC/SHA-256`), headless Playwright pipelines, and WhatsApp/Telegram bot integrations (`Evolution API` + SQLite).")
        if any(k in desc_lower for k in ("react", "javascript", "typescript", "front", "full", "web", "ui")):
            focus_bullets.append("- **Full-Stack Web & PWAs:** Fast React 18 / Vite / Tailwind UIs (`Projects by João`, `ELT - Finance Advisor` PWA with Offline-First Service Workers).")
        if any(k in desc_lower for k in ("ai", "llm", "trainer", "review", "eval", "bilingual", "portuguese")):
            focus_bullets.append("- **AI Evaluation & Bilingual Precision:** Native Portuguese (BR) + Fluent English, ANBIMA CPA-20 precision for strict rubrics, code review, and edge-case testing.")
        if not focus_bullets:
            focus_bullets.append("- **Full-Stack & FinTech Engineering:** Python REST APIs, React 18, Playwright automation, and deterministic financial/tax calculation engines (`Cifrão Calc`).")

        pitch = f"""Hi {company},

I'm reaching out regarding "{project_title}". I have ~3 years of hands-on experience building Python APIs, Playwright automation pipelines, and React 18 web applications, paired with ANBIMA CPA-20 financial domain rigor.

How I can contribute immediately on a flexible/contractor basis:
{chr(10).join(focus_bullets)}

Portfolio & Profiles:
- GitHub: https://github.com/jvafonso32-png
- LinkedIn: https://www.linkedin.com/in/joao-victor-afonso-pessoa-343969341/
- Upwork: https://www.upwork.com/freelancers/~013c04b537aaa6acf5

Best regards,
Joao Victor Afonso Pessoa"""
        return sanitize_brand(pitch)

    pain_point = sanitize_brand(item.get("pain_point") or "otimizar processos operacionais, integrar sistemas e escalar resultados com segurança")
    pitch = f"""Olá, {company}.

Analisei os detalhes de "{project_title}" e identifiquei exatamente como estruturar essa entrega com foco em performance, segurança e retorno direto para a operação.

Sou Desenvolvedor Full-Stack e Analista de Sistemas com sólido background em regras de negócio do mercado financeiro/bancário (certificação ANBIMA CPA-20) e fluência em inglês para atuar em projetos PJ, Freelance ou por hora.

Como posso agregar imediatamente para {pain_point}:
• Arquitetura Web & PWAs: React 18, Node.js, JavaScript (ES6+), Tailwind CSS e Python (case em produção: `ELT - Assessor de Finanças`).
• Automação & Integração (RPA / APIs): Robôs headless em Playwright/Python, APIs REST, webhooks e bots (WhatsApp Evolution API / Telegram / SQLite).
• Precisão em Regras Financeiras: Motores de cálculo determinísticos (`Cifrão Calc`), conciliação e segurança transacional (`HMAC/SHA-256`).

GitHub: https://github.com/jvafonso32-png
LinkedIn: https://www.linkedin.com/in/joao-victor-afonso-pessoa-343969341/

Atenciosamente,
João Victor Afonso Pessoa"""
    return sanitize_brand(pitch)


def send_cold_email(to_email: str, subject: str, body: str) -> tuple[bool, str]:
    """Envia proposta via SMTP Gmail se SMTP_USER e SMTP_PASS estiverem presentes no ambiente."""
    smtp_user = os.environ.get("SMTP_USER")
    smtp_pass = os.environ.get("SMTP_PASS")
    if not smtp_user or not smtp_pass:
        return False, "Pronto para Disparo (Aguardando credencial SMTP/App Password)"

    try:
        msg = MIMEMultipart()
        msg["From"] = smtp_user
        msg["To"] = to_email
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain", "utf-8"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20) as server:
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)
        return True, "Enviado (SMTP Gmail)"
    except Exception as exc:
        return False, f"Erro SMTP: {exc}"


def write_outbound_report(records: list[dict], campaign_name: str = "campanha_outbound") -> str:
    """Salva tabela Markdown consolidada em D:\\agentes\\workspace\\outbound_logs\\."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = LOG_DIR / f"relatorio_{campaign_name}_{timestamp}.md"

    lines = [
        f"# Relatório de Disparo Outbound — {campaign_name.upper()}",
        f"**Data de Execução:** {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}  ",
        f"**Posicionamento:** João Victor — Desenvolvedor Full-Stack & Analista de Sistemas (Background Financeiro/Bancário & Ensino Bilíngue)",
        "",
        "## 1. Tabela de Oportunidades e Status de Disparo",
        "",
        "| Nome da Empresa / Cliente | Projeto / Vaga | Valor Estimado / Salário | Score | Link da Vaga / Canal | Status do Disparo |",
        "| :--- | :--- | :--- | :---: | :--- | :--- |"
    ]

    for r in records:
        lines.append(
            f"| {r.get('company', 'N/A')} | {r.get('title', 'N/A')} | {r.get('estimated_value', 'A combinar')} | "
            f"{r.get('score', 0)}/100 | [Acessar]({r.get('url', '#')}) | **{r.get('status', 'Pronto')}** |"
        )

    lines.extend(["", "## 2. Propostas Personalizadas Geradas (Copywriting)", ""])
    for idx, r in enumerate(records, 1):
        if r.get("pitch"):
            lines.extend([
                f"### {idx}. {r.get('company', 'Cliente')} — {r.get('title', '')}",
                "```text",
                r["pitch"].strip(),
                "```",
                ""
            ])

    report_path.write_text("\n".join(lines), encoding="utf-8")
    return str(report_path)


if __name__ == "__main__":
    print("[SKILL 6 - OUTBOUND AUTOMATOR] Motor carregado e pronto para operação.")
