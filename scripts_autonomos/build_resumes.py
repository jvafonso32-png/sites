"""
Modern 1-Page ATS + Designer PDF Resume Generator (PT-BR & EN) via Playwright Chromium.
Outputs:
- D:\\agentes\\workspace\\Curriculo_Joao_Victor_Afonso_Pessoa.pdf (100% PT-BR)
- D:\\agentes\\workspace\\Resume_Joao_Victor_Afonso_Pessoa_EN.pdf (100% EN)
"""

from __future__ import annotations

from pathlib import Path
from playwright.sync_api import sync_playwright

WORKSPACE = Path(r"D:\agentes\workspace")

COMMON_CSS = """
  @page {
    size: A4;
    margin: 0;
  }
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }
  body {
    font-family: 'Segoe UI', 'Inter', Arial, sans-serif;
    color: #1e293b;
    background: #ffffff;
    width: 210mm;
    min-height: 297mm;
    padding: 13mm 15mm 11mm 15mm;
    font-size: 9.2pt;
    line-height: 1.38;
  }
  .header {
    border-bottom: 2.5px solid #0f766e;
    padding-bottom: 8px;
    margin-bottom: 10px;
  }
  .name {
    font-size: 20pt;
    font-weight: 800;
    color: #0f172a;
    letter-spacing: -0.3px;
    line-height: 1.1;
  }
  .headline {
    font-size: 10.2pt;
    font-weight: 700;
    color: #0f766e;
    margin-top: 3px;
  }
  .contact-bar {
    display: flex;
    flex-wrap: wrap;
    gap: 6px 14px;
    margin-top: 6px;
    font-size: 8.4pt;
    color: #334155;
  }
  .contact-bar a {
    color: #0f766e;
    text-decoration: none;
    font-weight: 600;
  }
  .section {
    margin-bottom: 9px;
  }
  .section-title {
    font-size: 9.8pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.7px;
    color: #0f172a;
    border-left: 3.5px solid #0f766e;
    padding-left: 7px;
    margin-bottom: 5px;
  }
  .summary-box {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 5px;
    padding: 7px 10px;
    font-size: 8.9pt;
    color: #1e293b;
  }
  .highlight-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 7px;
    margin-top: 6px;
  }
  .highlight-card {
    background: #f0fdfa;
    border: 1px solid #ccfbf1;
    border-radius: 5px;
    padding: 5px 8px;
  }
  .highlight-card strong {
    display: block;
    font-size: 8.3pt;
    color: #115e59;
    margin-bottom: 1px;
  }
  .highlight-card span {
    font-size: 7.9pt;
    color: #334155;
    line-height: 1.25;
    display: block;
  }
  .item {
    margin-bottom: 6px;
  }
  .item-head {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 8px;
  }
  .item-title {
    font-weight: 700;
    font-size: 9.3pt;
    color: #0f172a;
  }
  .item-sub {
    font-weight: 600;
    color: #0f766e;
    font-size: 8.6pt;
  }
  .item-date {
    font-size: 8.2pt;
    font-weight: 600;
    color: #475569;
    white-space: nowrap;
  }
  ul {
    margin-top: 2px;
    padding-left: 15px;
  }
  li {
    margin-bottom: 2px;
    font-size: 8.75pt;
    color: #334155;
  }
  li strong {
    color: #0f172a;
  }
  .skills-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 5px 14px;
    font-size: 8.5pt;
  }
  .skill-row strong {
    color: #0f172a;
  }
  .two-col {
    display: grid;
    grid-template-columns: 1.25fr 0.75fr;
    gap: 12px;
  }
"""

HTML_EN = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>{COMMON_CSS}</style>
</head>
<body>
  <div class="header">
    <div class="name">JOAO VICTOR AFONSO PESSOA</div>
    <div class="headline">AI-Assisted Web &amp; Automation Builder | Python, Playwright &amp; Chatbot Solutions | Bilingual PT/EN &amp; ANBIMA CPA-20</div>
    <div class="contact-bar">
      <span>Belo Horizonte / Lagoa Santa, MG, Brazil (Remote Worldwide)</span>
      <span>• +55 31 99868-2013</span>
      <span>• <a href="mailto:jvafonso32@gmail.com">jvafonso32@gmail.com</a></span>
      <span>• <a href="https://github.com/jvafonso32-png">github.com/jvafonso32-png</a></span>
      <span>• <a href="https://www.linkedin.com/in/joao-victor-afonso-pessoa-343969341/">LinkedIn</a></span>
      <span>• <a href="https://www.upwork.com/freelancers/~013c04b537aaa6acf5">Upwork</a></span>
    </div>
  </div>

  <div class="section">
    <div class="section-title">Executive Summary</div>
    <div class="summary-box">
      <strong>Results-driven AI-Native Builder, Automation Specialist &amp; Financial Operations Professional</strong> (Bradesco | ANBIMA CPA-20 Certified | ADS Systems Analysis student). Combines modern <strong>AI-accelerated engineering workflows</strong> with Python, Playwright, JavaScript/React, and REST APIs to rapidly ship reliable MVPs, web scrapers, WhatsApp/Telegram bots, and QA-tested business tools. Bilingual <strong>Portuguese (Native) / English (Fluent C1)</strong> with banking-grade precision for AI evaluation, instruction following, and edge-case testing.
    </div>
    <div class="highlight-grid">
      <div class="highlight-card">
        <strong>Rapid AI-Native Delivery</strong>
        <span>Ships full-stack PWAs, landing pages &amp; APIs in days using structured AI workflows + automated verification.</span>
      </div>
      <div class="highlight-card">
        <strong>RPA &amp; Bot Automation</strong>
        <span>End-to-end WhatsApp (Evolution API), Telegram, web scraping &amp; browser automation replacing repetitive manual work.</span>
      </div>
      <div class="highlight-card">
        <strong>Banking &amp; Bilingual Rigor</strong>
        <span>ANBIMA CPA-20 certified: financial math accuracy, strict compliance, QA testing &amp; EN/PT evaluation.</span>
      </div>
    </div>
  </div>

  <div class="section">
    <div class="section-title">Professional Experience</div>
    <div class="item">
      <div class="item-head">
        <div><span class="item-title">Freelance Web, Bot &amp; Automation Builder</span> <span class="item-sub">— Remote Contractor / Async Projects</span></div>
        <div class="item-date">Jan 2025 – Present</div>
      </div>
      <ul>
        <li><strong>AI-Accelerated Prototyping &amp; Web Apps:</strong> Built and deployed responsive PWAs, financial calculators, and interactive web showcases (React 18, Vite, Tailwind CSS, Firebase) tailored for fast business validation.</li>
        <li><strong>Workflow &amp; Browser Automation (Python / Playwright):</strong> Created headless scraping, automated form/data pipelines, and REST webhook bridges with SQLite persistence and HMAC/SHA-256 request signing.</li>
        <li><strong>Conversational &amp; Support Bots:</strong> Integrated WhatsApp (Evolution API), Telegram bots, and Amazon Alexa voice skills (AWS Lambda) to automate scheduling, lead capture, and customer messaging.</li>
      </ul>
    </div>
    <div class="item">
      <div class="item-head">
        <div><span class="item-title">Banking Operations &amp; Financial Specialist (Teller | CPA-20)</span> <span class="item-sub">— Bradesco</span></div>
        <div class="item-date">Apr 2026 – Present</div>
      </div>
      <ul>
        <li><strong>High-Accuracy Operations &amp; Compliance:</strong> Execute daily high-volume financial transactions, cash reconciliation, fraud prevention, and regulatory compliance under strict banking SLAs.</li>
        <li><strong>Client Advisory &amp; Bilingual Communication:</strong> Advise clients on fixed-income and investment products backed by official <strong>ANBIMA CPA-20</strong> certification, translating complex financial rules clearly.</li>
      </ul>
    </div>
  </div>

  <div class="section">
    <div class="section-title">Selected Production Projects</div>
    <div class="item">
      <div class="item-head">
        <div class="item-title">1. ELT - Finance Advisor — Personal Finance PWA, Python API &amp; Omnichannel Bots</div>
        <div class="item-date">PWA • Python • AWS Lambda</div>
      </div>
      <ul>
        <li>Offline-First multi-wallet PWA synced with a Python HTTP API (<code>RLock</code> + <code>HMAC/SHA-256</code>), natural-language Telegram bot, Alexa voice skill on AWS Lambda, and encrypted GitHub Gist cloud backup.</li>
      </ul>
    </div>
    <div class="item">
      <div class="item-head">
        <div class="item-title">2. Commercial WhatsApp Automation &amp; SQLite Engine</div>
        <div class="item-date">Python • Evolution API • SQLite</div>
      </div>
      <ul>
        <li>Real-time webhook listener and intent parser automating customer intake and ERP-connected responses via Evolution API + SQLite, deployed cleanly to cloud hosting (Render).</li>
      </ul>
    </div>
    <div class="item">
      <div class="item-head">
        <div class="item-title">3. Cifrao Calc FinTech Simulator &amp; Interactive Showcase ("Projects by Joao")</div>
        <div class="item-date">React 18 • Tailwind • Chart.js</div>
      </div>
      <ul>
        <li>Compound-interest investment simulator (CDB vs. Savings modeling Selic, CDI, and regressive tax rules) alongside a 60 FPS interactive web portfolio built with React, GSAP, and Three.js.</li>
      </ul>
    </div>
  </div>

  <div class="two-col">
    <div class="section" style="margin-bottom:0">
      <div class="section-title">Technical Stack &amp; AI Tooling</div>
      <div class="skills-grid">
        <div class="skill-row"><strong>Automation &amp; Bots:</strong> Python, Playwright RPA, Web Scraping, REST APIs, Webhooks, Evolution API (WhatsApp), Telegram Bots.</div>
        <div class="skill-row"><strong>Web &amp; Data:</strong> JavaScript (ES6+), React 18, HTML5, CSS3, Tailwind CSS, SQLite, Firebase/Firestore, Node.js.</div>
        <div class="skill-row"><strong>AI &amp; QA Workflows:</strong> AI-Assisted Rapid Dev, Prompt Engineering, Output/Code Evaluation, Automated Testing, Git/GitHub.</div>
        <div class="skill-row"><strong>Cloud &amp; Ops:</strong> AWS Lambda, GitHub Actions CI/CD, PowerShell, Linux/Windows CLI, Render/Vercel Deploy.</div>
      </div>
    </div>
    <div class="section" style="margin-bottom:0">
      <div class="section-title">Education, Certs &amp; Languages</div>
      <ul>
        <li><strong>B.S. / Associate in Systems Analysis &amp; Development (ADS)</strong> — Estacio University (2026 – 2028)</li>
        <li><strong>ANBIMA CPA-20 Certification</strong> — Financial Market &amp; Investment Advisory</li>
        <li><strong>Portuguese:</strong> Native / Bilingual (BR)</li>
        <li><strong>English:</strong> Fluent / Advanced (C1) — Written &amp; Spoken</li>
      </ul>
    </div>
  </div>
</body>
</html>
"""

HTML_PT = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8" />
<style>{COMMON_CSS}</style>
</head>
<body>
  <div class="header">
    <div class="name">JOÃO VICTOR AFONSO PESSOA</div>
    <div class="headline">Especialista em Automação com IA, Bots WhatsApp &amp; Sites/Sistemas Web | Python, Playwright &amp; CPA-20</div>
    <div class="contact-bar">
      <span>Belo Horizonte / Lagoa Santa, MG (100% Remoto PJ / Freelance)</span>
      <span>• +55 31 99868-2013</span>
      <span>• <a href="mailto:jvafonso32@gmail.com">jvafonso32@gmail.com</a></span>
      <span>• <a href="https://github.com/jvafonso32-png">github.com/jvafonso32-png</a></span>
      <span>• <a href="https://www.linkedin.com/in/joao-victor-afonso-pessoa-343969341/">LinkedIn</a></span>
      <span>• <a href="https://www.upwork.com/freelancers/~013c04b537aaa6acf5">Upwork</a></span>
    </div>
  </div>

  <div class="section">
    <div class="section-title">Resumo Profissional</div>
    <div class="summary-box">
      <strong>Construtor de Soluções Digitais com IA, Engenheiro de Automação &amp; Especialista Bancário</strong> (Bradesco | Certificação ANBIMA CPA-20 | Graduando em ADS). Combina fluxos modernos de <strong>desenvolvimento acelerado por Inteligência Artificial</strong> com Python, Playwright, JavaScript/React e APIs REST para entregar <strong>sites rápidos, landing pages de alta conversão, bots de WhatsApp e automações sob medida</strong> em dias, com precisão financeira e foco em resultado comercial. Fluente em <strong>Inglês (C1)</strong> e Português nativo.
    </div>
    <div class="highlight-grid">
      <div class="highlight-card">
        <strong>Entrega Rápida com IA</strong>
        <span>Prototipagem e publicação ágil de sites, PWAs, painéis financeiros e Micro-SaaS com validação automatizada.</span>
      </div>
      <div class="highlight-card">
        <strong>Bots WhatsApp &amp; RPA</strong>
        <span>Atendimento automático (Evolution API), captura de leads, web scraping e integração de planilhas/APIs.</span>
      </div>
      <div class="highlight-card">
        <strong>Visão Bancária (CPA-20)</strong>
        <span>Rigor em conciliação financeira, matemática de juros/impostos, atendimento consultivo e compliance.</span>
      </div>
    </div>
  </div>

  <div class="section">
    <div class="section-title">Experiência Profissional</div>
    <div class="item">
      <div class="item-head">
        <div><span class="item-title">Desenvolvedor Web, Bots &amp; Automações com IA</span> <span class="item-sub">— Freelancer / Projetos PJ Remotos</span></div>
        <div class="item-date">Jan 2025 – Atual</div>
      </div>
      <ul>
        <li><strong>Desenvolvimento Ágil Assistido por IA:</strong> Criação e publicação de sites modernos, PWAs instaláveis e sistemas web responsivos (React 18, Vite, Tailwind CSS, Firebase) reduzindo drasticamente o prazo de entrega para clientes.</li>
        <li><strong>Automações &amp; Integrações (Python / Playwright):</strong> Robôs de extração de dados, preenchimento automático de formulários, webhooks e APIs REST com persistência em SQLite e validação criptográfica (<code>HMAC/SHA-256</code>).</li>
        <li><strong>Chatbots Comerciais Omnichannel:</strong> Implantação de bots para WhatsApp (Evolution API), Telegram e comandos de voz na Amazon Alexa (AWS Lambda) para triagem, agendamento e atendimento automático.</li>
      </ul>
    </div>
    <div class="item">
      <div class="item-head">
        <div><span class="item-title">Especialista em Operações Bancárias &amp; Financeiras (Caixa | CPA-20)</span> <span class="item-sub">— Bradesco</span></div>
        <div class="item-date">Abr 2026 – Atual</div>
      </div>
      <ul>
        <li><strong>Operação Crítica &amp; Conciliação:</strong> Rotina diária de alto volume com conferência rigorosa, prevenção a fraudes, cumprimento de metas e normas de compliance bancário.</li>
        <li><strong>Consultoria Financeira Certificada:</strong> Orientação a clientes sobre produtos de investimento e renda fixa com base na certificação oficial <strong>ANBIMA CPA-20</strong>.</li>
      </ul>
    </div>
  </div>

  <div class="section">
    <div class="section-title">Projetos em Produção (Portfólio Comprovado)</div>
    <div class="item">
      <div class="item-head">
        <div class="item-title">1. ELT - Assessor de Finanças — PWA Financeiro, API Python &amp; Bots</div>
        <div class="item-date">PWA • Python • AWS Lambda</div>
      </div>
      <ul>
        <li>Plataforma pessoal Offline-First integrada a servidor HTTP Python (<code>RLock</code> + <code>HMAC/SHA-256</code>), bot inteligente no Telegram em linguagem natural, Skill na Alexa (AWS Lambda) e sincronização segura via GitHub Gist.</li>
      </ul>
    </div>
    <div class="item">
      <div class="item-head">
        <div class="item-title">2. Motor de Atendimento WhatsApp &amp; Integração SQLite</div>
        <div class="item-date">Python • Evolution API • SQLite</div>
      </div>
      <ul>
        <li>Listener em tempo real com parser de intenções conectado ao WhatsApp via Evolution API e banco SQLite, pronto para atendimento comercial e deploy em nuvem (Render).</li>
      </ul>
    </div>
    <div class="item">
      <div class="item-head">
        <div class="item-title">3. Cifrão Calc (Simulador Financeiro) &amp; Portfólio 3D Interativo</div>
        <div class="item-date">React 18 • Tailwind • Chart.js</div>
      </div>
      <ul>
        <li>Calculadora financeira comparativa CDB vs. Poupança (Selic, CDI e tabela regressiva de IR) + vitrine web interativa em 60 FPS com React, GSAP e Three.js.</li>
      </ul>
    </div>
  </div>

  <div class="two-col">
    <div class="section" style="margin-bottom:0">
      <div class="section-title">Habilidades Técnicas &amp; Ferramentas de IA</div>
      <div class="skills-grid">
        <div class="skill-row"><strong>Automação &amp; Bots:</strong> Python, Playwright RPA, Web Scraping, APIs REST, Webhooks, WhatsApp (Evolution API), Telegram.</div>
        <div class="skill-row"><strong>Web &amp; Dados:</strong> JavaScript (ES6+), React 18, HTML5, CSS3, Tailwind CSS, SQLite, Firebase/Firestore, Node.js.</div>
        <div class="skill-row"><strong>IA &amp; Qualidade:</strong> Desenvolvimento Acelerado por IA, Engenharia de Prompt, Avaliação de LLMs, Testes QA, Git/GitHub.</div>
        <div class="skill-row"><strong>Cloud &amp; Deploy:</strong> AWS Lambda, GitHub Actions CI/CD, PowerShell, Deploy Render/Vercel.</div>
      </div>
    </div>
    <div class="section" style="margin-bottom:0">
      <div class="section-title">Formação, Certificações &amp; Idiomas</div>
      <ul>
        <li><strong>Análise e Desenvolvimento de Sistemas (ADS)</strong> — Universidade Estácio (2026 – 2028)</li>
        <li><strong>Certificação ANBIMA CPA-20</strong> — Mercado Financeiro e Investimentos</li>
        <li><strong>Português:</strong> Nativo</li>
        <li><strong>Inglês:</strong> Fluente / Avançado (C1)</li>
      </ul>
    </div>
  </div>
</body>
</html>
"""


def build_both() -> None:
    en_pdf = WORKSPACE / "Resume_Joao_Victor_Afonso_Pessoa_EN.pdf"
    pt_pdf = WORKSPACE / "Curriculo_Joao_Victor_Afonso_Pessoa.pdf"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            page.set_content(HTML_EN, wait_until="load")
            page.pdf(path=str(en_pdf), format="A4", print_background=True)

            page.set_content(HTML_PT, wait_until="load")
            page.pdf(path=str(pt_pdf), format="A4", print_background=True)
        finally:
            browser.close()

    print(f"Generated EN: {en_pdf} ({en_pdf.stat().st_size} bytes)")
    print(f"Generated PT: {pt_pdf} ({pt_pdf.stat().st_size} bytes)")


if __name__ == "__main__":
    build_both()
