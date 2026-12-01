const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const UPLOAD_DIR = 'C:\\Users\\joaov\\.gemini\\antigravity\\brain\\f84c5408-5dfe-418d-9d9a-e63da1a0b4cb\\browser_sandbox\\uploads';
const WORKSPACE_OUT = 'D:\\agentes\\workspace\\portfolio_boards';

for (const dir of [UPLOAD_DIR, WORKSPACE_OUT]) {
    if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
}

const bannerHtml = `<!DOCTYPE html>
<html>
<head>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@600;700;800&family=JetBrains+Mono:wght@500;600&display=swap');
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: 1584px;
    height: 396px;
    background: #060a0f;
    font-family: 'Inter', sans-serif;
    overflow: hidden;
    position: relative;
    color: #f8fafc;
  }
  .banner {
    width: 1584px;
    height: 396px;
    position: relative;
    display: flex;
    align-items: center;
    justify-content: flex-end;
    padding: 0 76px 0 460px;
    background:
      radial-gradient(circle at 82% 22%, rgba(16, 185, 129, 0.18), transparent 48%),
      radial-gradient(circle at 45% 85%, rgba(6, 182, 212, 0.12), transparent 50%),
      linear-gradient(135deg, #05080d 0%, #0a121e 55%, #071318 100%);
  }
  .grid {
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient(rgba(255, 255, 255, 0.03) 1px, transparent 1px),
      linear-gradient(90deg, rgba(255, 255, 255, 0.03) 1px, transparent 1px);
    background-size: 36px 36px;
  }
  .accent-line {
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    height: 4px;
    background: linear-gradient(90deg, transparent 15%, #10b981 55%, #06b6d4 90%, transparent 100%);
  }
  .content {
    position: relative;
    z-index: 2;
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 44px;
  }
  .left-col {
    max-width: 650px;
  }
  .eyebrow {
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 0.14em;
    color: #34d399;
    text-transform: uppercase;
    margin-bottom: 12px;
    display: flex;
    align-items: center;
    gap: 10px;
  }
  .dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #10b981;
    box-shadow: 0 0 12px #10b981;
  }
  .headline {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 36px;
    font-weight: 800;
    line-height: 1.15;
    color: #ffffff;
    margin-bottom: 14px;
  }
  .headline span {
    background: linear-gradient(90deg, #34d399, #22d3ee);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }
  .sub {
    font-size: 16px;
    color: #94a3b8;
    line-height: 1.5;
  }
  .pills-card {
    background: rgba(15, 23, 42, 0.78);
    border: 1px solid rgba(52, 211, 153, 0.28);
    border-radius: 18px;
    padding: 24px 28px;
    min-width: 390px;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.5);
  }
  .card-title {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    color: #38bdf8;
    letter-spacing: 0.1em;
    margin-bottom: 14px;
  }
  .tags {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }
  .tag {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    color: #e2e8f0;
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.12);
    padding: 6px 12px;
    border-radius: 8px;
  }
  .tag.highlight {
    color: #34d399;
    border-color: rgba(52, 211, 153, 0.35);
    background: rgba(16, 185, 129, 0.1);
  }
</style>
</head>
<body>
  <div class="banner">
    <div class="grid"></div>
    <div class="accent-line"></div>
    <div class="content">
      <div class="left-col">
        <div class="eyebrow"><span class="dot"></span> OPERAÇÕES BANCÁRIAS · ENGENHARIA DE SOFTWARE & AUTOMAÇÃO</div>
        <div class="headline">Processos Financeiros &<br/><span>Soluções Full-Stack Inteligentes.</span></div>
        <div class="sub">Análise e Desenvolvimento de Sistemas · Automação de Processos · Arquitetura Web & Integração de APIs</div>
      </div>
      <div class="pills-card">
        <div class="card-title">// CERTIFICAÇÃO & CORE STACK</div>
        <div class="tags">
          <span class="tag highlight">ANBIMA CPA-20</span>
          <span class="tag highlight">Operações Bancárias</span>
          <span class="tag highlight">Python & Automação</span>
          <span class="tag">React & JavaScript</span>
          <span class="tag">APIs REST & Webhooks</span>
          <span class="tag highlight">Playwright RPA</span>
          <span class="tag">AWS Lambda</span>
          <span class="tag">English B2/C1</span>
        </div>
      </div>
    </div>
  </div>
</body>
</html>`;

(async () => {
    const browser = await chromium.launch({ headless: true });
    try {
        const page = await browser.newPage({ viewport: { width: 1584, height: 396 }, deviceScaleFactor: 1 });
        await page.setContent(bannerHtml, { waitUntil: 'networkidle' });
        await page.waitForTimeout(300);
        const out1 = path.join(UPLOAD_DIR, 'linkedin_banner_joao.png');
        const out2 = path.join(WORKSPACE_OUT, 'linkedin_banner_joao.png');
        await page.screenshot({ path: out1, type: 'png' });
        fs.copyFileSync(out1, out2);
        console.log('Banner generated:', out1);
    } finally {
        await browser.close();
    }
})();
