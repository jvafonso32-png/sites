# Workspace Rules (`D:\agentes`)

- For any request involving job applications, freelance proposals, LinkedIn/Upwork/99Freelas/micro1/Turing/Terac, or job email triage, immediately activate and follow the `job-hunter` skill (`.agents/skills/job-hunter/SKILL.md`), using `D:\agentes\sub_agentes\qa_bank.json` and updating `D:\agentes\workspace\applications_tracker.md`.
- Never apply to CLT or onsite/hybrid roles; never mention `WEEDVERSO` (use `ELT - Assessor de Finanças` / `ELT - Finance Advisor`).
- **Strict ROI & Anti-Waste Filter (Mandatory):**
  - Target ONLY direct solo-buildable freelance/PJ remote work: **Sites, Landing Pages, React/Next.js/Tailwind/HTML/CSS/WordPress, AI Chatbots, WhatsApp/Telegram Bots, Python/Playwright Automation & Scraping, API/n8n Workflows**.
  - **HARD REJECT (do NOT apply, register, or surface as recommended):**
    1. **KYC/Document-upfront AI Annotation/Evaluation/Survey farms** (`Outlier`, `Welo Data`, `RWS`, `DataCompute/Xlairs/Uber AI`, `Telus`, `Appen`, `Askable`) — **never upload RG/CNH/Selfie to new platforms before an explicit real contract**.
    2. **Webcam/proctored live coding tests or unpaid qualification trials** (`VetSmith`, unpaid `PKT`, `"100% accuracy or unpaid"` clauses).
    3. **Senior / Staff / Principal / Lead / 3+ yrs mandatory roles** (high rejection rate) and **Professor / Teacher / Tutor / Coach** roles.
    4. **Gmail Triage Signal-Only Rule:** Ignore/collapse automated alerts (`99Freelas Novo Projeto` while at 0 connections, LinkedIn generic alerts, promo/marketing) and report ONLY real human replies, direct interview invites that fit scope, or true actionable status changes.
- **Website & Mockup UI Design Benchmarks (Mandatory for `web-mockup-designer` and all web creation):**
  - Always consult and follow `.agents/skills/web-mockup-designer/SKILL.md` and model component structure, hierarchy, pacing, and visual craft after these 7 approved design benchmark galleries:
    - Heroes: `https://supahero.io/`
    - Navbars: `https://navbar.gallery/`
    - Scroll & Motion Pacing: `https://www.scrolltide.co/`
    - CTAs & Conversion Blocks: `https://www.cta.gallery/`
    - Footers: `https://www.footer.design/`
    - Design Systems & Typography/Palettes: `https://styles.refero.design/`
    - 3D Visual Accents / Icons: `https://3dicons.co/`
- **Mobile-First Mandatory Rule (Production Projects):**
  - Every website moving into production (`FECHAMENTO_*` / final client deliveries) MUST be built **Mobile-First** first (design, test, and visually verify `360px–430px` mobile viewport, touch targets, sticky/thumb-zone WhatsApp CTAs, typography spacing, and 0 horizontal overflow BEFORE Desktop `@media (min-width: 768px)` progressive enhancement).
- **Cloudflare Workers Static Assets Deploy Rule (Primary Cloud):**
  - When Netlify fails or hits credit limits, deploy static sites directly to **Cloudflare Workers Static Assets** via Wrangler CLI using `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`:
    `npx --yes wrangler deploy --assets="<folder>" --name <worker-name> --compatibility-date 2026-11-30`
  - Always verify HTTP `200` on `index.html` and all media assets (`.jpg`, `.mp4`) after deploy before notifying the client.
- **Client Media, Framing & Layout Refinement Rules:**
  - **Portrait Framing:** Never crop a client's head or face; always use `object-fit: cover; object-position: 55% 18%;` (or `top center`) with sufficient container height (`>= 360px` mobile / `>= 450px` desktop) above any overlay badges.
  - **Real Assets Over AI:** If a client requests real photos or videos, remove AI-generated placeholders immediately and use their real photos (e.g., as subtle dark-overlay card backgrounds) or `<video controls playsinline preload="metadata">` blocks.
  - **Scroll & Visual Rhythm:** Keep vertical padding compact (`24px–34px`), alternate section backgrounds (light, soft teal, dark navy, white) for clear visual separation, and support photo carousels in the hero when requested.
- **WhatsApp Personal CDP Automation Rule (`port 9222`):**
  - Launch/reuse Chrome CDP via `scripts_autonomos/outbound_engine/wpp_chrome_session.py` and verify `#main` message delivery before logging to `workspace/outbound_logs/wpp_dispatch_log.jsonl`. Never close the user's Chrome window.
