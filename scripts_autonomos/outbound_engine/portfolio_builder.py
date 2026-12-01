#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
Projects by João — Interactive Portfolio & Live Prospect Preview Publisher.
Path: D:\agentes\scripts_autonomos\outbound_engine\portfolio_builder.py

Generates D:\agentes\workspace\site_portfolio\ (self-contained static bundle ready for
Netlify Drop / Cloudflare Pages / GitHub Pages / Vercel) with:
  - /index.html          -> Authority landing page + 5 clickable live demos + zero-risk offer
  - /demos/<slug>/       -> Interactive live demos across 5 local niches
  - /p/<company_slug>/   -> Individual interactive previews synced from esbocos/<slug>/
"""

from __future__ import annotations

import argparse
import html
import json
import shutil
from pathlib import Path
from typing import Any

import mockup_studio

PORTFOLIO_DIR = Path(r"D:\agentes\workspace\site_portfolio")
CONFIG_PATH = PORTFOLIO_DIR / "config.json"

SHOWCASE_DEMOS: tuple[dict[str, Any], ...] = (
    {
        "name": "Clínica Odontológica Modelo Lagoa Santa",
        "niche": "Clínica Odontológica",
        "city": "Lagoa Santa - MG",
        "rating": 4.9,
        "reviews_count": 128,
        "whatsapp": "5531998682013",
        "tag": "Odontologia",
        "desc": "Hero editorial + 6 tratamentos + pré-triagem de avaliação em 3 cliques.",
    },
    {
        "name": "Estética Avançada Modelo Vetor Norte",
        "niche": "Clínica de Estética",
        "city": "Lagoa Santa - MG",
        "rating": 5.0,
        "reviews_count": 94,
        "whatsapp": "5531998682013",
        "tag": "Estética & Saúde",
        "desc": "Paleta acolhedora de alto valor percebido + qualificação de procedimentos.",
    },
    {
        "name": "Auto Center Modelo Vetor Norte",
        "niche": "Oficina Mecânica e Auto Center",
        "city": "Lagoa Santa - MG",
        "rating": 4.8,
        "reviews_count": 76,
        "whatsapp": "5531998682013",
        "tag": "Oficina & Auto Center",
        "desc": "Foto real de oficina, serviços claros e orçamento pré-formatado no WhatsApp.",
    },
    {
        "name": "Imobiliária Modelo Lagoa Santa",
        "niche": "Imobiliária",
        "city": "Lagoa Santa - MG",
        "rating": 4.9,
        "reviews_count": 62,
        "whatsapp": "5531998682013",
        "tag": "Imobiliária",
        "desc": "Captação para compra, locação e financiamento com filtro automático de interesse.",
    },
    {
        "name": "Advocacia Modelo Empresarial",
        "niche": "Escritório de Advocacia",
        "city": "Lagoa Santa - MG",
        "rating": 5.0,
        "reviews_count": 48,
        "whatsapp": "5531998682013",
        "tag": "Advocacia & Consultoria",
        "desc": "Posicionamento sóbrio de autoridade + triagem discreta por área de atuação.",
    },
)


def load_config(config_path: Path | None = None) -> dict[str, str]:
    target = config_path or CONFIG_PATH
    if not target.exists():
        return {"base_url": ""}
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {"base_url": ""}
    except Exception:
        return {"base_url": ""}


def save_config(base_url: str, config_path: Path | None = None) -> dict[str, str]:
    target = config_path or CONFIG_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    data = {"base_url": base_url.strip().rstrip("/")}
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return data


def _is_url_live(url: str, timeout: int = 3) -> bool:
    """Return True when the public preview responds with HTTP < 400."""
    import urllib.request
    try:
        req = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status < 400
    except Exception:
        return False


def get_live_preview_url(slug: str, config_path: Path | None = None, verify_live: bool = False) -> str:
    base = load_config(config_path).get("base_url", "").strip().rstrip("/")
    if not base:
        return ""
    url = f"{base}/p/{slug}/"
    if verify_live and not _is_url_live(url):
        return ""
    return url


def get_portfolio_url(config_path: Path | None = None) -> str:
    return load_config(config_path).get("base_url", "").strip().rstrip("/")


def sync_preview_to_portfolio(slug_dir: Path, portfolio_dir: Path = PORTFOLIO_DIR) -> Path | None:
    """Copy a lead's clean index.html + hero.jpg into site_portfolio/p/<slug>/ for static hosting."""
    idx = slug_dir / "index.html"
    if not idx.exists():
        return None
    dest = portfolio_dir / "p" / slug_dir.name
    dest.mkdir(parents=True, exist_ok=True)
    shutil.copy2(idx, dest / "index.html")
    hero = slug_dir / "hero.jpg"
    if hero.exists():
        shutil.copy2(hero, dest / "hero.jpg")
    return dest


def build_portfolio(base_url: str | None = None, out_dir: Path = PORTFOLIO_DIR) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    if base_url is not None:
        save_config(base_url, out_dir / "config.json")

    demos_root = out_dir / "demos"
    demo_cards: list[str] = []
    for demo in SHOWCASE_DEMOS:
        slug_dir = mockup_studio.generate_company_mockup(demo, out_root=demos_root)
        rel_href = f"./demos/{slug_dir.name}/index.html"
        rel_img = f"./demos/{slug_dir.name}/hero.jpg"
        demo_cards.append(
            f"""
            <article class="demo-card">
              <div class="demo-thumb"><img src="{html.escape(rel_img)}" alt="{html.escape(demo['tag'])}" /></div>
              <div class="demo-body">
                <span class="demo-tag">{html.escape(demo['tag'])}</span>
                <h3>{html.escape(demo['name'].replace(' Modelo', ''))}</h3>
                <p>{html.escape(demo['desc'])}</p>
                <a class="btn btn-dark" href="{html.escape(rel_href)}" target="_blank">Abrir Demo Interativa →</a>
              </div>
            </article>
            """
        )

    synced_previews: list[str] = []
    if mockup_studio.ESBOCOS_DIR.exists():
        for sub in sorted(mockup_studio.ESBOCOS_DIR.iterdir()):
            if not sub.is_dir() or sub.name.startswith("_"):
                continue
            if sync_preview_to_portfolio(sub, out_dir):
                synced_previews.append(sub.name)

    wa_joao = "5531998682013"
    wa_text = "Olá João! Vi seu portfólio do Vetor Norte e quero tirar uma dúvida sobre a página + pré-atendimento no WhatsApp."
    import urllib.parse
    wa_href = f"https://wa.me/{wa_joao}?text={urllib.parse.quote(wa_text)}"

    index_html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Projects by João · Sites Profissionais + Pré-Atendimento WhatsApp | Lagoa Santa & Vetor Norte</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,500;0,9..144,600;1,9..144,500&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg: #FAF8F4;
      --surface: #FFFFFF;
      --ink: #17201C;
      --muted: #52605A;
      --accent: #146C43;
      --gold: #A87658;
      --border: #E5E0D8;
      --dark: #131917;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: 'Plus Jakarta Sans', sans-serif; background: var(--bg); color: var(--ink); line-height: 1.55; }}
    .wrap {{ max-width: 1140px; margin: 0 auto; padding: 0 22px; }}
    .topbar {{ background: var(--dark); color: #E8E3DA; font-size: 12.5px; text-align: center; padding: 9px 14px; font-weight: 500; }}
    header {{ position: sticky; top: 0; background: rgba(250,248,244,0.94); backdrop-filter: blur(8px); border-bottom: 1px solid var(--border); z-index: 20; }}
    .nav {{ display: flex; justify-content: space-between; align-items: center; padding: 15px 0; gap: 16px; }}
    .logo {{ font-weight: 800; font-size: 18px; letter-spacing: -0.02em; }}
    .logo span {{ color: var(--accent); }}
    .btn {{ display: inline-flex; align-items: center; justify-content: center; gap: 8px; padding: 12px 20px; border-radius: 999px; font-weight: 700; font-size: 13.5px; text-decoration: none; transition: transform .15s ease; }}
    .btn:hover {{ transform: translateY(-1px); }}
    .btn-wa {{ background: var(--accent); color: #fff; }}
    .btn-dark {{ background: var(--dark); color: #fff; width: 100%; }}
    .btn-ghost {{ background: #fff; color: var(--ink); border: 1px solid var(--border); }}
    .hero {{ padding: 54px 0 44px; }}
    .eyebrow {{ display: inline-block; background: #EFEAE1; color: #6B4D38; font-size: 12px; font-weight: 700; padding: 6px 14px; border-radius: 999px; margin-bottom: 18px; text-transform: uppercase; letter-spacing: 0.05em; }}
    h1 {{ font-family: 'Fraunces', serif; font-size: clamp(32px, 4.4vw, 52px); line-height: 1.08; font-weight: 500; max-width: 820px; margin-bottom: 18px; }}
    h1 em {{ font-style: italic; color: var(--gold); }}
    .lead {{ font-size: 17px; color: var(--muted); max-width: 680px; margin-bottom: 26px; }}
    .cta-row {{ display: flex; flex-wrap: wrap; gap: 12px; margin-bottom: 34px; }}
    .trust-strip {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; padding-top: 24px; border-top: 1px solid var(--border); }}
    .trust-item strong {{ display: block; font-size: 17px; margin-bottom: 4px; }}
    .trust-item span {{ font-size: 13.5px; color: var(--muted); }}
    .section {{ padding: 48px 0; }}
    .sec-title {{ font-family: 'Fraunces', serif; font-size: clamp(26px, 3vw, 36px); font-weight: 500; margin-bottom: 10px; }}
    .sec-sub {{ color: var(--muted); max-width: 660px; margin-bottom: 28px; }}
    .demos-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 22px; }}
    .demo-card {{ background: var(--surface); border: 1px solid var(--border); border-radius: 20px; overflow: hidden; display: flex; flex-direction: column; }}
    .demo-thumb img {{ width: 100%; height: 200px; object-fit: cover; display: block; }}
    .demo-body {{ padding: 20px; display: flex; flex-direction: column; flex: 1; gap: 10px; }}
    .demo-tag {{ font-size: 11.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: var(--gold); }}
    .demo-body h3 {{ font-size: 18px; }}
    .demo-body p {{ font-size: 14px; color: var(--muted); flex: 1; }}
    .offer-box {{ background: var(--dark); color: #FAF8F4; border-radius: 24px; padding: 38px; display: grid; grid-template-columns: 1.2fr 0.9fr; gap: 32px; align-items: center; }}
    .offer-price {{ background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.14); border-radius: 18px; padding: 26px; }}
    .strike {{ text-decoration: line-through; color: #9CA3AF; font-size: 15px; }}
    .pix {{ font-size: 38px; font-weight: 800; color: #6EE7B7; line-height: 1.1; margin: 6px 0; }}
    .guarantee {{ background: rgba(110, 231, 183, 0.12); border: 1px solid rgba(110, 231, 183, 0.3); color: #A7F3D0; padding: 12px 14px; border-radius: 12px; font-size: 13.5px; margin-top: 14px; }}
    ul.checks {{ list-style: none; display: grid; gap: 10px; margin-top: 16px; }}
    ul.checks li::before {{ content: "✓ "; color: #6EE7B7; font-weight: 800; }}
    footer {{ text-align: center; padding: 28px 0 42px; font-size: 13px; color: var(--muted); }}
    @media (max-width: 820px) {{
      .trust-strip, .offer-box {{ grid-template-columns: 1fr; }}
      .offer-box {{ padding: 26px 20px; }}
    }}
  </style>
</head>
<body>
  <div class="topbar">Projects by João · Lagoa Santa, Vespasiano e Confins · Atendimento direto sem intermediários</div>
  <header>
    <div class="wrap nav">
      <div class="logo">Projects by <span>João</span></div>
      <a class="btn btn-wa" href="{html.escape(wa_href)}" target="_blank">Falar no WhatsApp</a>
    </div>
  </header>

  <main class="wrap">
    <section class="hero">
      <div class="eyebrow">Desenvolvimento Web Local · Vetor Norte MG</div>
      <h1>Seu site rápido no Google com <em>pré-atendimento automático</em> no WhatsApp.</h1>
      <p class="lead">Substituo links genéricos e páginas lentas por um site sob medida para celular, com simulador de agendamento em 3 cliques que entrega o cliente pronto no seu WhatsApp.</p>
      <div class="cta-row">
        <a class="btn btn-wa" href="#demos">Testar Demonstrações Ao Vivo →</a>
        <a class="btn btn-ghost" href="#investimento">Ver Garantia Risco Zero</a>
      </div>
      <div class="trust-strip">
        <div class="trust-item"><strong>Sem Mensalidade Fixa</strong><span>Site no seu domínio próprio com hospedagem enxuta ou gratuita.</span></div>
        <div class="trust-item"><strong>Pronto em até 5 Dias Úteis</strong><span>Com suas fotos reais, serviços e WhatsApp configurado.</span></div>
        <div class="trust-item"><strong>Pagamento Só na Aprovação</strong><span>Você vê a página rodando no ar antes de concluir o pagamento.</span></div>
      </div>
    </section>

    <section class="section" id="demos">
      <h2 class="sec-title">Teste no seu próprio celular</h2>
      <p class="sec-sub">Abra qualquer modelo abaixo e clique na seção de pré-atendimento para ver como seu cliente já chega organizado no WhatsApp:</p>
      <div class="demos-grid">
        {''.join(demo_cards)}
      </div>
    </section>

    <section class="section" id="investimento">
      <div class="offer-box">
        <div>
          <div class="eyebrow" style="background:rgba(255,255,255,0.1);color:#E8D7CA;">Condição Regional · Vetor Norte</div>
          <h2 class="sec-title" style="color:#fff;">Entrega completa sem reunião demorada nem surpresa</h2>
          <ul class="checks">
            <li>Página rápida 100% responsiva para Google Maps e Instagram</li>
            <li>Widget de pré-triagem em 3 cliques conectado ao seu WhatsApp</li>
            <li>Personalização com fotos reais da sua equipe e serviços</li>
            <li>Configuração do seu domínio (.com.br) sem mensalidade nossa</li>
          </ul>
        </div>
        <div class="offer-price">
          <div class="strike">Valor padrão: R$ 1.400</div>
          <div class="pix">R$ 690 no Pix</div>
          <div style="font-size:14px;color:#D1D5DB;">ou R$ 790 em até 2x</div>
          <div class="guarantee">
            <strong>Garantia Risco Zero:</strong> primeiro monto a prévia com os dados reais da sua empresa no ar; você testa, aprova e só então conclui o pagamento.
          </div>
          <a class="btn btn-wa" style="width:100%;margin-top:16px;" href="{html.escape(wa_href)}" target="_blank">Pedir Prévia da Minha Empresa →</a>
        </div>
      </div>
    </section>
  </main>

  <footer>
    João Victor · Desenvolvedor Web &amp; Automação · Lagoa Santa - MG · WhatsApp (31) 99868-2013
  </footer>
</body>
</html>
"""
    (out_dir / "index.html").write_text(index_html, encoding="utf-8")
    return {
        "ok": True,
        "portfolio_dir": str(out_dir),
        "index_html": str(out_dir / "index.html"),
        "demos_count": len(demo_cards),
        "synced_previews": len(synced_previews),
        "base_url": get_portfolio_url(out_dir / "config.json"),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Build interactive Projects by João portfolio + sync lead previews.")
    parser.add_argument("--base-url", default=None, help="Live public base URL (e.g. https://seu-site.netlify.app).")
    args = parser.parse_args()
    res = build_portfolio(base_url=args.base_url)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
