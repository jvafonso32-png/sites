---
name: b2b-lead-hunter
description: >-
  Assertive B2B Lead Capture, Technical Website Auditing, and First-Touch Outbound Agent for João Victor.
  Use whenever the user asks to hunt direct business leads (Google Maps, local businesses, agencies),
  audit digital gaps (no site, broken site, no WhatsApp automation), or stage/execute first outreach.
---

# B2B Lead Hunter & Outbound Sales Agent (`lead-hunter-outbound`)

## 1. Mission & Positioning
Stop competing against 150 bots on low-budget freelance boards. Proactively capture **established B2B & local service businesses** with proven revenue signals (`4.2★+` rating, `5+`–`20+` Google reviews) that suffer from a **verifiable digital gap**:
- **Websites / Landing Pages (`Projects by João` positioning):** Businesses with zero website, Linktree/Instagram-only Google links, SSL/HTTP errors, slow pages, or non-mobile layouts.
- **WhatsApp Bots & AI Automation (`ELT - Finance Advisor` / `Evolution API` positioning):** Clinics, real estate, law firms, and service providers losing leads manually with no automated WhatsApp triage/scheduling.

## 2. Hard Compliance & Anti-Spam Guardrails
1. **Zero Fabrication:** Every lead MUST come from live observed pages (Google Maps / public directories / business site), with verbatim phone/WhatsApp, email, website URL, rating, and review count.
2. **NO `WEEDVERSO`:** Never mention `WEEDVERSO` anywhere; use `Projects by João` and `ELT - Assessor de Finanças`.
3. **Audit Before Pitching:** Always run `D:\agentes\scripts_autonomos\outbound_engine\lead_auditor.py` on candidate leads so businesses that ALREADY have modern HTTPS mobile sites + WhatsApp widgets are automatically filtered out.
4. **Precision Over Volume:** Cap outreach batches at **5–12 high-intent verified leads** per campaign, each referencing the **exact gap observed** on that business.
5. **External Send Gate (Safe Execution):** Unless the user explicitly authorizes immediate blind sending, stage ready-to-send **Gmail Drafts (`Rascunhos`)** for verified corporate emails and clickable `https://wa.me/...` + pre-filled copy in `D:\agentes\workspace\outbound_logs\` + `D:\agentes\workspace\leads_extraidos\b2b_leads_crm.csv` so João reviews or approves batch send with 1 command (`"dispara"`).

## 3. Execution Pipeline
1. **Lead Discovery (`browser` subagent on Google Maps):**
   - Search high-LTV local niches (e.g., `Clínica Odontológica`, `Clínica Estética`, `Escritório de Advocacia`, `Imobiliária`, `Contabilidade`) strictly in João's hyper-local radius first: **`Lagoa Santa - MG`, `Vespasiano - MG`, `Confins - MG`** (only expand city radius when explicitly requested by João).
   - Extract real listings from the panel: Name, Niche, City, Rating, Reviews count, Website URL (or `Sem site`), Phone/WhatsApp, and Google Maps URL.
   - Skip giant national chains/franchises where cold outreach cannot reach decision makers.
2. **Technical Audit & Scoring (`lead_auditor.py`):**
   - Run `export_b2b_campaign(leads, campaign_name=...)` to test HTTP/SSL/mobile-viewport/WhatsApp links, extract public corporate emails from broken/dated websites, filter out `SITE_OK`, score `0–100`, and write `b2b_leads_crm.csv` + `outbound_logs/relatorio_*.md`.
3. **First-Touch Staging & Outreach (No Premature Mockup Waste):**
   - Do **NOT** pre-generate mockup artworks for cold leads upfront. Keep first-touch fast via `lead_auditor.py` + `b2b_leads_crm.csv` + `wpp_cdp_sender.py`.
   - Keep first cold WhatsApp messages on João's personal number **100% link-free** (`0` URLs in body), spaced cleanly across commercial hours (`08:30–11:30` / `14:00–17:30`).
4. **Autonomous Post-First-Touch Triage & On-Demand Mockups (`wpp_followup_engine.py` & `wpp_list_organizer.py`):**
   - Run `python D:\agentes\scripts_autonomos\outbound_engine\wpp_followup_engine.py` (smart fast mode using sidebar search + `Não lidas` + priority active leads in `<1 min`, `--all` for full sweep, `--execute` to act) strictly against CRM phone numbers (never touch personal chats) so replies are handled autonomously:
     - `QUENTE_ACEITOU` (`"Sim"`, `"Pode sim"`, `"Poderia sim"`, `"Pode mandar"`, `"Manda"`) -> **on-demand trigger:** invoke `web-mockup-designer` / `mockup_studio.ensure_company_mockup(lead)` + publish to Netlify `site_portfolio` -> send **1 single composite image** (`esboco_<slug>_apresentacao.png`) with crisp short caption + live clickable `200 OK` link (`ESBOCO_ENVIADO`), followed by zero-risk consultative anchor **`R$ 690 no Pix (ou R$ 790 em 2x), pronto em até 5 dias úteis, sem mensalidade, pagando só ao aprovar no ar — "O que você mudaria ou acrescentaria nessa prévia?"`**.
     - `BOT_AUTO` -> sends 1 single polite human-handoff nudge (`BOT_ENCAMINHADO_HUMANO`).
     - `AGRADECIMENTO_NEUTRO` -> sends 1 gentle confirmation asking if they want the free visual preview (`FOLLOWUP_NEUTRO_ENVIADO`).
     - `ENCAMINHOU_SOCIO` -> replies warmly leaving the door open (`PORTA_ABERTA_SOCIO`).
     - `RECUSOU` -> marks `RECUSOU_ATUAL` and automatically deletes the chat from WhatsApp Web (`delete_open_chat`).
   - Run `python D:\agentes\scripts_autonomos\outbound_engine\wpp_list_organizer.py --execute` (cached incrementally in `wpp_negocios_cache.json`, `--force` to re-verify all) to ensure all active contacted leads stay organized inside the **Negócios** WhatsApp tab (skipping declined/discarded rows), and `--delete-declined --execute` to purge any declined chats.
   - Use `python D:\agentes\scripts_autonomos\outbound_engine\wpp_monday_reactivation.py` when executing the follow-up reactivation batch on warm/pending prospects.
