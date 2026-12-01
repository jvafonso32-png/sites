const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const UPLOAD_DIR = 'C:\\Users\\joaov\\.gemini\\antigravity\\brain\\f84c5408-5dfe-418d-9d9a-e63da1a0b4cb\\browser_sandbox\\uploads';
const WORKSPACE_OUT = 'D:\\agentes\\workspace\\portfolio_boards';

for (const dir of [UPLOAD_DIR, WORKSPACE_OUT]) {
    if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
}

function imgToDataUri(filePath) {
    const ext = path.extname(filePath).toLowerCase().replace('.', '');
    const mime = ext === 'png' ? 'image/png' : 'image/jpeg';
    const b64 = fs.readFileSync(filePath).toString('base64');
    return `data:${mime};base64,${b64}`;
}

const weedCoverUri = imgToDataUri('D:\\agentes\\workspace\\weedverso_capa_oficial.jpg');
const weedIconUri = imgToDataUri('D:\\agentes\\workspace\\weedverso_staging\\repo\\icon.png');

const commonStyles = `
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: 1600px;
    height: 1000px;
    font-family: 'Inter', sans-serif;
    background: #050908;
    color: #f0fdf4;
    overflow: hidden;
    position: relative;
  }
  .board {
    width: 1600px;
    height: 1000px;
    padding: 44px 56px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
    background:
      radial-gradient(circle at 18% 18%, rgba(0, 255, 102, 0.12), transparent 42%),
      radial-gradient(circle at 85% 80%, rgba(16, 185, 129, 0.10), transparent 45%),
      linear-gradient(180deg, #060b09 0%, #030605 100%);
  }
  .grid-bg {
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient(rgba(0, 255, 102, 0.035) 1px, transparent 1px),
      linear-gradient(90deg, rgba(0, 255, 102, 0.035) 1px, transparent 1px);
    background-size: 40px 40px;
    pointer-events: none;
  }
  .top-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    z-index: 2;
    border-bottom: 1px solid rgba(0, 255, 102, 0.18);
    padding-bottom: 20px;
  }
  .brand-left {
    display: flex;
    align-items: center;
    gap: 16px;
  }
  .brand-dot {
    width: 14px;
    height: 14px;
    border-radius: 50%;
    background: #00FF66;
    box-shadow: 0 0 16px #00FF66;
  }
  .brand-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 24px;
    font-weight: 700;
    letter-spacing: 0.04em;
    color: #ffffff;
  }
  .brand-sub {
    font-size: 18px;
    color: #9ca3af;
    font-weight: 500;
  }
  .status-pill {
    font-family: 'JetBrains Mono', monospace;
    font-size: 15px;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: #00FF66;
    background: rgba(0, 255, 102, 0.09);
    border: 1px solid rgba(0, 255, 102, 0.4);
    padding: 10px 22px;
    border-radius: 999px;
    box-shadow: 0 0 24px rgba(0, 255, 102, 0.15);
  }
  .bottom-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    z-index: 2;
    border-top: 1px solid rgba(255, 255, 255, 0.1);
    padding-top: 18px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 14px;
    letter-spacing: 0.12em;
    color: #94a3b8;
    text-transform: uppercase;
  }
  .stage {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 2;
    padding: 28px 0;
    gap: 40px;
  }
  .browser-mockup {
    width: 100%;
    height: 100%;
    background: #090e0c;
    border-radius: 20px;
    border: 1px solid rgba(0, 255, 102, 0.32);
    box-shadow: 0 30px 80px rgba(0, 0, 0, 0.75), 0 0 40px rgba(0, 255, 102, 0.08);
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }
  .browser-chrome {
    height: 46px;
    background: #0f1714;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    display: flex;
    align-items: center;
    padding: 0 20px;
    gap: 10px;
  }
  .dot-r { width: 12px; height: 12px; border-radius: 50%; background: #ef4444; }
  .dot-y { width: 12px; height: 12px; border-radius: 50%; background: #f59e0b; }
  .dot-g { width: 12px; height: 12px; border-radius: 50%; background: #10b981; }
  .url-bar {
    margin-left: 16px;
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 8px;
    padding: 5px 18px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    color: #a7f3d0;
    width: 460px;
  }
  .browser-body {
    flex: 1;
    padding: 44px 54px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
  }
`;

const boards = [
  // ============================================================================
  // PROJETO 1: PROJECTS BY JOÃO | PORTFÓLIO PRÓPRIO INTERATIVO (4 SLIDES)
  // ============================================================================
  {
    name: '01-projects-by-joao-capa.png',
    html: `<!DOCTYPE html><html><head><style>${commonStyles}</style></head><body>
      <div class="board">
        <div class="grid-bg"></div>
        <div class="top-bar">
          <div class="brand-left">
            <div class="brand-dot"></div>
            <span class="brand-title">PROJECTS BY JOÃO</span>
            <span class="brand-sub">— Portfólio digital interativo em React & GSAP</span>
          </div>
          <div class="status-pill">[ PROJETO PRÓPRIO ]</div>
        </div>
        <div class="stage">
          <div class="browser-mockup">
            <div class="browser-chrome">
              <div class="dot-r"></div><div class="dot-y"></div><div class="dot-g"></div>
              <div class="url-bar">https://projectsbyjoao.dev</div>
            </div>
            <div class="browser-body" style="background: radial-gradient(circle at 75% 35%, rgba(0,255,102,0.16), transparent 55%), #070b09;">
              <div style="display:flex; justify-content:space-between; align-items:center;">
                <div style="font-family:'Space Grotesk'; font-weight:800; font-size:22px; color:#fff; letter-spacing:0.06em;">
                  PROJECTS BY <span style="color:#00FF66;">JOÃO</span>
                </div>
                <div style="display:flex; gap:28px; font-size:15px; color:#cbd5e1; align-items:center;">
                  <span>Início</span><span>Cases Interativos</span><span>Soluções</span><span>Arquitetura</span>
                  <span style="background:#00FF66; color:#04120a; font-weight:700; padding:10px 20px; border-radius:999px;">Iniciar Projeto ↗</span>
                </div>
              </div>
              <div style="display:grid; grid-template-columns: 1.25fr 0.75fr; gap:40px; align-items:center; margin:auto 0;">
                <div>
                  <div style="display:inline-block; font-family:'JetBrains Mono'; font-size:13px; color:#00FF66; border:1px solid rgba(0,255,102,0.4); padding:6px 14px; border-radius:999px; margin-bottom:20px;">
                    REACT 18 · GSAP SCROLLTRIGGER · THREE.JS · MOTION
                  </div>
                  <h1 style="font-family:'Space Grotesk'; font-size:56px; line-height:1.06; font-weight:800; color:#fff; margin-bottom:20px;">
                    Entender o problema.<br/><span style="color:#00FF66;">Construir a solução.</span>
                  </h1>
                  <p style="font-size:20px; line-height:1.55; color:#94a3b8; max-width:680px; margin-bottom:32px;">
                    Engenharia de software Full-Stack, interfaces interativas de alta conversão, motores de automação e sistemas pensados para escalar operações reais.
                  </p>
                  <div style="display:flex; gap:18px;">
                    <div style="background:#00FF66; color:#031109; font-weight:800; padding:16px 32px; border-radius:12px; font-size:17px; box-shadow:0 0 28px rgba(0,255,102,0.35);">Explorar Cases Reais</div>
                    <div style="background:rgba(255,255,255,0.06); border:1px solid rgba(255,255,255,0.16); color:#fff; font-weight:600; padding:16px 28px; border-radius:12px; font-size:17px;">Ver Stack & Método</div>
                  </div>
                </div>
                <div style="background:rgba(12,20,16,0.9); border:1px solid rgba(0,255,102,0.35); border-radius:20px; padding:28px; box-shadow:0 20px 50px rgba(0,0,0,0.6);">
                  <div style="font-family:'JetBrains Mono'; font-size:13px; color:#00FF66; margin-bottom:14px;">// SHOWREEL & MÉTRICAS DE ENTREGA</div>
                  <div style="display:grid; grid-template-columns:1fr 1fr; gap:16px; margin-bottom:18px;">
                    <div style="background:rgba(255,255,255,0.04); padding:18px; border-radius:14px; border:1px solid rgba(255,255,255,0.07);">
                      <div style="font-size:32px; font-weight:800; color:#00FF66; font-family:'Space Grotesk';">60 FPS</div>
                      <div style="font-size:13px; color:#94a3b8; margin-top:4px;">Animações GSAP & Motion</div>
                    </div>
                    <div style="background:rgba(255,255,255,0.04); padding:18px; border-radius:14px; border:1px solid rgba(255,255,255,0.07);">
                      <div style="font-size:32px; font-weight:800; color:#fff; font-family:'Space Grotesk';">100%</div>
                      <div style="font-size:13px; color:#94a3b8; margin-top:4px;">Responsivo Desktop & Mobile</div>
                    </div>
                  </div>
                  <div style="background:rgba(0,255,102,0.07); border:1px solid rgba(0,255,102,0.25); border-radius:14px; padding:18px;">
                    <div style="font-weight:700; color:#fff; font-size:16px; margin-bottom:6px;">Arquitetura Orientada a Conversão</div>
                    <div style="font-size:14px; color:#a7f3d0; line-height:1.45;">Navegação narrativa por capítulos, vídeo interativo e páginas de alta velocidade em Vite + React.</div>
                  </div>
                </div>
              </div>
              <div style="display:flex; gap:36px; border-top:1px solid rgba(255,255,255,0.08); padding-top:20px; font-size:14px; color:#94a3b8;">
                <span><strong style="color:#00FF66;">01.</strong> Sistemas & Dashboards Operacionais</span>
                <span><strong style="color:#00FF66;">02.</strong> Landing Pages & Showcases 3D</span>
                <span><strong style="color:#00FF66;">03.</strong> Automação & Inteligência Artificial</span>
              </div>
            </div>
          </div>
        </div>
        <div class="bottom-bar">
          <span>CAPTURA DA INTERFACE · PROJECTS BY JOÃO</span>
          <span>DESKTOP · REACT + VITE + GSAP</span>
        </div>
      </div>
    </body></html>`
  },
  {
    name: '02-projects-by-joao-cases.png',
    html: `<!DOCTYPE html><html><head><style>${commonStyles}</style></head><body>
      <div class="board">
        <div class="grid-bg"></div>
        <div class="top-bar">
          <div class="brand-left">
            <div class="brand-dot"></div>
            <span class="brand-title">PROJECTS BY JOÃO</span>
            <span class="brand-sub">— Vitrine de Cases e Narrativa Visual Interativa</span>
          </div>
          <div class="status-pill">[ ARQUITETURA FRONT-END ]</div>
        </div>
        <div class="stage">
          <div class="browser-mockup">
            <div class="browser-chrome">
              <div class="dot-r"></div><div class="dot-y"></div><div class="dot-g"></div>
              <div class="url-bar">https://projectsbyjoao.dev/#/cases</div>
            </div>
            <div class="browser-body" style="background:#080d0b;">
              <div>
                <div style="font-family:'JetBrains Mono'; color:#00FF66; font-size:14px; margin-bottom:8px;">PORTFÓLIO DE ENGENHARIA E DESIGN INTERATIVO</div>
                <h2 style="font-family:'Space Grotesk'; font-size:40px; font-weight:800; color:#fff;">Cases Construídos com Visão de Negócio</h2>
              </div>
              <div style="display:grid; grid-template-columns:repeat(3, 1fr); gap:24px; margin:auto 0;">
                <div style="background:#0d1512; border:1px solid rgba(0,255,102,0.3); border-radius:18px; padding:26px; display:flex; flex-direction:column; justify-content:space-between; height:420px;">
                  <div>
                    <span style="font-family:'JetBrains Mono'; font-size:12px; color:#00FF66; background:rgba(0,255,102,0.1); padding:5px 12px; border-radius:999px;">BI & OPERAÇÕES</span>
                    <h3 style="font-family:'Space Grotesk'; font-size:26px; color:#fff; margin:16px 0 10px;">Business Radar & Controle Financeiro</h3>
                    <p style="font-size:15px; color:#94a3b8; line-height:1.5;">Painel executivo para leitura de indicadores em tempo real, margens operacionais e acompanhamento de metas mensais.</p>
                  </div>
                  <div style="background:#060a08; border:1px solid rgba(255,255,255,0.08); border-radius:12px; padding:16px;">
                    <div style="display:flex; justify-content:space-between; font-size:13px; color:#cbd5e1; margin-bottom:8px;"><span>Eficiência Operacional</span><span style="color:#00FF66; font-weight:700;">+42.8%</span></div>
                    <div style="height:8px; background:#1e293b; border-radius:999px; overflow:hidden;"><div style="width:78%; height:100%; background:#00FF66;"></div></div>
                  </div>
                </div>
                <div style="background:#0d1512; border:1px solid rgba(0,255,102,0.3); border-radius:18px; padding:26px; display:flex; flex-direction:column; justify-content:space-between; height:420px;">
                  <div>
                    <span style="font-family:'JetBrains Mono'; font-size:12px; color:#00FF66; background:rgba(0,255,102,0.1); padding:5px 12px; border-radius:999px;">SHOWCASE IMOBILIÁRIO & 3D</span>
                    <h3 style="font-family:'Space Grotesk'; font-size:26px; color:#fff; margin:16px 0 10px;">North Residence & Jornada Interativa</h3>
                    <p style="font-size:15px; color:#94a3b8; line-height:1.5;">Apresentação imersiva guiada por scroll (GSAP Timeline) com transições cinematográficas e captação qualificada de leads.</p>
                  </div>
                  <div style="background:#060a08; border:1px solid rgba(255,255,255,0.08); border-radius:12px; padding:16px;">
                    <div style="display:flex; justify-content:space-between; font-size:13px; color:#cbd5e1; margin-bottom:8px;"><span>Retenção Visual na Página</span><span style="color:#00FF66; font-weight:700;">3.4x Maior</span></div>
                    <div style="height:8px; background:#1e293b; border-radius:999px; overflow:hidden;"><div style="width:88%; height:100%; background:#00FF66;"></div></div>
                  </div>
                </div>
                <div style="background:#0d1512; border:1px solid rgba(0,255,102,0.3); border-radius:18px; padding:26px; display:flex; flex-direction:column; justify-content:space-between; height:420px;">
                  <div>
                    <span style="font-family:'JetBrains Mono'; font-size:12px; color:#00FF66; background:rgba(0,255,102,0.1); padding:5px 12px; border-radius:999px;">AUTOMAÇÃO & AGENTES IA</span>
                    <h3 style="font-family:'Space Grotesk'; font-size:26px; color:#fff; margin:16px 0 10px;">Fluxos Editoriais & Bots Inteligentes</h3>
                    <p style="font-size:15px; color:#94a3b8; line-height:1.5;">Orquestração de múltiplos agentes para triagem, produção de conteúdo, extração de dados e atendimento automatizado.</p>
                  </div>
                  <div style="background:#060a08; border:1px solid rgba(255,255,255,0.08); border-radius:12px; padding:16px;">
                    <div style="display:flex; justify-content:space-between; font-size:13px; color:#cbd5e1; margin-bottom:8px;"><span>Redução de Trabalho Manual</span><span style="color:#00FF66; font-weight:700;">-85% Tempo</span></div>
                    <div style="height:8px; background:#1e293b; border-radius:999px; overflow:hidden;"><div style="width:85%; height:100%; background:#00FF66;"></div></div>
                  </div>
                </div>
              </div>
              <div style="display:flex; justify-content:space-between; color:#94a3b8; font-size:14px;">
                <span>Navegação fluida sem recarregamento (SPA)</span>
                <span style="color:#00FF66; font-family:'JetBrains Mono';">PROJECTS BY JOÃO · SISTEMA DE DEMONSTRAÇÃO</span>
              </div>
            </div>
          </div>
        </div>
        <div class="bottom-bar">
          <span>EXPERIÊNCIA DIGITAL · CASES INTERATIVOS</span>
          <span>DESKTOP · ANIMAÇÕES & STORYTELLING</span>
        </div>
      </div>
    </body></html>`
  },
  {
    name: '03-projects-by-joao-mobile.png',
    html: `<!DOCTYPE html><html><head><style>${commonStyles}</style></head><body>
      <div class="board">
        <div class="grid-bg"></div>
        <div class="top-bar">
          <div class="brand-left">
            <div class="brand-dot"></div>
            <span class="brand-title">PROJECTS BY JOÃO</span>
            <span class="brand-sub">— Experiência Mobile-First com Gestos Touch & Swipe</span>
          </div>
          <div class="status-pill">[ DESIGN RESPONSIVO ]</div>
        </div>
        <div class="stage" style="gap:54px;">
          <!-- 3 Phone Mockups -->
          <div style="width:360px; height:720px; background:#090f0d; border:3px solid rgba(0,255,102,0.45); border-radius:42px; padding:26px; display:flex; flex-direction:column; justify-content:space-between; box-shadow:0 25px 60px rgba(0,0,0,0.8);">
            <div style="width:90px; height:6px; background:#1e293b; border-radius:999px; margin:0 auto;"></div>
            <div>
              <div style="font-family:'JetBrains Mono'; font-size:11px; color:#00FF66; margin-bottom:10px;">PROJECTS BY JOÃO · MOBILE</div>
              <h3 style="font-family:'Space Grotesk'; font-size:28px; color:#fff; line-height:1.15; margin-bottom:14px;">Tecnologia com visão de negócio no bolso.</h3>
              <p style="font-size:14px; color:#94a3b8; line-height:1.5;">Adaptação inteligente de viewport (320px a 430px) com controles touch dedicados e carregamento otimizado.</p>
            </div>
            <div style="background:rgba(0,255,102,0.1); border:1px solid rgba(0,255,102,0.35); padding:16px; border-radius:16px;">
              <div style="font-size:13px; font-weight:700; color:#fff;">Showreel Vertical 9:16</div>
              <div style="font-size:12px; color:#a7f3d0; margin-top:4px;">Controles nativos de áudio e CTA direto para WhatsApp.</div>
            </div>
            <div style="background:#00FF66; color:#03120a; text-align:center; font-weight:800; padding:14px; border-radius:14px; font-size:15px;">Vamos Conversar ↗</div>
          </div>

          <div style="width:360px; height:720px; background:#090f0d; border:3px solid rgba(0,255,102,0.45); border-radius:42px; padding:26px; display:flex; flex-direction:column; justify-content:space-between; box-shadow:0 25px 60px rgba(0,0,0,0.8);">
            <div style="width:90px; height:6px; background:#1e293b; border-radius:999px; margin:0 auto;"></div>
            <div>
              <div style="font-family:'JetBrains Mono'; font-size:11px; color:#00FF66; margin-bottom:10px;">CAPÍTULOS POR SWIPE</div>
              <h3 style="font-family:'Space Grotesk'; font-size:26px; color:#fff; line-height:1.2; margin-bottom:12px;">Navegação por Gestos Horizontais</h3>
              <div style="background:#0e1714; border:1px solid rgba(255,255,255,0.08); border-radius:16px; padding:18px; margin-top:16px;">
                <div style="font-size:12px; color:#00FF66; font-family:'JetBrains Mono';">ETAPA 01 / 04</div>
                <div style="font-size:18px; font-weight:700; color:#fff; margin:8px 0;">Diagnóstico & Arquitetura</div>
                <div style="font-size:13px; color:#94a3b8; line-height:1.45;">Mapeamento de gargalos operacionais e prototipação rápida focada no usuário final.</div>
              </div>
              <div style="background:#0e1714; border:1px solid rgba(255,255,255,0.08); border-radius:16px; padding:18px; margin-top:14px;">
                <div style="font-size:12px; color:#00FF66; font-family:'JetBrains Mono';">ETAPA 02 / 04</div>
                <div style="font-size:18px; font-weight:700; color:#fff; margin:8px 0;">Implementação Full-Stack</div>
                <div style="font-size:13px; color:#94a3b8; line-height:1.45;">Código limpo em React, Node.js e Python com integração de APIs e automação.</div>
              </div>
            </div>
            <div style="display:flex; justify-content:center; gap:8px;">
              <div style="width:28px; height:8px; border-radius:99px; background:#00FF66;"></div>
              <div style="width:8px; height:8px; border-radius:99px; background:#334155;"></div>
              <div style="width:8px; height:8px; border-radius:99px; background:#334155;"></div>
              <div style="width:8px; height:8px; border-radius:99px; background:#334155;"></div>
            </div>
          </div>
        </div>
        <div class="bottom-bar">
          <span>CAPTURA DA INTERFACE · EXPERIÊNCIA MOBILE</span>
          <span>SMARTPHONE · GESTOS TOUCH & RESPONSIVIDADE</span>
        </div>
      </div>
    </body></html>`
  },

  // ============================================================================
  // PROJETO 2: WEEDVERSO | ECOSSISTEMA FULL-STACK PWA & BOTS (4 SLIDES)
  // ============================================================================
  {
    name: '01-weedverso-capa-v3.png',
    html: `<!DOCTYPE html><html><head><style>${commonStyles}</style></head><body>
      <div class="board">
        <div class="grid-bg"></div>
        <div class="top-bar">
          <div class="brand-left">
            <div class="brand-dot"></div>
            <span class="brand-title">WEEDVERSO</span>
            <span class="brand-sub">— Plataforma Full-Stack PWA de Finanças, Rotina Gamificada & Bots</span>
          </div>
          <div class="status-pill">[ SISTEMA EM PRODUÇÃO ]</div>
        </div>
        <div class="stage">
          <div class="browser-mockup">
            <div class="browser-chrome">
              <div class="dot-r"></div><div class="dot-y"></div><div class="dot-g"></div>
              <div class="url-bar">https://weedverso.app · Sincronizado com Telegram & Alexa</div>
            </div>
            <div class="browser-body" style="padding:0; display:grid; grid-template-columns: 1.05fr 0.95fr; overflow:hidden;">
              <div style="padding:44px 48px; display:flex; flex-direction:column; justify-content:space-between; background:#060b09;">
                <div>
                  <div style="display:inline-block; font-family:'JetBrains Mono'; font-size:12px; color:#00FF66; background:rgba(0,255,102,0.1); border:1px solid rgba(0,255,102,0.35); padding:6px 14px; border-radius:999px; margin-bottom:18px;">
                    PWA OFFLINE-FIRST · PYTHON API · TELEGRAM BOT · ALEXA SKILL
                  </div>
                  <h1 style="font-family:'Space Grotesk'; font-size:44px; font-weight:800; color:#fff; line-height:1.1; margin-bottom:18px;">
                    Gestão Financeira, Metas e <span style="color:#00FF66;">Rotina Gamificada.</span>
                  </h1>
                  <p style="font-size:17px; color:#94a3b8; line-height:1.55; margin-bottom:24px;">
                    Ecossistema completo com painel web instalável (PWA), servidor HTTP em Python com estado compartilhado thread-safe, bot no Telegram e comandos de voz na Amazon Alexa.
                  </p>
                </div>
                <div style="display:grid; grid-template-columns:1fr 1fr; gap:14px;">
                  <div style="background:#0c1512; border:1px solid rgba(0,255,102,0.25); padding:16px; border-radius:14px;">
                    <div style="font-size:12px; color:#94a3b8;">SALDO CONTA + VA/VR</div>
                    <div style="font-size:24px; font-weight:800; color:#00FF66; margin-top:4px;">Controle Multi-Carteira</div>
                  </div>
                  <div style="background:#0c1512; border:1px solid rgba(0,255,102,0.25); padding:16px; border-radius:14px;">
                    <div style="font-size:12px; color:#94a3b8;">SISTEMA DE EVOLUÇÃO</div>
                    <div style="font-size:24px; font-weight:800; color:#fff; margin-top:4px;">XP, Streaks & Pomodoro</div>
                  </div>
                </div>
              </div>
              <div style="position:relative; background:#020504; display:flex; align-items:center; justify-content:center; overflow:hidden; border-left:1px solid rgba(0,255,102,0.2);">
                <img src="${weedCoverUri}" style="width:100%; height:100%; object-fit:cover;" />
              </div>
            </div>
          </div>
        </div>
        <div class="bottom-bar">
          <span>CAPTURA DA INTERFACE · ECOSSISTEMA WEEDVERSO</span>
          <span>FULL-STACK PWA · PYTHON & JAVASCRIPT</span>
        </div>
      </div>
    </body></html>`
  },
  {
    name: '02-weedverso-bots-sync.png',
    html: `<!DOCTYPE html><html><head><style>${commonStyles}</style></head><body>
      <div class="board">
        <div class="grid-bg"></div>
        <div class="top-bar">
          <div class="brand-left">
            <div class="brand-dot"></div>
            <span class="brand-title">WEEDVERSO</span>
            <span class="brand-sub">— Integração Omnichannel: Bot Telegram, Amazon Alexa & Cloud Sync</span>
          </div>
          <div class="status-pill">[ AUTOMAÇÃO & BOTS ]</div>
        </div>
        <div class="stage">
          <div style="display:grid; grid-template-columns:repeat(3, 1fr); gap:28px; width:100%; height:100%;">
            <div style="background:#0a120f; border:1px solid rgba(0,255,102,0.32); border-radius:20px; padding:32px; display:flex; flex-direction:column; justify-content:space-between;">
              <div>
                <div style="font-family:'JetBrains Mono'; font-size:13px; color:#00FF66; margin-bottom:12px;">01 // TELEGRAM BOT API</div>
                <h3 style="font-family:'Space Grotesk'; font-size:28px; color:#fff; margin-bottom:14px;">Lançamentos em Linguagem Natural</h3>
                <p style="font-size:16px; color:#94a3b8; line-height:1.55;">Registro instantâneo de gastos, consulta de saldos (Conta Corrente, VA Mercado, VA Refeição, Cartão) e check-in de hábitos direto pelo chat do Telegram.</p>
              </div>
              <div style="background:#050907; border:1px solid rgba(255,255,255,0.08); border-radius:14px; padding:18px; font-family:'JetBrains Mono'; font-size:13px; color:#a7f3d0;">
                <div>&gt; "gastei 45 no mercado no vale"</div>
                <div style="color:#00FF66; margin-top:8px;">✓ Despesa R$ 45,00 debitada de VA Mercado. Saldo atualizado!</div>
              </div>
            </div>
            <div style="background:#0a120f; border:1px solid rgba(0,255,102,0.32); border-radius:20px; padding:32px; display:flex; flex-direction:column; justify-content:space-between;">
              <div>
                <div style="font-family:'JetBrains Mono'; font-size:13px; color:#00FF66; margin-bottom:12px;">02 // AMAZON ALEXA SKILL</div>
                <h3 style="font-family:'Space Grotesk'; font-size:28px; color:#fff; margin-bottom:14px;">Comandos de Voz via AWS Lambda</h3>
                <p style="font-size:16px; color:#94a3b8; line-height:1.55;">Modelo de interação em Português (pt-BR) integrado via AWS Lambda para consultar resumo do dia, metas pendentes e registrar transações por voz.</p>
              </div>
              <div style="background:#050907; border:1px solid rgba(255,255,255,0.08); border-radius:14px; padding:18px; font-family:'JetBrains Mono'; font-size:13px; color:#a7f3d0;">
                <div>&gt; "Alexa, abrir Weedverso e consultar meu saldo"</div>
                <div style="color:#00FF66; margin-top:8px;">✓ Sincronizando estado em nuvem em tempo real.</div>
              </div>
            </div>
            <div style="background:#0a120f; border:1px solid rgba(0,255,102,0.32); border-radius:20px; padding:32px; display:flex; flex-direction:column; justify-content:space-between;">
              <div>
                <div style="font-family:'JetBrains Mono'; font-size:13px; color:#00FF66; margin-bottom:12px;">03 // CLOUD SYNC & SEGURANÇA</div>
                <h3 style="font-family:'Space Grotesk'; font-size:28px; color:#fff; margin-bottom:14px;">API Python & GitHub Gist Sync</h3>
                <p style="font-size:16px; color:#94a3b8; line-height:1.55;">Backend construído 100% com Python Standard Library, locks reentrantes (RLock), assinatura HMAC/SHA-256 e backup automático criptografado.</p>
              </div>
              <div style="background:#050907; border:1px solid rgba(255,255,255,0.08); border-radius:14px; padding:18px; font-family:'JetBrains Mono'; font-size:13px; color:#a7f3d0;">
                <div>STATUS: 100% TEST SUITE PASSING</div>
                <div style="color:#00FF66; margin-top:8px;">✓ Sincronização multi-dispositivo ativa</div>
              </div>
            </div>
          </div>
        </div>
        <div class="bottom-bar">
          <span>ARQUITETURA DE INTEGRAÇÃO · WEEDVERSO</span>
          <span>PYTHON API · TELEGRAM BOT · AWS LAMBDA</span>
        </div>
      </div>
    </body></html>`
  },

  // ============================================================================
  // PROJETO 3: SIMULADOR FINANCEIRO CDB VS POUPANÇA | FINTECH SPA (2 SLIDES)
  // ============================================================================
  {
    name: '01-fintech-cdb-capa.png',
    fileUrl: 'file:///' + path.resolve('D:/agentes/workspace/cdb_vs_poupanca/index.html').replace(/\\/g, '/')
  }
];

(async () => {
    const browser = await chromium.launch({ headless: true });
    try {
        const page = await browser.newPage({ viewport: { width: 1600, height: 1000 }, deviceScaleFactor: 1 });

        for (const b of boards) {
            if (b.html) {
                await page.setContent(b.html, { waitUntil: 'networkidle' });
                await page.waitForTimeout(400);
            } else if (b.fileUrl) {
                // Capture actual live CDB vs Poupanca app and frame it!
                await page.goto(b.fileUrl, { waitUntil: 'networkidle' });
                await page.waitForTimeout(800);
                const appShotB64 = (await page.screenshot({ type: 'png' })).toString('base64');
                const framedHtml = `<!DOCTYPE html><html><head><style>${commonStyles}</style></head><body>
                  <div class="board">
                    <div class="grid-bg"></div>
                    <div class="top-bar">
                      <div class="brand-left">
                        <div class="brand-dot"></div>
                        <span class="brand-title">FINTECH YIELD SIMULATOR</span>
                        <span class="brand-sub">— Aplicação Web Interativa para Simulação de CDB vs. Poupança</span>
                      </div>
                      <div class="status-pill">[ APLICAÇÃO WEB SPA ]</div>
                    </div>
                    <div class="stage">
                      <div class="browser-mockup">
                        <div class="browser-chrome">
                          <div class="dot-r"></div><div class="dot-y"></div><div class="dot-g"></div>
                          <div class="url-bar">https://simulador-renda-fixa.vercel.app</div>
                        </div>
                        <div class="browser-body" style="padding:0; overflow:hidden;">
                          <img src="data:image/png;base64,${appShotB64}" style="width:100%; height:100%; object-fit:cover; object-position:top;" />
                        </div>
                      </div>
                    </div>
                    <div class="bottom-bar">
                      <span>CAPTURA DA INTERFACE · SIMULADOR FINANCEIRO</span>
                      <span>DESKTOP · TAILWIND CSS & CHART.JS</span>
                    </div>
                  </div>
                </body></html>`;
                await page.setContent(framedHtml, { waitUntil: 'load' });
                await page.waitForTimeout(200);
            }

            const out1 = path.join(UPLOAD_DIR, b.name);
            const out2 = path.join(WORKSPACE_OUT, b.name);
            await page.screenshot({ path: out1, type: 'png' });
            fs.copyFileSync(out1, out2);
            console.log('Generated:', b.name);
        }
    } finally {
        await browser.close();
    }
})();
