#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Autonomous Post-First-Touch WhatsApp Triage & Follow-up Engine.
Path: D:\agentes\scripts_autonomos\outbound_engine\wpp_followup_engine.py

Classifies real business replies in Chrome CDP (port 9222) strictly against leads in
D:\agentes\workspace\leads_extraidos\b2b_leads_crm.csv (never touching personal chats),
triggers mockup creation/delivery when a prospect accepts, nudges reception bots once,
leaves warm referrals open politely, and enforces strict no-spam state-machine guards.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import re
import subprocess
import sys
import time
import unicodedata
import urllib.parse
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import mockup_studio

CRM_CSV_PATH = Path(r"D:\agentes\workspace\leads_extraidos\b2b_leads_crm.csv")
SEND_LOG_PATH = Path(r"D:\agentes\workspace\outbound_logs\wpp_dispatch_log.jsonl")
ESBOCOS_DIR = Path(r"D:\agentes\workspace\esbocos")

BOT_GREETING_HINTS = (
    "agradecemos seu contato",
    "agradece seu contato",
    "como podemos ajudar",
    "como podemos te ajudar",
    "seja bem-vindo",
    "seja muito bem-vindo",
    "bem-vindo(a) a",
    "em breve retornaremos",
    "em breve retornarnaremos",
    "retornaremos assim que possivel",
    "para agilizar seu atendimento",
    "bem-vindo(a)",
    "nossa equipe fara seu atendimento",
    "escolha uma das opcoes abaixo",
    "para realizarmos o agendamento",
    "atendimento adulto e pediatrico",
    "o que posso lhe ajudar",
    "em que podemos ajudar",
    "seja bem vindo(a)",
    "estamos disponiveis de segunda",
    "recebi sua mensagem e assim que possivel",
    "agradecemos por entrar em contato",
    "fora do nosso horario",
    "fora do horario de atendimento",
    "nosso horario de funcionamento",
    "agradecemos sua mensagem",
    "nao estamos disponiveis no momento",
    "em breve voce sera atendido",
    "em breve retornaremos o contato",
    "agradecemos o seu contato e interesse",
    "qual e o seu nome e motivo",
    "responda com 1 ou 2",
    "retornarei o seu contato",
    "retornarei seu contato",
    "em breve estaremos respondendo",
    "obrigada por aguardar",
    "obrigado por aguardar",
    "ja encerramos no expediente",
    "ja encerramos o expediente",
    "nao estamos funcionando",
    "nao estamos atendendo",
    "seja muito bem-vindo(a)",
)

DECLINE_HINTS = (
    "nao temos interesse",
    "nao tenho interesse",
    "nao ha interesse",
    "sem interesse",
    "nao interessa",
    "nao me interessa",
    "nao nos interessa",
    "nao vamos seguir",
    "nao iremos seguir",
    "nao precisamos",
    "nao preciso",
    "nao queremos",
    "nao quero",
    "nao gostaria",
    "nao gostariamos",
    "agora nao",
    "nesse momento nao",
    "neste momento nao",
    "no momento nao",
    "por enquanto nao",
    "atualmente nao",
    "infelizmente nao",
    "desculpe nao",
    "desculpe, nao",
    "desculpa nao",
    "desculpa, nao",
    "nao, obrigad",
    "nao. obrigad",
    "nao obrigad",
    "obrigado, mas nao",
    "obrigada, mas nao",
    "obrigado mas nao",
    "obrigada mas nao",
    "agradeco, mas nao",
    "agradecemos, mas nao",
    "dispenso",
    "dispensamos",
    "nao tem necessidade",
    "sem necessidade",
    "nao pretendemos",
    "nao pretendo",
    "sem condicoes",
    "nao temos condicoes",
    "sem orcamento",
    "nao temos verba",
    "sem verba",
    "fora do orcamento",
    "nao fazemos parceria",
    "nao trabalhamos com",
    "ja temos site",
    "ja temos pagina",
    "ja temos quem faca",
    "ja temos agencia",
    "ja temos suporte",
    "ja contamos com",
    "enviaram uma proposta",
    "ja recebemos proposta",
    "ja temos proposta",
    "nao contratamos",
    "nao autorizo",
    "pode remover",
    "tirar da lista",
    "tirar meu contato",
    "nao mandar mais",
    "pare de mandar",
    "para de enviar",
    "nao entre em contato",
    "remover meu numero",
)

ACCEPT_HINTS = (
    "pode sim",
    "poderia sim",
    "pode mandar",
    "pode manda",
    "pode enviar",
    "pode passar",
    "pode fazer",
    "pode mostrar",
    "pode montar",
    "pode preparar",
    "pode gerar",
    "pode ser",
    "pode encaminhar",
    "encaminha sim",
    "quero ver",
    "quero sim",
    "quero conhecer",
    "gostaria sim",
    "gostaria de ver",
    "gostaria de conhecer",
    "adoraria ver",
    "tenho interesse",
    "temos interesse",
    "me interessa",
    "nos interessa",
    "faz sentido",
    "claro, pode",
    "claro pode",
    "claro, manda",
    "com certeza",
    "sem duvida",
    "sim, por favor",
    "sim por favor",
    "sim, pode",
    "sim pode",
    "sim, quero",
    "sim quero",
    "pode enviar sim",
    "manda sim",
    "manda ai",
    "manda pra mim",
    "manda pra gente",
    "manda por aqui",
    "manda aqui",
    "manda ver",
    "pode mandar por aqui",
    "pode enviar por aqui",
    "envia sim",
    "envia por aqui",
    "envie por aqui",
    "envia pra mim",
    "por favor, envie",
    "por favor envie",
    "envia por favor",
    "vamos ver",
    "bora ver",
    "manda o esboco",
    "envia o esboco",
    "manda a previa",
    "envia a previa",
    "aguardo o esboco",
    "aguardo a previa",
    "fico no aguardo",
    "blz pode",
    "beleza pode",
    "ok pode",
    "show pode",
    "legal, pode",
    "otimo, pode",
    "perfeito, pode",
    "como isso funciona",
    "como funciona",
    "como e isso",
    "me explica",
    "pode explicar",
)

REFERRAL_HINTS = (
    "vou passar",
    "vou repassar",
    "repassar aqui",
    "passar a ideia",
    "passar para o",
    "passar para a",
    "passar pro",
    "encaminhei",
    "encaminhando para",
    "encaminhar para",
    "encaminhar sua proposta",
    "vou encaminhar",
    "enviar para o",
    "mandar para o",
    "diretoria esta analis",
    "analisado a viabilidade",
    "falar com o responsavel",
    "e uma correria",
    "semana que vem",
    "ano que vem",
)

NEUTRAL_THANKS_HINTS = (
    "agradecemos pelo seu contato",
    "obrigado pelo contato",
    "obrigada pelo contato",
)

SYSTEM_NOISE_HINTS = (
    "servico seguro da meta",
    "a ia da meta recebe",
    "digite uma mensagem",
    "desativou as mensagens temporarias",
    "ativou as mensagens temporarias",
    "mudar duracao",
    "criptografia de ponta a ponta",
    "somente as pessoas que fazem parte da conversa",
    "mudou o codigo de seguranca",
)

UNREAD_DIVIDER_RE = re.compile(r"\b\d+\s+mensage(?:m|ns)\s+nao\s+lida(?:s)?\b")

OUR_OUTGOING_PREFIXES = (
    "ola! sou o joao victor",
    "ola, equipe da",
    "ola, pessoal",
    "previa exclusiva da",
    "montei pensando em quem",
    "mostra como fica no",
    "teste ao vivo clicando",
    "se curtir a linha visual",
    "aqui da para testar",
    "anexei como ficaria no",
    "se curtir essa linha visual",
    "o que voce mudaria ou acrescentaria",
    "ficou pronto o esboco",
    "se curtir, coloco no dominio",
    "tambem anexei a previa",
    "passando so para deixar",
    "entregamos a pagina completa",
    "como voces ja estao desenvolvendo",
    "se precisarem acoplar depois",
    "boa tarde, equipe da",
    "bom dia, equipe da",
    "bom dia, pessoal",
    "oi, equipe da",
    "bom dia! que otimo",
    "coloquei os destaques",
    "o que acharam dessa previa",
    "se gostarem da linha visual",
    "imagina, eu que agradeco",
    "fico a inteira disposicao",
    "so para confirmar sem atrapalhar",
    "que otimo, equipe da",
    "segue o esboco visual",
    "ele ja vem com o visual",
    "inclui seus dados locais",
    "para facilitar sem precisar",
    "nao precisa marcar reuniao",
    "se quiserem que eu adapte",
)

BOT_EXTRA_LINE_HINTS = (
    "horario de atendimento",
    "horario de almoco",
    "envie um breve resumo",
    "informe o melhor horario",
    "enquanto aguarda meu retorno",
    "enquanto isso, aproveite para conhecer",
    "voce pode conhecer um",
    "responderemos assim que possivel",
    "responderemos sua mensagem o mais rapido",
    "em caso de urgencia",
    "entre em contato com",
    "por favor, nos informe",
    "atendemos na clinica",
    "nosso atendimento e domiciliar",
    "envie 1 para iniciar",
    "contador souza",
    "agradecemos a compreensao",
    "agradecemos o seu contato",
    "sinta-se a vontade para deixar seu nome",
    "ja ja falo com voce",
    "nos siga no instagram",
    "clique para saber mais",
    "aceitamos cartao",
    "pix aceitamos",
    "obrigada pela sua mensagem",
    "obrigado pela sua mensagem",
    "retornarei o seu contato",
    "espero que sim",
    "qual o seu nome?",
    "como eu posso te ajudar?",
)

PAYMENT_INFO_RE = re.compile(r"\b(cartao|credito|debito|pix|dinheiro|boleto|maquininha)\b")
AWAY_BOT_GUARD_RE = re.compile(
    r"\bnao estamos disponiveis\b|\bnao estamos funcionando\b|\bnao estamos atendendo\b|\bja encerramos\b|\bnao significa que voce nao foi vista\b"
)
HUMAN_DECLINE_RE = re.compile(
    r"\bnao\b[^.!?\n]{0,35}\b(interess\w*|precis\w*|quer\w*|gostari\w*|obrigad\w*|pretend\w*|contrat\w*|verba|condico\w*|orcament\w*)\b"
)
SINGLE_ACCEPT_TOKENS = (
    "sim", "sim!", "simm", "pode", "poderia", "manda", "mande", "envia", "envie",
    "claro", "claro!", "ok", "okay", "beleza", "blz", "show", "topo", "bora",
    "quero", "fechou", "fechado", "otimo", "perfeito", "combinado", "positivo",
)


def _norm(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text or "")
    ascii_txt = "".join(c for c in nfkd if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", ascii_txt).strip().lower()


def _has_accept_signal(txt_norm: str, include_pode_sim: bool = False) -> bool:
    """Return True when normalized text indicates prospect acceptance, ignoring payment notices."""
    if not txt_norm or re.search(r"\bnao\b", txt_norm):
        return False
    txt_clean = re.sub(r"\bespero que sim\b", "", txt_norm).strip()
    if not txt_clean:
        return False
    if txt_clean in SINGLE_ACCEPT_TOKENS or any(h in txt_clean for h in ACCEPT_HINTS):
        return True
    word_pat = r"\b(sim|claro|bora|poderia sim|pode sim)\b" if include_pode_sim else r"\b(sim|claro|bora)\b"
    if re.search(word_pat, txt_clean):
        return True
    if re.search(r"\b(aceito|aceitamos)\b", txt_clean) and not PAYMENT_INFO_RE.search(txt_clean):
        return True
    return False


def classify_reply_text(reply_text: str, current_crm_status: str = "") -> str:
    """Deterministically classify a business's WhatsApp reply into a single state-machine bucket."""
    norm = UNREAD_DIVIDER_RE.sub(" ", _norm(reply_text))
    norm = re.sub(r"\s+", " ", norm).strip()
    if not norm:
        return "SEM_RETORNO"

    all_bot_hints = BOT_GREETING_HINTS + BOT_EXTRA_LINE_HINTS
    lines = [ln.strip() for ln in reply_text.splitlines() if ln.strip()]
    non_bot_lines = [ln for ln in lines if not any(b in _norm(ln) for b in all_bot_hints)]
    non_bot_norm = UNREAD_DIVIDER_RE.sub(" ", _norm(" ".join(non_bot_lines)))
    non_bot_norm = re.sub(r"\s+", " ", non_bot_norm).strip()

    if any(h in norm for h in DECLINE_HINTS):
        if not AWAY_BOT_GUARD_RE.search(norm) or any(h in non_bot_norm for h in DECLINE_HINTS):
            return "RECUSOU"

    if not AWAY_BOT_GUARD_RE.search(norm) and HUMAN_DECLINE_RE.search(norm):
        return "RECUSOU"

    if any(h in norm for h in REFERRAL_HINTS):
        if not re.search(r"\bnao\b", norm) and any(h in norm for h in ACCEPT_HINTS):
            return "QUENTE_ACEITOU"
        return "ENCAMINHOU_SOCIO"

    # Strip bot auto-greeting / schedule / menu lines BEFORE accept-word matching
    if any(b in norm for b in BOT_GREETING_HINTS):
        if len(non_bot_lines) == 0:
            return "BOT_AUTO"
        jh_norm = UNREAD_DIVIDER_RE.sub(" ", _norm(" ".join(non_bot_lines)))
        jh_norm = re.sub(r"\s+", " ", jh_norm).strip()
        if any(h in jh_norm for h in DECLINE_HINTS) or (
            not AWAY_BOT_GUARD_RE.search(jh_norm) and HUMAN_DECLINE_RE.search(jh_norm)
        ):
            return "RECUSOU"
        if _has_accept_signal(jh_norm, include_pode_sim=True):
            return "QUENTE_ACEITOU"
        # Automated welcome menus / away bots without accept/referral/decline are BOT_AUTO
        if not any(h in norm for h in NEUTRAL_THANKS_HINTS):
            return "BOT_AUTO"
        norm = jh_norm

    # Standalone single-word negative (only after away bots already returned BOT_AUTO)
    if norm in ("nao", "nao.", "nao!"):
        return "RECUSOU"

    # Affirmative tokens or explicit accept phrases (guarded against "não")
    if _has_accept_signal(norm, include_pode_sim=False):
        return "QUENTE_ACEITOU"

    if any(h in norm for h in NEUTRAL_THANKS_HINTS):
        return "AGRADECIMENTO_NEUTRO"

    return "RESPOSTA_HUMANA_LIVRE"


def next_action_for_lead(lead: dict[str, str], classification: str) -> dict[str, Any]:
    """Decide safe non-duplicative automated follow-up action based on CRM status + classification."""
    status = lead.get("status", "")
    name = lead.get("name", "")
    short_name = name.split("(")[0].split("–")[0].split(" - ")[0].strip()

    if classification == "RECUSOU":
        return {"action": "MARK_DECLINED", "send": False, "crm_tag": "RECUSOU_ATUAL"}

    if classification == "QUENTE_ACEITOU":
        if status.startswith(("ESBOCO_ENVIADO", "FOLLOWUP_1_ENVIADO")):
            return {"action": "ALREADY_SENT_MOCKUP", "send": False, "crm_tag": status}
        slug = mockup_studio.slugify_company(name)
        esboco_dir = ESBOCOS_DIR / slug
        showcase_png = esboco_dir / f"esboco_{slug}_apresentacao.png"
        pc_png = esboco_dir / f"esboco_{slug}_pc.png"
        mob_png = esboco_dir / f"esboco_{slug}_mobile.png"
        live_url = ""
        try:
            import portfolio_builder
            live_url = portfolio_builder.get_live_preview_url(slug, verify_live=True)
        except Exception:
            live_url = ""

        if live_url:
            balloon_1 = (
                f"Prévia exclusiva da *{short_name}* 👇\n\n"
                f"Mostra como fica no Google e no celular — já com o cliente escolhendo serviço e horário antes de chamar no seu WhatsApp.\n\n"
                f"Teste ao vivo clicando pelo celular:\n{live_url}"
            )
        else:
            balloon_1 = (
                f"Prévia exclusiva da *{short_name}* 👇\n\n"
                f"Mostra como fica no computador e no celular — já com o cliente escolhendo serviço e horário antes de chamar no seu WhatsApp."
            )
        balloon_2 = (
            f"Se curtir a linha visual, adapto com as fotos reais da *{short_name}* e "
            f"coloco no domínio de vocês em até *5 dias úteis*, *sem mensalidade*: "
            f"*R$ 690 no Pix* (ou *R$ 790* em 2x) — *você só paga ao ver pronto no ar e aprovar*.\n\n"
            f"O que você mudaria ou acrescentaria nessa prévia?"
        )
        return {
            "action": "SEND_MOCKUP_IMAGES",
            "send": True,
            "has_ready_mockup": showcase_png.exists() or pc_png.exists(),
            "slug": slug,
            "showcase_png": str(showcase_png if (showcase_png.exists() or not pc_png.exists()) else pc_png),
            "pc_png": str(pc_png),
            "mob_png": str(mob_png),
            "live_url": live_url,
            "crm_tag": "ESBOCO_ENVIADO",
            "message": balloon_1,
            "followup_balloon": balloon_2,
        }

    if classification == "BOT_AUTO":
        if status.startswith(("BOT_ENCAMINHADO_HUMANO", "ESBOCO_ENVIADO", "REATIVACAO_ANCORA_ENVIADA", "TOQUE_CONSULTIVO", "REATIVACAO_INTERATIVA")):
            return {"action": "ALREADY_NUDGED_BOT", "send": False, "crm_tag": status}
        return {
            "action": "SEND_TEXT",
            "send": True,
            "crm_tag": "BOT_ENCAMINHADO_HUMANO",
            "message": (
                "Olá! Sou o João Victor (desenvolvedor web aqui de Lagoa Santa) — "
                "deixei uma mensagem acima oferecendo um esboço visual gratuito para o site/WhatsApp de vocês. "
                "Se puderem encaminhar para o responsável quando houver um tempinho, agradeço!"
            ),
        }

    if classification == "AGRADECIMENTO_NEUTRO":
        if status.startswith(("THAIS_ADAO_FOLLOWUP", "FOLLOWUP_NEUTRO_ENVIADO", "ESBOCO_ENVIADO", "TOQUE_CONSULTIVO", "REATIVACAO_INTERATIVA")):
            return {"action": "ALREADY_FOLLOWED_NEUTRAL", "send": False, "crm_tag": status}
        return {
            "action": "SEND_TEXT",
            "send": True,
            "crm_tag": "FOLLOWUP_NEUTRO_ENVIADO",
            "message": (
                f"Olá, equipe da {short_name}! Tudo bem?\n\n"
                "Só para confirmar sem atrapalhar a rotina aí: querem que eu envie rapidinho aqui pelo WhatsApp um esboço visual gratuito "
                "de como ficaria uma página própria com pré-atendimento automático? É só para visualizarem, sem compromisso!"
            ),
        }

    if classification == "ENCAMINHOU_SOCIO":
        if status.startswith(("BFS_PORTA_ABERTA", "PORTA_ABERTA_SOCIO", "ESBOCO_ENVIADO")):
            return {"action": "ALREADY_REPLIED_REFERRAL", "send": False, "crm_tag": status}
        return {
            "action": "SEND_TEXT",
            "send": True,
            "crm_tag": "PORTA_ABERTA_SOCIO",
            "message": (
                "Imagina, eu que agradeço a atenção! Fim de ano realmente costuma ser bem corrido.\n\n"
                "Fico à inteira disposição quando quiserem dar uma olhada em uma prévia rápida sem compromisso. Ótima semana pra vocês!"
            ),
        }

    return {"action": "MONITOR_ONLY", "send": False, "crm_tag": status}


def load_crm() -> tuple[list[str], list[dict[str, str]]]:
    with CRM_CSV_PATH.open("r", encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f)
        return list(r.fieldnames or []), list(r)


def save_crm(fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    with CRM_CSV_PATH.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


OUR_STAGE_MARKERS = (
    "sem compromisso?",
    "alinhar ajustes e valores!",
    "alinhar os ajustes finais e valores!",
    "tirar dúvida de valores, fico à disposição!",
    "conversarmos rapidinho e alinhar?",
    "se puderem encaminhar para o responsável quando houver um tempinho, agradeço!",
    "ótima semana pra vocês!",
    "sem compromisso!",
    "é só me responder por aqui mesmo!",
    "querem ajustar algum detalhe do visual?",
    "é só me dar um ok!",
    "só me avisar por aqui!",
    "fico à disposição!",
    "quer que eu adapte com as fotos reais de vocês essa semana?",
    "o que você mudaria ou acrescentaria nessa prévia?",
    "o que vocês mudariam ou acrescentariam nessa prévia?",
    "em contato pronto no whatsapp.",
)


def extract_reply_after_last_pitch(main_text: str) -> str:
    """Return text sent AFTER our latest outgoing message inside #main."""
    low = main_text.lower()
    best_end = -1
    for marker in OUR_STAGE_MARKERS:
        pos = low.rfind(marker)
        if pos != -1:
            end_pos = pos + len(marker)
            if end_pos > best_end:
                best_end = end_pos
    if best_end == -1:
        return ""
    tail = main_text[best_end:]
    # Strip trailing composer UI text, timestamps, Meta banners, and our own follow-up messages
    cleaned_lines = []
    for ln in tail.splitlines():
        s = ln.strip()
        if not s or s in ("Digite uma mensagem", "Hoje", "Ontem"):
            continue
        if re.fullmatch(r"\d{2}:\d{2}", s):
            continue
        ns = _norm(s)
        if UNREAD_DIVIDER_RE.fullmatch(ns) or any(noise in ns for noise in SYSTEM_NOISE_HINTS):
            continue
        if ns.startswith(OUR_OUTGOING_PREFIXES):
            continue
        cleaned_lines.append(s)
    return "\n".join(cleaned_lines)


def extract_trailing_incoming_from_page(pg: Any) -> str | None:
    """Read only consecutive incoming WhatsApp bubbles AFTER the very last outgoing bubble."""
    try:
        raw_msgs = pg.evaluate("""() => {
            const main = document.querySelector('#main');
            if (!main) return null;
            const els = Array.from(main.querySelectorAll('[data-id]'));
            if (!els.length) return null;
            const out = [];
            for (let i = els.length - 1; i >= 0; i--) {
                const el = els[i];
                const pre = el.querySelector('[data-pre-plain-text]')?.getAttribute('data-pre-plain-text') || '';
                const isOut = !!el.querySelector('[data-icon*="dblcheck"], [data-icon*="check"], [aria-label*="Entregue"], [aria-label*="Lida"], [aria-label*="Enviada"]') || pre.includes('João Victor:');
                if (isOut) break;
                const sel = el.querySelector('.selectable-text');
                const txt = (sel ? sel.innerText : (el.innerText || '')).trim();
                if (txt) out.unshift(txt);
            }
            return out;
        }""")
    except Exception:
        return None
    if raw_msgs is None:
        return None
    cleaned_lines = []
    for chunk in raw_msgs:
        for ln in str(chunk).splitlines():
            s = ln.strip()
            if not s or s in ("Digite uma mensagem", "Hoje", "Ontem"):
                continue
            if re.fullmatch(r"\d{2}:\d{2}", s):
                continue
            ns = _norm(s)
            if UNREAD_DIVIDER_RE.fullmatch(ns) or any(noise in ns for noise in SYSTEM_NOISE_HINTS):
                continue
            cleaned_lines.append(s)
    return "\n".join(cleaned_lines)


def _collect_unread_tails(pg: Any) -> tuple[set[str], set[str]]:
    """Read 8-digit phone tails and normalized titles visible under 'Não lidas'."""
    tails: set[str] = set()
    names: set[str] = set()
    unread_tab = pg.locator("#side button:has-text('Não lidas'), #side [role='tab']:has-text('Não lidas')")
    all_tab = pg.locator("#side button:has-text('Todas'), #side button:has-text('Tudo'), #side [role='tab']:has-text('Tudo')")
    if unread_tab.count() == 0:
        return tails, names
    try:
        unread_tab.first.click(timeout=2000)
        pg.wait_for_timeout(350)
        pane = pg.locator("#pane-side")
        for _ in range(3):
            for t in pg.locator("#pane-side span[title]").all_inner_texts():
                digits = re.sub(r"\D", "", t)
                if len(digits) >= 8:
                    tails.add(digits[-8:])
                nt = _norm(t)
                if nt:
                    names.add(nt)
            if pane.count() > 0:
                pane.first.evaluate("el => { el.scrollTop += 600; }")
                pg.wait_for_timeout(150)
        if all_tab.count() > 0:
            all_tab.first.click(timeout=2000)
            pg.wait_for_timeout(200)
    except Exception:
        pass
    return tails, names


def select_smart_targets(
    active_leads: list[dict[str, str]],
    unread_tails: set[str],
    unread_names: set[str] | None = None,
    days: int = 7,
    now: datetime | None = None,
) -> list[dict[str, str]]:
    """Select active leads for smart fast scan without dropping recent days or bot handoffs."""
    ref_now = now or datetime.now()
    cutoff_date = (ref_now - timedelta(days=days)).strftime("%Y-%m-%d")
    priority_prefixes = (
        "PRIORITARIO_FECHAMENTO",
        "FECHAMENTO_450_SITE_NO_AR",
        "REATIVACAO_ESBOCO_ENVIADA",
        "ESBOCO_ENVIADO",
        "PORTA_ABERTA",
        "BFS_PORTA_ABERTA",
        "REATIVACAO_ANCORA_ENVIADA",
        "THAIS_ADAO_FOLLOWUP_1",
        "BOT_ENCAMINHADO_HUMANO",
        "FOLLOWUP_NEUTRO_ENVIADO",
    )
    vip_tails = ("85988726",)
    un_names = unread_names or set()
    vip_targets: list[dict[str, str]] = []
    targets: list[dict[str, str]] = []
    for r in active_leads:
        st = r.get("status", "")
        tail = re.sub(r"\D", "", r.get("whatsapp", ""))[-8:]
        n_lead = _norm(r.get("name", ""))
        m_date = re.search(r"(\d{4}-\d{2}-\d{2})", st)
        is_recent = bool(m_date and m_date.group(1) >= cutoff_date)
        is_named_unread = bool(un_names and any(n in n_lead or n_lead in n for n in un_names if len(n) >= 4))
        is_vip = (tail in vip_tails) or st.startswith("PRIORITARIO_FECHAMENTO")
        if is_vip:
            vip_targets.append(r)
        elif (tail and tail in unread_tails) or is_named_unread or st.startswith(priority_prefixes) or is_recent:
            targets.append(r)
    return vip_targets + targets


def _type_multiline(pg: Any, target: Any, text: str, delay: int = 7) -> None:
    target.click()
    lines = text.split("\n")
    for idx_l, line in enumerate(lines):
        if line:
            pg.keyboard.type(line, delay=delay)
        if idx_l < len(lines) - 1:
            pg.keyboard.press("Shift+Enter")


def scan_and_process(
    port: int = 9222,
    execute: bool = False,
    min_delay: int = 25,
    max_delay: int = 45,
    all_chats: bool = False,
) -> dict[str, Any]:
    from playwright.sync_api import sync_playwright
    import wpp_list_organizer

    fieldnames, rows = load_crm()
    active_leads = [
        r for r in rows
        if r.get("approved") == "True"
        and not r.get("status", "").startswith(
            ("PRONTO_PARA_ABORDAGEM", "DESCARTADO", "RECUSOU", "TIMEOUT_SEM_WHATSAPP", "NUMERO_SEM_WHATSAPP")
        )
    ]

    pw = sync_playwright().start()
    report: list[dict[str, Any]] = []
    try:
        b = pw.chromium.connect_over_cdp(f"http://127.0.0.1:{port}")
        pg = [x for x in b.contexts[0].pages if "whatsapp" in x.url][0]
        pg.bring_to_front()

        if not all_chats:
            unread_tails, unread_names = _collect_unread_tails(pg)
            targets = select_smart_targets(active_leads, unread_tails, unread_names=unread_names)
        else:
            targets = active_leads

        for lead in targets:
            wa = lead["whatsapp"]
            if not wpp_list_organizer.open_chat_fast(pg, wa, fallback_goto=True):
                continue
            pg.wait_for_timeout(250)

            dom_reply = extract_trailing_incoming_from_page(pg)
            if dom_reply is not None:
                reply = dom_reply
            else:
                main_txt = pg.locator("#main").inner_text() if pg.locator("#main").count() > 0 else ""
                reply = extract_reply_after_last_pitch(main_txt)
            cls = classify_reply_text(reply, lead.get("status", ""))
            plan = next_action_for_lead(lead, cls)

            item = {
                "name": lead["name"],
                "whatsapp": wa,
                "current_status": lead["status"],
                "classification": cls,
                "reply_snippet": reply[:400],
                "planned_action": plan["action"],
                "will_send": bool(plan.get("send")),
                "executed": False,
            }

            if execute and plan.get("send"):
                if plan["action"] == "SEND_MOCKUP_IMAGES":
                    if not plan.get("has_ready_mockup"):
                        # Render in an isolated child process to avoid nested Playwright sync_playwright() conflicts
                        proc = subprocess.run(
                            [sys.executable, str(Path(mockup_studio.__file__)), "--company", lead["name"]],
                            check=True,
                            capture_output=True,
                            text=True,
                        )
                        assets = json.loads(proc.stdout)
                        showcase_png = assets.get("showcase_png") or assets["pc_png"]
                    else:
                        showcase_png = plan.get("showcase_png") or plan["pc_png"]

                    try:
                        if pg.locator('div[aria-label="Fechar"], span[data-icon="x-viewer"], span[data-icon="x"]').count() > 0 and pg.locator('[aria-label^="Enviar"]').count() > 0:
                            pg.keyboard.press("Escape")
                            pg.wait_for_timeout(400)

                        if pg.locator(':text("Fotos e vídeos")').count() == 0:
                            pg.locator('#main footer button[aria-label="Anexar"]').first.click()
                            pg.wait_for_timeout(600)
                        with pg.expect_file_chooser(timeout=8000) as fc_info:
                            pg.locator(':text("Fotos e vídeos")').first.click()
                        fc_info.value.set_files([showcase_png])
                        pg.wait_for_timeout(2500)
                        cap = pg.locator(
                            'div[contenteditable="true"][aria-label*="legenda"], '
                            'div[contenteditable="true"][aria-placeholder*="legenda"], '
                            'div[contenteditable="true"][aria-label="Digite uma mensagem"]'
                        ).first
                        _type_multiline(pg, cap, plan["message"])
                        pg.wait_for_timeout(500)
                        pg.locator('[role="button"][aria-label^="Enviar"], button[aria-label^="Enviar"], span[data-icon="wds-ic-send-filled"], span[data-icon="send"]').last.click()
                        pg.wait_for_timeout(3500)
                    except Exception:
                        pg.keyboard.press("Escape")
                        pg.wait_for_timeout(300)
                        pg.keyboard.press("Escape")
                        pg.wait_for_timeout(300)
                        box = pg.locator('#main footer div[contenteditable="true"][role="textbox"]').first
                        _type_multiline(pg, box, plan["message"])
                        pg.wait_for_timeout(400)
                        pg.keyboard.press("Enter")
                        pg.wait_for_timeout(2500)
                        item["image_fallback_text"] = True
                    if plan.get("followup_balloon"):
                        box = pg.locator('#main footer div[contenteditable="true"][role="textbox"]').first
                        _type_multiline(pg, box, plan["followup_balloon"])
                        pg.wait_for_timeout(350)
                        pg.keyboard.press("Enter")
                        pg.wait_for_timeout(2200)
                    item["executed"] = True
                elif plan["action"] == "SEND_TEXT":
                    box = pg.locator('#main footer div[contenteditable="true"][role="textbox"]').first
                    _type_multiline(pg, box, plan["message"])
                    pg.wait_for_timeout(400)
                    pg.keyboard.press("Enter")
                    pg.wait_for_timeout(2500)
                    item["executed"] = True

                if item["executed"]:
                    lead["status"] = f"{plan['crm_tag']} ({datetime.now().strftime('%Y-%m-%d %H:%M')})"
                    save_crm(fieldnames, rows)
                    SEND_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
                    with SEND_LOG_PATH.open("a", encoding="utf-8") as lf:
                        lf.write(json.dumps({
                            "ts": datetime.now().isoformat(timespec="seconds"),
                            "name": lead["name"],
                            "whatsapp": wa,
                            "outcome": "SENT_AUTO_FOLLOWUP",
                            "status": lead["status"],
                        }, ensure_ascii=False) + "\n")
                    time.sleep(random.randint(min_delay, max_delay))

            elif cls == "RECUSOU" and not lead["status"].startswith("RECUSOU"):
                if execute:
                    lead["status"] = f"RECUSOU_ATUAL ({datetime.now().strftime('%Y-%m-%d %H:%M')})"
                    save_crm(fieldnames, rows)
                    try:
                        import wpp_list_organizer
                        item["chat_deleted"] = wpp_list_organizer.delete_open_chat(pg)
                    except Exception:
                        pass

            report.append(item)

        return {"ok": True, "execute": execute, "scanned": len(report), "items": report}
    finally:
        pw.stop()


def main() -> int:
    parser = argparse.ArgumentParser(description="Autonomous WhatsApp post-first-touch reply classifier & responder.")
    parser.add_argument("--port", type=int, default=9222)
    parser.add_argument("--execute", action="store_true", help="Send follow-ups & mockups automatically (default: dry-run scan).")
    parser.add_argument("--all", action="store_true", help="Scan every active CRM chat instead of unread + priority leads.")
    parser.add_argument("--min-delay", type=int, default=25)
    parser.add_argument("--max-delay", type=int, default=45)
    args = parser.parse_args()
    res = scan_and_process(port=args.port, execute=args.execute, min_delay=args.min_delay, max_delay=args.max_delay, all_chats=args.all)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
