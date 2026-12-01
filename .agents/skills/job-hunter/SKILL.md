---
name: job-hunter
description: >-
  High-speed autonomous job hunting, email triage, and form autofill workflow for João Victor
  (strictly Freelance, PJ, Contractor B2B, Hourly, and Part-time Remote roles). Use whenever the
  user asks to apply for jobs, check job emails, fill application forms, or update LinkedIn/Upwork/99Freelas.
---

# Turbo Job Hunter Workflow (João Victor)

## 1. Mandatory Sources of Truth (Zero Redundant Reads)
Before acting, rely on these canonical files:
- Profile & compliance rules: `D:\agentes\sub_agentes\joao_master_profile.md`
- Pre-computed Q&A payload: `D:\agentes\sub_agentes\qa_bank.json`
- Persistent application log: `D:\agentes\workspace\applications_tracker.md`

## 2. Hard Compliance Guardrails
- **NO CLT / Full-Time Onsite or Hybrid:** Candidate works full-time at Bradesco. Apply ONLY to **Freelance, Contractor B2B, PJ, Hourly (USD/BRL), Part-time, or Task-based Remote** roles.
- **NO `WEEDVERSO`:** Never output `WEEDVERSO` anywhere. Always use **`ELT - Assessor de Finanças`** (PT) or **`ELT - Finance Advisor`** (EN).
- **Resume Language Match:** Use `Resume_Joao_Victor_Afonso_Pessoa_EN.pdf` for English/international roles. Run `D:\agentes\scripts_autonomos\sync_resume.ps1` if staging is needed.

## 2.1 Strict ROI & Anti-Waste Filter (Learned 16/11/2026)
- **Target Core Solo Stack Only:** Focus strictly on **Sites, Landing Pages, Frontend (React/Next.js/Vite/Tailwind/HTML/CSS/WordPress), AI Chatbots, WhatsApp/Telegram Bots, Python/Playwright Scraping & Automation, API/n8n Workflows** scoped for **0–2 yrs / Entry / Intermediate / Fixed-price solo delivery**.
- **Hard Rejections (Do NOT apply or pitch):**
  1. **No New KYC-Before-Work Farms:** Do NOT register or upload ID (`RG/CNH/Selfie`) to AI data-annotation / rating / survey platforms (`Outlier`, `Welo Data`, `RWS`, `Uber AI Solutions / Xlairs`, `Appen`, `Telus`, `Askable`, etc.).
  2. **No Webcam / Unpaid Test Traps:** Reject roles requiring proctored webcam coding tests (`Turing VetSmith`), unpaid `PKT` training, multi-hour free trials, or `"100% accuracy or unpaid"` clauses.
  3. **No Seniority / Role Mismatches:** Reject **Senior / Staff / Principal / Lead / Architect / 3+ or 4+ years mandatory** roles and **Teacher / Professor / Tutor / Coach** roles.
  4. **No Connects Waste:** On paid-bid platforms (`Upwork`), rely on free `Project Catalog` inbound first; never spend Connects on `20–50+ proposal` jobs or low-budget (`<$100`) gigs.
  5. **Signal-Only Email Triage:** Separate real human replies / actual offers from automated noise (`99Freelas Novo Projeto`, LinkedIn alerts, security/marketing mail) and recommend optional Gmail filter setup rather than dumping noise.

## 3. Speed, Intelligence & Parallelism Protocol
0. **Instant State Snapshot (<0.5s):** Run `python D:\agentes\scripts_autonomos\master_status.py` at session start to inspect pending `micro1` deadlines, LinkedIn counter, resume sync status, and top radar opportunities without reading multiple markdown files.
1. **Pre-Flight Check & Deduplication:** Before opening links in a browser, run `python D:\agentes\scripts_autonomos\job_cli.py check-url "<url>"` and `classify --title "..." --desc "..."` to filter out CLT/onsite roles, skip duplicates already in `applications_tracker.md`, and select the exact resume + USD rate tier.
2. **Email Triage:** Try `gmail readonly search "newer_than:2d" --json` first (1–2s). Fall back to `mail.google.com` via `browser` (`flash`) only if CLI credentials are unavailable.
3. **Parallel Fan-Out (`run_workflow`):** When 2+ independent job/form URLs pass triage, use `run_workflow` with `D:\agentes\scripts_autonomos\parallel_apply_workflow.py` (or parallel `browser` subagents with `Model: "flash"`) instead of queuing them sequentially.
4. **React-Safe Deterministic Autofill:** Inside `webview_browser`, execute `D:\agentes\scripts_autonomos\dom_autofill_engine.js` (`window.__JobHunterAutofill.autofillAll()`) in 1 single script step to fill controlled inputs, dropdowns, radios, Google Forms ARIA controls, and enforce anti-CLT / anti-`WEEDVERSO` guards.
5. **Zero-Login Global Radar & Pre-Filtered LinkedIn Queue:**
   - When LinkedIn Easy Apply hits daily quota or to discover fresh global contracts in ~2s without browser overhead, run `python D:\agentes\scripts_autonomos\remote_radar.py` (outputs ranked shortlist + tailored EN/PT pitches to `D:\agentes\workspace\remote_opportunities_today.md`).
   - When opening LinkedIn Jobs, run `python D:\agentes\scripts_autonomos\linkedin_search_queue.py` to jump straight to pre-filtered `f_AL=true&f_WT=2&f_TPR=r86400` URLs instead of manually clicking UI filters.
6. **Two-Phase ATS Upload Rule:** If navigating from a job aggregator (`remotive.com`, `remoteok.com`) to an external ATS (`askable.com`, `greenhouse.io`, etc.) that needs a resume upload, re-run `sync_resume.ps1` *once already on the ATS origin* before calling `setInputFiles` (cross-domain navigation wipes `browser_sandbox/uploads/`).
7. **Non-Blocking Fallback:** If a page hits an environment upload permission block, CAPTCHA, or live mic/camera interview, leave all other fields filled, log the exact URL/status in `applications_tracker.md`, and immediately proceed to the next link.
8. **Self-Check:** Run `python -m unittest D:\agentes\scripts_autonomos\tests\test_master_system.py` after any modification to rules, `qa_bank.json`, or automation scripts.
