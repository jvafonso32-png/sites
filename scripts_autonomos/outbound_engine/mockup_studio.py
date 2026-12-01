#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Editorial Website & Labeled PC/Mobile Mockup Studio (`web-mockup-designer` engine).
Path: D:\agentes\scripts_autonomos\outbound_engine\mockup_studio.py

Generates rich, bespoke interactive HTML landing pages (matching luxury editorial quality)
and renders explicitly labeled PC (`VERSÃO COMPUTADOR`) & Mobile (`VERSÃO CELULAR`) PNG assets
for every B2B prospect in D:\agentes\workspace\leads_extraidos\b2b_leads_crm.csv.
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import re
import shutil
import unicodedata
import urllib.parse
from pathlib import Path
from typing import Any

import lead_auditor

ESBOCOS_DIR = Path(r"D:\agentes\workspace\esbocos")
ASSETS_DIR = ESBOCOS_DIR / "_assets"
CRM_CSV_PATH = Path(r"D:\agentes\workspace\leads_extraidos\b2b_leads_crm.csv")

NICHE_CONFIGS: dict[str, dict[str, Any]] = {
    "odontologia": {
        "asset": "odontologia.jpg",
        "palette": {
            "ivory": "#F8FAFB",
            "surface": "#FFFFFF",
            "blush": "#EAF3F3",
            "espresso": "#0F2933",
            "bronze": "#0F766E",
            "bronze_soft": "#B9DFDB",
            "muted": "#4B646D",
            "border": "#D9E7E8",
            "wrap_bg": "#112127",
        },
        "kicker": "Odontologia Moderna & Reabilitação Oral",
        "headline_a": "Sorrisos planejados com ",
        "headline_em": "precisão clínica",
        "headline_b": " e agendamento em segundos.",
        "sub": "Estrutura odontológica completa reunindo estética dental, implantodontia, prevenção e triagem rápida direto pelo WhatsApp.",
        "cta_main": "Agendar Avaliação no WhatsApp",
        "cta_sec": "Explorar Tratamentos",
        "unit_label": "Atendimento odontológico humanizado e hora marcada",
        "services": [
            ("Estética Dental", "~45 min", "Clareamento & Lentes", "Planejamento digital do sorriso, clareamento seguro e restaurações estéticas naturais."),
            ("Implantes & Cirurgias", "Sob avaliação", "Implantodontia Avançada", "Reabilitação com implantes modernos e acompanhamento pós-operatório próximo."),
            ("Ortodontia", "Mensal", "Alinhadores & Aparelhos", "Correção do alinhamento e mordida para crianças, jovens e adultos com previsibilidade."),
            ("Endodontia", "Sessão ágil", "Tratamento de Canal", "Técnicas atuais para alívio rápido da dor e preservação da estrutura dentária."),
            ("Prótese Dentária", "Sob medida", "Reabilitação Oral", "Restabelecimento da mastigação e estética com conforto e durabilidade."),
            ("Prevenção & Infantil", "~40 min", "Clínica Geral & Kids", "Check-up completo, profilaxia sem traumas e cuidado contínuo para toda a família."),
        ],
        "triage_items": ["Avaliação / Check-up", "Implantes ou Siso", "Clareamento / Estética", "Ortodontia / Canal"],
        "triage_role": "recepção odontológica",
        "audience": "paciente",
    },
    "estetica": {
        "asset": "estetica.jpg",
        "palette": {
            "ivory": "#FAF7F2",
            "surface": "#FFFFFF",
            "blush": "#F3EBE2",
            "espresso": "#261C18",
            "bronze": "#A87658",
            "bronze_soft": "#E8D7CA",
            "muted": "#6E5D55",
            "border": "#E8DFD6",
            "wrap_bg": "#1D1512",
        },
        "kicker": "Estética Avançada Facial & Corporal",
        "headline_a": "Beleza natural, ",
        "headline_em": "precisão estética",
        "headline_b": " e agendamento em segundos.",
        "sub": "Protocolos personalizados pensados para valorizar seus traços com segurança, naturalidade e atendimento acolhedor.",
        "cta_main": "Fazer Pré-Avaliação no WhatsApp",
        "cta_sec": "Explorar Protocolos",
        "unit_label": "Protocolos individualizados com hora marcada",
        "services": [
            ("Facial Premium", "~45 min", "Harmonização Facial Natural", "Equilíbrio de proporções e sustentação respeitando sua anatomia e expressão."),
            ("Rejuvenescimento", "~30–45 min", "Toxina & Bioestimuladores", "Suavização de linhas dinâmicas com estímulo progressivo de colágeno."),
            ("Saúde da Pele", "~60 min", "Limpeza Profunda & Peelings", "Renovação celular, controle de oleosidade, manchas e luminosidade imediata."),
            ("Textura & Viço", "~50 min", "Microagulhamento & Skinbooster", "Hidratação intradérmica e melhora visível de textura, poros e cicatrizes."),
            ("Corporal", "Sob avaliação", "Estética Corporal Avançada", "Protocolos combinados para firmeza, contorno corporal e drenagem especializada."),
            ("Acompanhamento", "Contínuo", "Plano Anual de Cuidados", "Cronograma personalizado de manutenção para resultados consistentes."),
        ],
        "triage_items": ["Harmonização Facial", "Botox / Bioestimuladores", "Limpeza / Peeling", "Estética Corporal"],
        "triage_role": "recepção da clínica",
        "audience": "paciente",
    },
    "advocacia": {
        "asset": "advocacia.jpg",
        "palette": {
            "ivory": "#F9F8F6",
            "surface": "#FFFFFF",
            "blush": "#EFECE6",
            "espresso": "#1B222C",
            "bronze": "#8C6D3F",
            "bronze_soft": "#DFD4C0",
            "muted": "#59606B",
            "border": "#E2DED5",
            "wrap_bg": "#151921",
        },
        "kicker": "Assessoria Jurídica Estratégica & Atendimento Ágil",
        "headline_a": "Defesa técnica com ",
        "headline_em": "clareza jurídica",
        "headline_b": " e triagem imediata no WhatsApp.",
        "sub": "Atendimento direto com especialistas, explicação transparente de cada etapa do processo e agendamento de consulta sem burocracia.",
        "cta_main": "Agendar Consulta Jurídica",
        "cta_sec": "Áreas de Atuação",
        "unit_label": "Atendimento presencial na região e online em todo MG",
        "services": [
            ("Consultivo & Contratos", "Resposta rápida", "Direito Civil & Contratos", "Elaboração e revisão de contratos, indenizações e proteção patrimonial."),
            ("Família & Sucessões", "Sigilo total", "Direito de Família & Inventário", "Divórcios, pensão, guarda, inventários judiciais e extrajudiciais."),
            ("Empresarial & PJ", "Sob medida", "Assessoria para Empresas", "Prevenção trabalhista, cobranças, contratos comerciais e compliance."),
            ("Trabalhista", "Análise prévia", "Direito do Trabalho", "Atuação técnica em verbas rescisórias, acordos e defesa empresarial."),
            ("Previdenciário", "Planejamento", "Aposentadorias & Benefícios", "Revisões, auxílio e requerimentos administrativos ou judiciais no INSS."),
            ("Consumidor & Bancário", "Ágil", "Direito do Consumidor", "Defesa contra cobranças indevidas, negativas de plano e contratos bancários."),
        ],
        "triage_items": ["Civil / Contratos", "Família / Inventário", "Trabalhista / Empresas", "Previdenciário / INSS"],
        "triage_role": "triagem jurídica",
        "audience": "cliente",
    },
    "imobiliaria": {
        "asset": "imobiliaria.jpg",
        "palette": {
            "ivory": "#F8F9F7",
            "surface": "#FFFFFF",
            "blush": "#EAF0EA",
            "espresso": "#1A2E25",
            "bronze": "#2E6F52",
            "bronze_soft": "#C3DACB",
            "muted": "#51665C",
            "border": "#D8E2DB",
            "wrap_bg": "#13211A",
        },
        "kicker": "Consultoria Imobiliária & Curadoria Local",
        "headline_a": "Imóveis selecionados com ",
        "headline_em": "atendimento ágil",
        "headline_b": " direto pelo WhatsApp.",
        "sub": "Compra, venda, locação e financiamento com acompanhamento completo do primeiro contato à assinatura da escritura.",
        "cta_main": "Falar com Corretor Agora",
        "cta_sec": "Ver Modalidades",
        "unit_label": "Curadoria de imóveis no Vetor Norte e região",
        "services": [
            ("Compra Residencial", "Casas & Lotes", "Imóveis Selecionados", "Casas em condomínio, lotes e apartamentos alinhados ao perfil da sua família."),
            ("Locação Segura", "Análise rápida", "Gestão de Aluguel", "Visitas agendadas com rapidez, contrato claro e acompanhamento da vistoria."),
            ("Financiamento", "Simulação ágil", "Apoio Bancário Completo", "Orientação para documentação, FGTS e comparação entre bancos parceiros."),
            ("Venda de Imóveis", "Divulgação ativa", "Captação & Avaliação", "Fotos profissionais, posicionamento no Google e qualificação real de compradores."),
            ("Lançamentos", "Oportunidades", "Condomínios do Vetor Norte", "Condições exclusivas de lançamento em Lagoa Santa, Vespasiano e Confins."),
            ("Regularização", "Documentação", "Suporte Cartorário", "Conferência de certidões, matrícula e segurança jurídica na negociação."),
        ],
        "triage_items": ["Comprar Casa / Lote", "Alugar Imóvel", "Vender meu Imóvel", "Simular Financiamento"],
        "triage_role": "atendimento imobiliário",
        "audience": "cliente",
    },
    "veterinaria": {
        "asset": "veterinaria.jpg",
        "palette": {
            "ivory": "#F8FAF7",
            "surface": "#FFFFFF",
            "blush": "#EBF2EB",
            "espresso": "#183024",
            "bronze": "#2D6A4F",
            "bronze_soft": "#C2DBC9",
            "muted": "#4F6659",
            "border": "#D8E5DB",
            "wrap_bg": "#122119",
        },
        "kicker": "Medicina Veterinária & Cuidado Completo",
        "headline_a": "Cuidado veterinário com ",
        "headline_em": "acolhimento e agilidade",
        "headline_b": " no WhatsApp.",
        "sub": "Consultas, vacinas, exames, cirurgias e pré-agendamento rápido para tutores que buscam confiança e resposta imediata.",
        "cta_main": "Agendar Consulta Vet",
        "cta_sec": "Ver Serviços",
        "unit_label": "Atendimento veterinário dedicado e hora marcada",
        "services": [
            ("Clínica Médica", "~40 min", "Consultas & Check-up", "Avaliação clínica completa para cães e gatos com acompanhamento próximo."),
            ("Imunização", "Rápido", "Vacinas Importadas", "Protocolo vacinal atualizado com lembretes e carteira acompanhada."),
            ("Centro Cirúrgico", "Seguro", "Cirurgias & Castração", "Procedimentos programados com monitoramento e suporte pós-operatório."),
            ("Diagnóstico", "Pronto na clínica", "Exames Laboratoriais", "Coleta prática para resultados ágeis e direcionamento de tratamento."),
            ("Bem-Estar Pet", "Hora marcada", "Banho & Tosa Terapêutica", "Cuidados dermatológicos e higiene tranquila sem estresse para o pet."),
            ("Urgência Diurna", "Triagem ágil", "Pronto Atendimento", "Priorização imediata no WhatsApp para casos que exigem avaliação no dia."),
        ],
        "triage_items": ["Consulta / Avaliação", "Vacinas", "Exames / Cirurgia", "Banho & Tosa"],
        "triage_role": "recepção veterinária",
        "audience": "tutor",
    },
    "contabilidade": {
        "asset": "contabilidade.jpg",
        "palette": {
            "ivory": "#F7F8FA",
            "surface": "#FFFFFF",
            "blush": "#EAEFF4",
            "espresso": "#162235",
            "bronze": "#1E5B70",
            "bronze_soft": "#C5D7E0",
            "muted": "#4D5E70",
            "border": "#D7E0E8",
            "wrap_bg": "#101926",
        },
        "kicker": "Contabilidade Consultiva & Gestão Empresarial",
        "headline_a": "Contabilidade estratégica para ",
        "headline_em": "reduzir impostos",
        "headline_b": " com atendimento direto.",
        "sub": "Abertura de CNPJ, migração sem burocracia, BPO financeiro e suporte fiscal próximo para empresas da região.",
        "cta_main": "Falar com Contador Agora",
        "cta_sec": "Soluções Contábeis",
        "unit_label": "Atendimento próximo para ME, EPP e profissionais liberais",
        "services": [
            ("Empresas Novas", "Ágil", "Abertura de CNPJ", "Escolha do melhor regime tributário, contrato social e alvará sem dor de cabeça."),
            ("Economia Fiscal", "Estratégico", "Planejamento Tributário", "Análise entre Simples Nacional e Lucro Presumido para pagar o menor imposto legal."),
            ("Rotina Mensal", "Digital", "Contabilidade & Fiscal", "Guias em dia, balancetes claros e conformidade completa com o Fisco."),
            ("Equipe & RH", "Completo", "Folha & eSocial", "Admissões, férias, pró-labore e obrigações trabalhistas organizadas."),
            ("Financeiro", "Sob medida", "BPO Financeiro", "Conciliação bancária, fluxo de caixa e relatórios mensais para decisão."),
            ("Pessoa Física", "Consultivo", "Imposto de Renda & Ganho", "Declaração anual, carnê-leão e regularização patrimonial com segurança."),
        ],
        "triage_items": ["Abrir Empresa / CNPJ", "Trocar de Contador", "Impostos / Simples", "Folha / BPO"],
        "triage_role": "equipe contábil",
        "audience": "empresário",
    },
    "fisioterapia": {
        "asset": "fisioterapia.jpg",
        "palette": {
            "ivory": "#FAF8F5",
            "surface": "#FFFFFF",
            "blush": "#EEF2EC",
            "espresso": "#223026",
            "bronze": "#557153",
            "bronze_soft": "#CEDAC8",
            "muted": "#58685A",
            "border": "#DCE4D8",
            "wrap_bg": "#162019",
        },
        "kicker": "Fisioterapia Especializada & Pilates Clínico",
        "headline_a": "Movimento sem dor, ",
        "headline_em": "reabilitação guiada",
        "headline_b": " e agendamento em 1 minuto.",
        "sub": "Atendimento individualizado com foco em coluna, articulações, pilates terapêutico e recuperação funcional segura.",
        "cta_main": "Agendar Avaliação Física",
        "cta_sec": "Ver Modalidades",
        "unit_label": "Sessões acompanhadas com turmas reduzidas",
        "services": [
            ("Pilates Clínico", "Turmas reduzidas", "Aparelhos & Solo", "Fortalecimento do core, flexibilidade e postura com acompanhamento profissional."),
            ("Ortopedia", "~50 min", "Fisioterapia Ortopédica", "Reabilitação de coluna, ombro, joelho e pós-operatório baseado em evidências."),
            ("Alívio de Dor", "Sessão focada", "Terapia Manual & Dor", "Liberação miofascial, mobilização articular e controle rápido de crises."),
            ("Postura", "Individual", "RPG & Reeducação Postural", "Correção de assimetrias e prevenção de lesões causadas por rotina e trabalho."),
            ("Saúde Integrada", "Sob medida", "Pilates Gestantes & Sênior", "Adaptação segura de carga e mobilidade para cada fase da vida."),
            ("Preventivo", "Contínuo", "Condicionamento Funcional", "Treino terapêutico para manter autonomia, equilíbrio e qualidade de vida."),
        ],
        "triage_items": ["Aula Experimental Pilates", "Fisioterapia / Dor", "Pós-Operatório / Ortopedia", "Avaliação Postural"],
        "triage_role": "recepção do estúdio",
        "audience": "aluno",
    },
    "arquitetura": {
        "asset": "arquitetura.jpg",
        "palette": {
            "ivory": "#FAF8F5",
            "surface": "#FFFFFF",
            "blush": "#EFECE6",
            "espresso": "#1F1D1A",
            "bronze": "#8A6F4E",
            "bronze_soft": "#DDD3C5",
            "muted": "#666057",
            "border": "#E4DFD7",
            "wrap_bg": "#181614",
        },
        "kicker": "Arquitetura, Interiores & Projetos Executivos",
        "headline_a": "Projetos sob medida com ",
        "headline_em": "identidade arquitetônica",
        "headline_b": " e briefing ágil no WhatsApp.",
        "sub": "Residências de alto padrão, reformas, projetos comerciais, laudos e compatibilização executiva no Vetor Norte.",
        "cta_main": "Solicitar Orçamento",
        "cta_sec": "Ver Serviços",
        "unit_label": "Atendimento para condomínios e obras da região",
        "services": [
            ("Residencial", "Alto padrão", "Projeto Arquitetônico", "Conceito, aprovação em condomínio/prefeitura e detalhamento completo."),
            ("Interiores", "Sob medida", "Design de Interiores", "Marcenaria, iluminação, revestimentos e curadoria completa de ambientes."),
            ("Engenharia", "Executivo", "Projetos & Laudos Técnicos", "Estrutural, compatibilização BIM, vistorias e regularização técnica."),
            ("Comercial", "Funcional", "Arquitetura Corporativa", "Clínicas, lojas e escritórios planejados para conversão e conforto."),
            ("Acompanhamento", "Obra segura", "Gestão & Visitas Técnicas", "Alinhamento entre projeto e execução para evitar retrabalhos e atrasos."),
            ("Consultoria", "Direto ao ponto", "Estudo de Viabilidade", "Análise prévia de terreno, potencial construtivo e orçamento estimado."),
        ],
        "triage_items": ["Projeto Residencial", "Design de Interiores", "Engenharia / Laudo", "Reforma Comercial"],
        "triage_role": "equipe de projetos",
        "audience": "cliente",
    },
    "saude_mente": {
        "asset": "saude_mente.jpg",
        "palette": {
            "ivory": "#FAF8F6",
            "surface": "#FFFFFF",
            "blush": "#EEF2EF",
            "espresso": "#23302A",
            "bronze": "#4F7563",
            "bronze_soft": "#C9DDD2",
            "muted": "#586B61",
            "border": "#DCE5DF",
            "wrap_bg": "#17201C",
        },
        "kicker": "Saúde Clínica, Psicologia & Bem-Estar",
        "headline_a": "Acolhimento clínico com ",
        "headline_em": "escuta ética",
        "headline_b": " e agendamento discreto no WhatsApp.",
        "sub": "Consultas presenciais na região e online com privacidade, horários organizados e confirmação rápida.",
        "cta_main": "Agendar Consulta",
        "cta_sec": "Áreas de Atendimento",
        "unit_label": "Atendimento presencial e online com sigilo",
        "services": [
            ("Atendimento Clínico", "~50 min", "Psicoterapia Individual", "Acompanhamento estruturado para ansiedade, estresse, rotina e autoconhecimento."),
            ("Abordagem TCC", "Evidências", "Terapia Cognitivo-Comportamental", "Estratégias práticas para metas emocionais e mudanças sustentáveis."),
            ("Infantojuvenil", "Dedicado", "Psicopedagogia & Desenvolvimento", "Avaliação, orientação escolar e suporte próximo à família."),
            ("Medicina Clínica", "Hora marcada", "Consultas Médicas", "Avaliação integral com acompanhamento preventivo contínuo."),
            ("Formato Online", "Sem deslocamento", "Teleatendimento Seguro", "Sessões com conforto e pontualidade por vídeo."),
            ("Orientação", "Agendamento ágil", "Primeira Entrevista", "Triagem inicial clara para alinhar horários e disponibilidade."),
        ],
        "triage_items": ["Consulta Presencial", "Atendimento Online", "Infantojuvenil / Avaliação", "Dúvidas de Horário"],
        "triage_role": "recepção clínica",
        "audience": "paciente",
    },
    "automotivo": {
        "asset": "automotivo.jpg",
        "palette": {
            "ivory": "#F7F8FA",
            "surface": "#FFFFFF",
            "blush": "#EAECEF",
            "espresso": "#181C24",
            "bronze": "#B45309",
            "bronze_soft": "#E5D3B3",
            "muted": "#525866",
            "border": "#D8DCE3",
            "wrap_bg": "#11141A",
        },
        "kicker": "Centro Automotivo & Manutenção Especializada",
        "headline_a": "Mecânica de confiança com ",
        "headline_em": "orçamento ágil",
        "headline_b": " e agendamento no WhatsApp.",
        "sub": "Revisão preventiva, alinhamento 3D, freios, suspensão, diagnóstico eletrônico e atendimento direto sem espera.",
        "cta_main": "Pedir Orçamento no WhatsApp",
        "cta_sec": "Serviços Automotivos",
        "unit_label": "Atendimento transparente com garantia de serviço",
        "services": [
            ("Preventiva", "Rápido", "Revisão & Troca de Óleo", "Filtros, fluidos e check-list completo para rodar com tranquilidade."),
            ("Geometria", "Precisão", "Alinhamento 3D & Balanceamento", "Mais estabilidade, economia de pneus e segurança na estrada."),
            ("Segurança", "Inspeção completa", "Freios, Suspensão & Direção", "Diagnóstico claro antes da troca de peças com aprovação prévia."),
            ("Eletrônica", "Scanner atual", "Injeção & Diagnóstico", "Leitura precisa de falhas eletrônicas e otimização de consumo."),
            ("Funilaria & Reboque", "Suporte", "Lanternagem, Pintura & Guincho", "Acabamento de fábrica e atendimento rápido para imprevistos."),
            ("Pré-Viagem", "Checklist", "Laudo & Inspeção Rápida", "Conferência ágil antes de pegar estrada em família."),
        ],
        "triage_items": ["Revisão / Troca de Óleo", "Suspensão / Freios / 3D", "Diagnóstico / Motor", "Funilaria / Guincho"],
        "triage_role": "consultor da oficina",
        "audience": "cliente",
    },
    "energia_solar": {
        "asset": "energia_solar.jpg",
        "palette": {
            "ivory": "#F7FAF8",
            "surface": "#FFFFFF",
            "blush": "#ECF5F0",
            "espresso": "#0F241C",
            "bronze": "#047857",
            "bronze_soft": "#B7DEC9",
            "muted": "#4B6358",
            "border": "#D1E4DA",
            "wrap_bg": "#0B1913",
        },
        "kicker": "Engenharia Fotovoltaica & Economia Real",
        "headline_a": "Reduza sua conta de luz com ",
        "headline_em": "projeto solar",
        "headline_b": " e orçamento rápido no WhatsApp.",
        "sub": "Dimensionamento sob medida para residências, comércios e empresas, homologação completa na concessionária e garantia de performance.",
        "cta_main": "Simular Economia no WhatsApp",
        "cta_sec": "Ver Soluções Solares",
        "unit_label": "Projeto, homologação e instalação chave na mão",
        "services": [
            ("Residencial", "Até 95% econ.", "Sistema Solar Residencial", "Projeto estético para casas e condomínios com retorno rápido."),
            ("Empresarial & Rural", "Alta potência", "Usinas Comerciais e Rurais", "Redução drástica de custos fixos em empresas, galpões e fazendas."),
            ("Regulatório", "Cemig / ANEEL", "Homologação & Vistorias", "Cuidamos de toda a documentação técnica e liberação da distribuidora."),
            ("Engenharia", "Sob medida", "Dimensionamento & Laudos", "Cálculo exato de geração considerando telhado, sombreamento e consumo."),
            ("Pós-Venda", "Preventiva", "Manutenção & Limpeza Técnica", "Inspeção elétrica, limpeza segura de módulos e checagem de inversor."),
            ("Monitoramento", "App 24h", "Acompanhamento em Tempo Real", "Acompanhe geração diária e economia mensal direto pelo celular."),
        ],
        "triage_items": ["Solar Residencial", "Solar Comercial / Empresa", "Homologação / Projeto", "Manutenção / Limpeza"],
        "triage_role": "consultor de energia",
        "audience": "cliente",
    },
    "clinica_medica": {
        "asset": "clinica_medica.jpg",
        "palette": {
            "ivory": "#F8FAFB",
            "surface": "#FFFFFF",
            "blush": "#EDF4F7",
            "espresso": "#10212B",
            "bronze": "#0F6B8C",
            "bronze_soft": "#BDD8E2",
            "muted": "#4C626E",
            "border": "#D7E4EA",
            "wrap_bg": "#0D1A22",
        },
        "kicker": "Medicina Especializada & Exames Diagnósticos",
        "headline_a": "Atendimento médico preciso com ",
        "headline_em": "agendamento ágil",
        "headline_b": " direto no WhatsApp.",
        "sub": "Consultas especializadas, exames com equipamentos modernos, laudos claros e marcação rápida sem filas de espera.",
        "cta_main": "Agendar Consulta ou Exame",
        "cta_sec": "Especialidades e Exames",
        "unit_label": "Corpo clínico especializado e estrutura completa",
        "services": [
            ("Consultas", "Hora marcada", "Atendimento Especializado", "Avaliação clínica detalhada com foco em diagnóstico ágil e seguro."),
            ("Diagnóstico", "Precisão", "Exames & Procedimentos", "Tecnologia atualizada com preparo orientado de forma simples no WhatsApp."),
            ("Prevenção", "Check-up", "Acompanhamento Preventivo", "Rastreamento periódico personalizado para cuidar da saúde antes dos sintomas."),
            ("Resultados", "Agilidade", "Laudos & Retorno Organizado", "Entrega ágil de resultados e retorno estruturado com o especialista."),
            ("Particular", "Sem espera", "Agenda Particular Flexível", "Horários dedicados na manhã e tarde sem burocracia para marcar."),
            ("Convênios", "Orientação", "Pré-Triagem de Convênios", "Confirmação rápida de cobertura e guias já antes da consulta."),
        ],
        "triage_items": ["Consulta Médica", "Exames / Procedimentos", "Check-up / Retorno", "Dúvidas de Convênio"],
        "triage_role": "recepção da clínica",
        "audience": "paciente",
    },
}

NICHE_CONFIGS_ALIASES = {}


def slugify_company(name: str) -> str:
    """Create a stable ASCII filesystem slug from a business name."""
    cleaned = lead_auditor.clean_business_name(name)
    nfkd = unicodedata.normalize("NFKD", cleaned)
    ascii_txt = "".join(c for c in nfkd if not unicodedata.combining(c))
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", ascii_txt).strip("_").lower()
    return slug[:42] or "empresa"


def detect_niche_key(niche: str, name: str = "") -> str:
    txt = f"{niche} {name}".lower()
    if "solar" in txt or "fotovolt" in txt or "energia" in txt:
        return "energia_solar"
    if "médic" in txt or "medic" in txt or "gastro" in txt or "endoscop" in txt or "oftalm" in txt or "cardio" in txt or "ortoped" in txt or "visual" in txt:
        return "clinica_medica"
    if "arquitet" in txt or "engenh" in txt or "constru" in txt:
        return "arquitetura"
    if "fisioter" in txt or "pilates" in txt:
        return "fisioterapia"
    if "psic" in txt or "nutri" in txt or "terapeut" in txt or "terapia" in txt or "fono" in txt or "neuro" in txt:
        return "saude_mente"
    if "auto" in txt or "mecân" in txt or "mecan" in txt or "oficina" in txt or "lantern" in txt:
        return "automotivo"
    if "veterin" in txt or "pet " in txt or "petshop" in txt:
        return "veterinaria"
    if "contab" in txt:
        return "contabilidade"
    if "estét" in txt or "estet" in txt or "beleza" in txt or "salão" in txt or "salao" in txt or "cílios" in txt or "cilios" in txt:
        return "estetica"
    if "advog" in txt or "advocac" in txt or "escritório" in txt or "escritorio" in txt:
        return "advocacia"
    if "imob" in txt or "imóv" in txt:
        return "imobiliaria"
    return "odontologia"


def format_br_phone(wa_digits: str) -> str:
    d = re.sub(r"\D+", "", wa_digits or "")
    if d.startswith("55") and len(d) >= 12:
        d = d[2:]
    if len(d) == 11:
        return f"({d[:2]}) {d[2:7]}-{d[7:]}"
    if len(d) == 10:
        return f"({d[:2]}) {d[2:6]}-{d[6:]}"
    return wa_digits or "(31) 99999-9999"


def generate_company_mockup(lead: dict[str, Any], out_root: Path = ESBOCOS_DIR) -> Path:
    """Generate rich personalized index.html + copy hero asset for a B2B lead."""
    raw_name = lead.get("name", "Empresa Local")
    display_name = lead_auditor.clean_business_name(raw_name)
    short_brand = display_name if len(display_name) <= 28 else display_name.split(" - ")[0].split("|")[0].strip()[:30]
    slug = slugify_company(raw_name)
    slug_dir = out_root / slug
    slug_dir.mkdir(parents=True, exist_ok=True)

    niche_key = detect_niche_key(lead.get("niche", ""), raw_name)
    cfg = NICHE_CONFIGS[niche_key]
    pal = cfg["palette"]

    src_img = ASSETS_DIR / cfg["asset"]
    dst_img = slug_dir / "hero.jpg"
    if src_img.exists():
        shutil.copy2(src_img, dst_img)

    city = (lead.get("city") or "Vetor Norte - MG").replace(" - MG", "/MG")
    city_short = city.split("/")[0]
    rating = lead.get("rating") or "5.0"
    reviews = lead.get("reviews_count") or "25"
    wa_digits, _ = lead_auditor.normalize_br_whatsapp(lead.get("whatsapp") or lead.get("phone") or "")
    phone_fmt = format_br_phone(wa_digits)
    initials = "".join(w[0] for w in display_name.split()[:2] if w and w[0].isalnum()).upper() or "PB"
    domain_hint = slug.replace("_", "")[:24] + ".com.br"
    site_ref = (lead.get("website") or "").strip()
    channel_tag = f"Instagram / {site_ref.split('/')[-1]}" if "instagram.com" in site_ref.lower() and site_ref.split("/")[-1] else city

    cards_html = "\n".join(
        f"""        <div class="proto-card">
          <div>
            <div class="proto-top"><span class="proto-tag">{html.escape(tag)}</span><span class="proto-time">{html.escape(dur)}</span></div>
            <h3 style="margin-top:12px;">{html.escape(title)}</h3>
            <p>{html.escape(desc)}</p>
          </div>
          <a class="proto-link" href="#triagem" data-topic="{html.escape(title)}">Simular atendimento →</a>
        </div>"""
        for tag, dur, title, desc in cfg["services"]
    )

    chips_proc_html = "\n".join(
        f'          <button type="button" class="chip{" active" if i == 0 else ""}" data-val="{html.escape(item)}">{html.escape(item)}</button>'
        for i, item in enumerate(cfg["triage_items"])
    )

    first_proc = cfg["triage_items"][0]
    escaped_name = html.escape(display_name)
    escaped_short = html.escape(short_brand)
    sample_person = "Mariana Costa"

    page_html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{escaped_name} | {html.escape(city)}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;0,700;1,600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    :root {{
      --ivory: {pal["ivory"]};
      --surface: {pal["surface"]};
      --blush: {pal["blush"]};
      --espresso: {pal["espresso"]};
      --bronze: {pal["bronze"]};
      --bronze-soft: {pal["bronze_soft"]};
      --muted: {pal["muted"]};
      --border: {pal["border"]};
      --wa: #15803D;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
      background: var(--ivory);
      color: var(--espresso);
      line-height: 1.6;
      -webkit-font-smoothing: antialiased;
    }}
    h1, h2, .serif {{ font-family: 'Cormorant Garamond', Georgia, serif; letter-spacing: -0.015em; }}
    .container {{ max-width: 1180px; margin: 0 auto; padding: 0 28px; }}
    .top-bar {{ background: var(--espresso); color: var(--blush); font-size: 12px; font-weight: 500; text-align: center; padding: 8px 16px; }}
    header {{ background: rgba(255,255,255,0.88); border-bottom: 1px solid var(--border); }}
    .nav {{ display: flex; align-items: center; justify-content: space-between; min-height: 78px; padding: 12px 0; gap: 16px; }}
    .brand {{ display: flex; align-items: center; gap: 13px; }}
    .brand-seal {{
      width: 44px; height: 44px; flex-shrink: 0; border-radius: 50%;
      background: linear-gradient(135deg, var(--espresso), var(--bronze));
      color: #fff; display: grid; place-items: center;
      font-family: 'Cormorant Garamond', serif; font-size: 20px; font-weight: 700;
    }}
    .brand-title {{ font-family: 'Cormorant Garamond', serif; font-size: 22px; font-weight: 700; line-height: 1.05; color: var(--espresso); }}
    .brand-sub {{ font-size: 11.5px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.05em; margin-top: 2px; }}
    .nav-links {{ display: flex; gap: 26px; font-size: 13.5px; font-weight: 500; color: var(--muted); }}
    .nav-links a {{ color: inherit; text-decoration: none; }}
    .btn {{
      display: inline-flex; align-items: center; justify-content: center; gap: 8px;
      padding: 13px 22px; border-radius: 999px; font-size: 13.5px; font-weight: 600;
      text-decoration: none; cursor: pointer; border: none; white-space: nowrap;
    }}
    .btn-wa {{ background: var(--wa); color: #fff; box-shadow: 0 10px 24px rgba(21, 128, 61, 0.22); }}
    .btn-ghost {{ background: transparent; color: var(--espresso); border: 1px solid var(--bronze-soft); }}
    .hero {{ padding: 50px 0 58px; }}
    .hero-grid {{ display: grid; grid-template-columns: 1.06fr 0.94fr; gap: 44px; align-items: center; }}
    .kicker {{
      display: inline-flex; align-items: center; gap: 8px; padding: 6px 14px; border-radius: 999px;
      background: var(--blush); border: 1px solid var(--bronze-soft); color: var(--bronze);
      font-size: 12px; font-weight: 600; margin-bottom: 18px;
    }}
    .hero h1 {{ font-size: clamp(34px, 4.4vw, 52px); line-height: 1.06; color: var(--espresso); margin-bottom: 18px; font-weight: 700; }}
    .hero h1 em {{ color: var(--bronze); font-style: italic; font-weight: 600; }}
    .hero-lead {{ font-size: 16px; color: var(--muted); max-width: 520px; margin-bottom: 26px; }}
    .hero-cta {{ display: flex; flex-wrap: wrap; gap: 12px; margin-bottom: 28px; }}
    .metrics-row {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; padding-top: 22px; border-top: 1px solid var(--border); }}
    .metric strong {{ display: block; font-size: 17px; color: var(--espresso); }}
    .metric span {{ font-size: 12px; color: var(--muted); }}
    .stars {{ color: #D97706; }}
    .hero-photo-frame {{ border-radius: 28px; overflow: hidden; border: 1px solid var(--bronze-soft); box-shadow: 0 28px 60px rgba(0, 0, 0, 0.14); }}
    .hero-photo-frame img {{ width: 100%; height: 400px; object-fit: cover; display: block; }}
    .floating-doctor-card {{
      margin: -40px 20px 0; position: relative; z-index: 2; background: rgba(255,255,255,0.96);
      border: 1px solid var(--border); border-radius: 18px; padding: 15px 18px;
      display: flex; justify-content: space-between; align-items: center; gap: 14px;
      box-shadow: 0 14px 32px rgba(0, 0, 0, 0.08);
    }}
    .floating-doctor-card strong {{ font-size: 14.5px; color: var(--espresso); display: block; }}
    .floating-doctor-card span {{ font-size: 12px; color: var(--muted); }}
    .rating-pill {{ background: #FEF3C7; color: #92400E; font-weight: 700; font-size: 12px; padding: 6px 12px; border-radius: 999px; white-space: nowrap; }}
    .pillars {{ background: var(--blush); border-top: 1px solid var(--border); border-bottom: 1px solid var(--border); padding: 26px 0; }}
    .pillars-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px; }}
    .pillar {{ display: flex; gap: 14px; align-items: flex-start; }}
    .pillar-num {{ font-family: 'Cormorant Garamond', serif; font-size: 26px; font-weight: 700; color: var(--bronze); line-height: 1; }}
    .pillar h4 {{ font-size: 14.5px; color: var(--espresso); margin-bottom: 3px; }}
    .pillar p {{ font-size: 13px; color: var(--muted); }}
    .section {{ padding: 60px 0; }}
    .sec-header {{ display: flex; justify-content: space-between; align-items: flex-end; gap: 24px; margin-bottom: 32px; }}
    .sec-eyebrow {{ text-transform: uppercase; letter-spacing: 0.12em; font-size: 11.5px; font-weight: 700; color: var(--bronze); margin-bottom: 6px; }}
    .sec-header h2 {{ font-size: 36px; line-height: 1.08; color: var(--espresso); }}
    .sec-header p {{ max-width: 440px; font-size: 14.5px; color: var(--muted); }}
    .protocols-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; }}
    .proto-card {{ background: var(--surface); border: 1px solid var(--border); border-radius: 20px; padding: 24px; display: flex; flex-direction: column; justify-content: space-between; gap: 14px; }}
    .proto-top {{ display: flex; justify-content: space-between; align-items: center; }}
    .proto-tag {{ font-size: 11px; font-weight: 600; padding: 4px 10px; border-radius: 999px; background: var(--blush); color: var(--bronze); }}
    .proto-time {{ font-size: 11.5px; color: var(--muted); font-weight: 500; }}
    .proto-card h3 {{ font-family: 'Cormorant Garamond', serif; font-size: 23px; line-height: 1.12; color: var(--espresso); }}
    .proto-card p {{ font-size: 13.5px; color: var(--muted); }}
    .proto-link {{ font-size: 12.5px; font-weight: 600; color: var(--bronze); text-decoration: none; padding-top: 8px; border-top: 1px solid var(--border); }}
    .triage-section {{ background: var(--blush); border-top: 1px solid var(--border); border-bottom: 1px solid var(--border); padding: 60px 0; }}
    .triage-layout {{ display: grid; grid-template-columns: 1.05fr 0.95fr; gap: 34px; align-items: center; }}
    .triage-form-box {{ background: var(--surface); border: 1px solid var(--border); border-radius: 24px; padding: 28px; box-shadow: 0 22px 44px rgba(0, 0, 0, 0.08); }}
    .triage-form-box h3 {{ font-family: 'Cormorant Garamond', serif; font-size: 28px; margin-bottom: 4px; }}
    .label {{ display: block; font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; color: var(--muted); margin: 16px 0 8px; }}
    .chips {{ display: flex; flex-wrap: wrap; gap: 8px; }}
    .chip {{ padding: 8px 13px; border-radius: 999px; border: 1px solid var(--border); background: var(--ivory); color: var(--espresso); font-size: 12.5px; font-weight: 500; cursor: pointer; }}
    .chip.active {{ background: var(--espresso); color: #fff; border-color: var(--espresso); }}
    .input-box {{ width: 100%; padding: 12px 14px; border-radius: 12px; border: 1px solid var(--border); font-family: inherit; font-size: 14px; margin-bottom: 16px; }}
    .wa-sim {{ background: #EFEAE2; border-radius: 24px; overflow: hidden; border: 1px solid #D5CEC3; box-shadow: 0 24px 48px rgba(0, 0, 0, 0.12); }}
    .wa-sim-head {{ background: #075E54; color: #fff; padding: 14px 18px; display: flex; align-items: center; justify-content: space-between; }}
    .wa-sim-head strong {{ display: block; font-size: 14.5px; }}
    .wa-sim-head span {{ font-size: 11.5px; color: #D1FAE5; }}
    .wa-sim-body {{ padding: 20px; display: grid; gap: 12px; }}
    .bubble-out {{ background: #D9FDD3; color: #111827; padding: 12px 14px; border-radius: 14px 4px 14px 14px; font-size: 13px; max-width: 90%; justify-self: end; }}
    .bubble-in {{ background: #fff; color: #111827; padding: 12px 14px; border-radius: 4px 14px 14px 14px; font-size: 13px; max-width: 90%; justify-self: start; }}
    .bubble-meta {{ font-size: 10.5px; color: #6B7280; text-align: right; margin-top: 4px; }}
    .footer-card {{ background: var(--espresso); color: #fff; border-radius: 28px; padding: 38px; display: grid; grid-template-columns: 1.2fr 0.8fr; gap: 32px; align-items: center; }}
    .footer-card h2 {{ font-size: 34px; line-height: 1.08; margin-bottom: 12px; }}
    .footer-meta {{ display: grid; gap: 10px; font-size: 14px; color: var(--bronze-soft); margin-top: 16px; }}
    .faq-box {{ background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.14); border-radius: 20px; padding: 24px; }}
    .faq-item {{ padding: 10px 0; border-bottom: 1px solid rgba(255,255,255,0.12); }}
    .faq-item:last-child {{ border-bottom: none; padding-bottom: 0; }}
    .faq-item strong {{ display: block; font-size: 13.5px; margin-bottom: 2px; }}
    .faq-item span {{ font-size: 12.5px; color: #CBD5E1; }}
    @media (max-width: 900px) {{
      .top-bar {{ display: none; }}
      .hero-grid, .pillars-grid, .protocols-grid, .triage-layout, .footer-card {{ grid-template-columns: 1fr; }}
      .nav {{ min-height: 54px; padding: 8px 0; }}
      .brand {{ gap: 9px; min-width: 0; }}
      .brand-seal {{ width: 34px; height: 34px; font-size: 16px; }}
      .nav-links, .brand-sub {{ display: none; }}
      .brand-title {{ font-size: 17px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 195px; }}
      .nav .btn {{ padding: 8px 13px; font-size: 11.5px; }}
      .hero {{ padding: 14px 0 18px; }}
      .hero-grid {{ gap: 16px; }}
      .kicker {{ font-size: 10.5px; padding: 4px 10px; margin-bottom: 8px; }}
      .hero h1 {{ font-size: 27px; line-height: 1.07; margin-bottom: 8px; }}
      .hero-lead {{ font-size: 13px; line-height: 1.4; margin-bottom: 12px; }}
      .hero-cta {{ gap: 8px; margin-bottom: 12px; }}
      .hero-cta .btn {{ padding: 10px 15px; font-size: 12.5px; }}
      .metrics-row {{ grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; padding-top: 10px; }}
      .metric strong {{ font-size: 12.5px; line-height: 1.15; }}
      .metric span {{ font-size: 10px; line-height: 1.25; display: block; }}
      .hero-photo-frame {{ border-radius: 18px; }}
      .hero-photo-frame img {{ height: 175px; }}
      .floating-doctor-card {{ margin: -24px 10px 0; padding: 9px 12px; border-radius: 14px; flex-direction: row; align-items: center; }}
      .floating-doctor-card strong {{ font-size: 12.5px; }}
      .floating-doctor-card span {{ font-size: 10.5px; }}
      .rating-pill {{ font-size: 11px; padding: 4px 9px; }}
      .triage-section {{ padding: 14px 0 95px; }}
      .triage-layout {{ gap: 12px; }}
      .triage-form-box {{ padding: 14px 15px; border-radius: 18px; }}
      .triage-form-box h3 {{ font-size: 20px; margin-bottom: 2px; }}
      .triage-sub {{ display: none; }}
      .label {{ margin: 8px 0 5px; font-size: 10px; }}
      .chips {{ gap: 6px; }}
      .chip {{ padding: 5px 10px; font-size: 11px; }}
      .input-box {{ padding: 8px 10px; font-size: 12.5px; margin-bottom: 10px; }}
      .triage-form-box .btn-wa {{ padding: 9px 14px; font-size: 12px; }}
      .wa-sim {{ border-radius: 18px; }}
      .wa-sim-head {{ padding: 9px 13px; }}
      .wa-sim-head strong {{ font-size: 13px; }}
      .wa-sim-body {{ padding: 11px 12px; gap: 8px; }}
      .bubble-out, .bubble-in {{ padding: 9px 11px; font-size: 11.5px; line-height: 1.38; max-width: 94%; }}
      .footer-card {{ padding: 22px; }}
    }}
  </style>
</head>
<body>
  <div class="top-bar">{escaped_name} · {html.escape(city)} · Atendimento via WhatsApp {html.escape(phone_fmt)}</div>
  <header>
    <div class="container nav">
      <div class="brand">
        <div class="brand-seal">{initials}</div>
        <div>
          <div class="brand-title">{escaped_short}</div>
          <div class="brand-sub">{html.escape(cfg["kicker"])} · {html.escape(city_short)}</div>
        </div>
      </div>
      <nav class="nav-links">
        <a href="#protocolos">Serviços</a>
        <a href="#triagem">Triagem Rápida</a>
        <a href="#localizacao">Unidade</a>
      </nav>
      <a class="btn btn-wa" href="https://wa.me/{wa_digits}" target="_blank">Falar no WhatsApp</a>
    </div>
  </header>

  <section class="hero">
    <div class="container hero-grid">
      <div>
        <div class="kicker">✦ {html.escape(cfg["kicker"])} · {html.escape(city)}</div>
        <h1>{cfg["headline_a"]}<em>{cfg["headline_em"]}</em>{cfg["headline_b"]}</h1>
        <p class="hero-lead">{html.escape(cfg["sub"])}</p>
        <div class="hero-cta">
          <a class="btn btn-wa" href="#triagem">{html.escape(cfg["cta_main"])}</a>
          <a class="btn btn-ghost" href="#protocolos">{html.escape(cfg["cta_sec"])}</a>
        </div>
        <div class="metrics-row">
          <div class="metric"><strong><span class="stars">★★★★★</span> {html.escape(str(rating))}</strong><span>{html.escape(str(reviews))} avaliações no Google</span></div>
          <div class="metric"><strong>Domínio Próprio</strong><span>Mais confiança nas buscas locais</span></div>
          <div class="metric"><strong>Pré-Triagem 24h</strong><span>Atendimento já chega organizado</span></div>
        </div>
      </div>
      <div class="hero-visual">
        <div class="hero-photo-frame"><img src="hero.jpg" alt="{escaped_name}" /></div>
        <div class="floating-doctor-card">
          <div>
            <strong>{escaped_name}</strong>
            <span>{html.escape(cfg["unit_label"])} · {html.escape(city)}</span>
          </div>
          <div class="rating-pill">★ {html.escape(str(rating))} Google</div>
        </div>
      </div>
    </div>
  </section>

  <div class="pillars">
    <div class="container pillars-grid">
      <div class="pillar"><div class="pillar-num">01</div><div><h4>Domínio &amp; Presença Profissional</h4><p>Quem busca em {html.escape(city_short)} encontra uma página própria rápida e confiável no Google.</p></div></div>
      <div class="pillar"><div class="pillar-num">02</div><div><h4>Triagem Inteligente no WhatsApp</h4><p>Cada {cfg["audience"]} já seleciona o serviço e o melhor horário antes de iniciar a conversa.</p></div></div>
      <div class="pillar"><div class="pillar-num">03</div><div><h4>Conversão do Google &amp; Instagram</h4><p>Substitui links genéricos por uma vitrine feita para gerar contatos qualificados todos os dias.</p></div></div>
    </div>
  </div>

  <section class="section" id="protocolos">
    <div class="container">
      <div class="sec-header">
        <div><div class="sec-eyebrow">Áreas de Atendimento</div><h2>Serviços estruturados para converter visitantes</h2></div>
        <p>Cada cartão apresenta benefícios claros e encaminha o interessado direto ao pré-agendamento automático.</p>
      </div>
      <div class="protocols-grid">
{cards_html}
      </div>
    </div>
  </section>

  <section class="triage-section" id="triagem">
    <div class="container triage-layout">
      <div class="triage-form-box">
        <div class="sec-eyebrow">Automação no WhatsApp Oficial</div>
        <h3>Pré-Atendimento em 3 Cliques</h3>
        <p class="triage-sub" style="font-size:13.5px; color:var(--muted);">Em vez de mensagens soltas, a {cfg["triage_role"]} já recebe assunto, turno e nome formatados.</p>
        <span class="label">1. Área de interesse</span>
        <div class="chips" id="proc-list">
{chips_proc_html}
        </div>
        <span class="label">2. Melhor horário em {html.escape(city_short)}</span>
        <div class="chips" id="shift-list">
          <button type="button" class="chip active" data-val="Período da manhã">Manhã</button>
          <button type="button" class="chip" data-val="Período da tarde">Tarde</button>
          <button type="button" class="chip" data-val="Final de tarde">Após 17h</button>
        </div>
        <span class="label">3. Nome</span>
        <input id="patient-input" class="input-box" type="text" value="{sample_person}" />
        <a id="wa-go" class="btn btn-wa" style="width:100%;" href="https://wa.me/{wa_digits}" target="_blank">
          Testar Envio para {html.escape(phone_fmt)} →
        </a>
      </div>

      <div class="wa-sim">
        <div class="wa-sim-head">
          <div><strong>{escaped_short}</strong><span>Pré-atendimento automático · online</span></div>
          <span style="font-size:11.5px;">WhatsApp</span>
        </div>
        <div class="wa-sim-body">
          <div class="bubble-out">
            <span id="sim-patient-msg">Olá, equipe da {escaped_name}! Me chamo {sample_person}. Tenho interesse em {html.escape(first_proc)} (Período da manhã). Vim pelo site oficial.</span>
            <div class="bubble-meta">09:42 ✓✓</div>
          </div>
          <div class="bubble-in">
            <strong>{escaped_name}:</strong><br/>
            Olá, <span id="sim-name-reply">Mariana</span>! Recebemos sua solicitação sobre <strong id="sim-proc-reply">{html.escape(first_proc)}</strong> (<span id="sim-shift-reply">Período da manhã</span>).<br/><br/>
            Nossa equipe em {html.escape(city_short)} já vai confirmar os horários disponíveis para esta semana!
            <div class="bubble-meta">09:42 · Resposta em 2s</div>
          </div>
        </div>
      </div>
    </div>
  </section>

  <section class="section" id="localizacao">
    <div class="container">
      <div class="footer-card">
        <div>
          <div class="sec-eyebrow" style="color:var(--bronze-soft);">Presença Digital Vetor Norte</div>
          <h2>Pronta para transformar buscas de {html.escape(city_short)} em atendimentos</h2>
          <div class="footer-meta">
            <div><strong>Localização:</strong> {html.escape(city)} &nbsp;|&nbsp; <strong>Referência:</strong> {html.escape(channel_tag)}</div>
            <div><strong>WhatsApp:</strong> {html.escape(phone_fmt)} &nbsp;|&nbsp; <strong>Avaliação Google:</strong> {html.escape(str(rating))} ★ ({html.escape(str(reviews))} avaliações)</div>
          </div>
        </div>
        <div class="faq-box">
          <div class="faq-item"><strong>Domínio próprio + Google Maps</strong><span>Aumenta credibilidade imediata e coloca a empresa à frente de concorrentes sem site.</span></div>
          <div class="faq-item"><strong>100% pronta para celular</strong><span>Desenvolvida para abrir em menos de 1 segundo para quem clica no Instagram ou busca no Google.</span></div>
          <div class="faq-item"><strong>Personalização final incluída</strong><span>Adaptada com fotos reais da equipe, identidade visual própria e fluxos revisados antes do ar.</span></div>
        </div>
      </div>
    </div>
  </section>

  <div id="owner-demo-bar" style="position:sticky;bottom:0;z-index:40;background:rgba(17,24,20,0.96);backdrop-filter:blur(8px);border-top:1px solid rgba(255,255,255,0.14);color:#FAF7F2;padding:11px 18px;display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:12px;font-size:13px;">
    <span>✨ Prévia interativa exclusiva da <strong>{escaped_short}</strong> · Sem mensalidade e pronta em até 5 dias úteis</span>
    <a href="https://wa.me/5531998682013?text={urllib.parse.quote(f'Olá João! Vi a prévia da {short_brand} e quero adaptar para colocar no ar.')}" target="_blank" style="background:#15803D;color:#fff;padding:7px 15px;border-radius:999px;font-weight:700;text-decoration:none;white-space:nowrap;">Aprovar ou pedir ajustes no WhatsApp →</a>
  </div>

  <script>
    if (new URLSearchParams(window.location.search).get("capture") === "1") {{
      const bar = document.getElementById("owner-demo-bar");
      if (bar) bar.style.display = "none";
    }}
    let selectedProc = {json.dumps(first_proc, ensure_ascii=False)};
    let selectedShift = "Período da manhã";
    function syncAll() {{
      const name = document.getElementById("patient-input").value.trim() || "{cfg['audience'].title()}";
      const msg = `Olá, equipe da {display_name}! Me chamo ${{name}}. Tenho interesse em ${{selectedProc}} (${{selectedShift}}). Vim pelo site oficial.`;
      document.getElementById("sim-patient-msg").textContent = msg;
      document.getElementById("sim-name-reply").textContent = name.split(" ")[0];
      document.getElementById("sim-proc-reply").textContent = selectedProc;
      document.getElementById("sim-shift-reply").textContent = selectedShift;
      document.getElementById("wa-go").href = `https://wa.me/{wa_digits}?text=${{encodeURIComponent(msg)}}`;
    }}
    document.querySelectorAll(".proto-link[data-topic]").forEach(link => link.addEventListener("click", () => {{
      selectedProc = link.dataset.topic;
      document.querySelectorAll("#proc-list .chip").forEach(b => b.classList.remove("active"));
      syncAll();
    }}));
    document.querySelectorAll("#proc-list .chip").forEach(el => el.addEventListener("click", () => {{
      document.querySelectorAll("#proc-list .chip").forEach(b => b.classList.remove("active"));
      el.classList.add("active"); selectedProc = el.dataset.val; syncAll();
    }}));
    document.querySelectorAll("#shift-list .chip").forEach(el => el.addEventListener("click", () => {{
      document.querySelectorAll("#shift-list .chip").forEach(b => b.classList.remove("active"));
      el.classList.add("active"); selectedShift = el.dataset.val; syncAll();
    }}));
    document.getElementById("patient-input").addEventListener("input", syncAll);
  </script>
</body>
</html>
"""
    index_path = slug_dir / "index.html"
    index_path.write_text(page_html, encoding="utf-8")
    return slug_dir


def render_labeled_showcases(slug_dir: Path, browser: Any, display_name: str, domain_hint: str, wrap_bg: str = "#1D1512") -> dict[str, str]:
    """Render 1 unified high-converting composite showcase PNG (Desktop + Floating Mobile WhatsApp Triage)."""
    slug = slug_dir.name
    short_label = display_name if len(display_name) <= 32 else display_name.split(" - ")[0].split("|")[0].strip()[:34]
    html_uri = (slug_dir / "index.html").as_uri() + "?capture=1"
    raw_pc = slug_dir / "_raw_pc.png"
    raw_mob2 = slug_dir / "_raw_mob2.png"

    pg = browser.new_page(viewport={"width": 1220, "height": 820}, device_scale_factor=2)
    pg.goto(html_uri, wait_until="networkidle")
    pg.wait_for_timeout(450)
    pg.screenshot(path=str(raw_pc), full_page=False)
    pg.close()

    mob = browser.new_page(viewport={"width": 390, "height": 845}, device_scale_factor=2)
    mob.goto(html_uri, wait_until="networkidle")
    mob.wait_for_timeout(350)
    mob.evaluate("() => { const el = document.querySelector('#triagem'); if (el) window.scrollTo(0, el.getBoundingClientRect().top + window.scrollY - 6); }")
    mob.wait_for_timeout(250)
    mob.screenshot(path=str(raw_mob2), full_page=False)
    mob.close()

    showcase_wrap = slug_dir / "_wrap_apresentacao.html"
    showcase_wrap.write_text(f"""<!DOCTYPE html><html><head><meta charset="utf-8">
    <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap" rel="stylesheet">
    <style>
      *{{box-sizing:border-box;margin:0;padding:0}}
      body{{
        background:radial-gradient(circle at 14% 10%, rgba(184,134,107,0.24), transparent 44%),
                   radial-gradient(circle at 86% 18%, rgba(21,128,61,0.22), transparent 42%),
                   linear-gradient(155deg, {wrap_bg} 0%, #0C0A09 100%);
        font-family:'Plus Jakarta Sans',sans-serif;
        padding:28px 34px;
        width:1340px;
        color:#FAF7F2;
      }}
      .label-bar{{display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:20px;gap:20px;}}
      .eyebrow{{font-size:11.5px;font-weight:800;letter-spacing:0.14em;text-transform:uppercase;color:#86EFAC;margin-bottom:4px;}}
      .title{{font-family:'Cormorant Garamond',serif;font-size:34px;font-weight:700;line-height:1.05;color:#FFFFFF;}}
      .badge{{background:rgba(21,128,61,0.22);border:1px solid rgba(74,222,128,0.45);color:#BBF7D0;padding:8px 16px;border-radius:999px;font-size:12.5px;font-weight:700;white-space:nowrap;}}
      .stage{{position:relative;min-height:772px;padding-bottom:8px;}}
      .browser{{
        width:948px;
        background:#1A1A1A;
        border-radius:18px;
        overflow:hidden;
        border:1px solid rgba(255,255,255,0.18);
        box-shadow:0 28px 64px rgba(0,0,0,0.55);
      }}
      .chrome-top{{height:38px;background:#232323;display:flex;align-items:center;padding:0 14px;gap:12px;border-bottom:1px solid rgba(255,255,255,0.1);}}
      .dots{{display:flex;gap:6px;}} .dot{{width:9.5px;height:9.5px;border-radius:50%;background:#555;}}
      .url{{background:#141414;color:#E8D7CA;font-size:11.5px;padding:4px 12px;border-radius:7px;flex:1;max-width:380px;}}
      .browser img{{display:block;width:100%;height:auto;}}
      .phone-float{{
        position:absolute;
        right:0;
        top:12px;
        width:338px;
        text-align:center;
      }}
      .phone-cap{{
        display:inline-block;
        margin-bottom:8px;
        background:rgba(11,11,11,0.85);
        border:1px solid rgba(134,239,172,0.4);
        color:#BBF7D0;
        font-size:11.5px;
        font-weight:700;
        padding:5px 12px;
        border-radius:999px;
      }}
      .phone{{
        background:#0B0B0B;
        padding:11px;
        border-radius:34px;
        border:2.5px solid rgba(255,255,255,0.24);
        box-shadow:0 32px 70px rgba(0,0,0,0.75);
      }}
      .phone img{{display:block;width:100%;border-radius:24px;}}
      .foot-strip{{
        display:flex;justify-content:space-between;align-items:center;
        margin-top:24px;padding:13px 20px;border-radius:14px;
        background:rgba(255,255,255,0.06);border:1px solid rgba(255,255,255,0.12);
        font-size:13.5px;font-weight:600;color:#EDE3DA;
      }}
      .check{{color:#4ADE80;margin-right:7px;font-weight:800;}}
    </style></head><body>
      <div class="label-bar">
        <div>
          <div class="eyebrow">Prévia Exclusiva · Computador &amp; Celular com Triagem WhatsApp</div>
          <div class="title">{html.escape(short_label)}</div>
        </div>
        <div class="badge">● Pronta para Google &amp; Instagram</div>
      </div>
      <div class="stage">
        <div class="browser">
          <div class="chrome-top"><div class="dots"><div class="dot"></div><div class="dot"></div><div class="dot"></div></div><div class="url">🔒 https://{html.escape(domain_hint)}</div></div>
          <img src="{raw_pc.name}"/>
        </div>
        <div class="phone-float">
          <div class="phone-cap">Celular · Cliente escolhe tudo em 3 cliques</div>
          <div class="phone"><img src="{raw_mob2.name}"/></div>
        </div>
      </div>
      <div class="foot-strip">
        <div><span class="check">✓</span>Domínio próprio profissional</div>
        <div><span class="check">✓</span>Lead chega filtrado no seu WhatsApp</div>
        <div><span class="check">✓</span>Pronta em até 5 dias úteis · Sem mensalidade</div>
      </div>
    </body></html>""", encoding="utf-8")

    showcase_out = slug_dir / f"esboco_{slug}_apresentacao.png"
    p_sc = browser.new_page(viewport={"width": 1340, "height": 900}, device_scale_factor=2)
    p_sc.goto(showcase_wrap.as_uri(), wait_until="networkidle")
    p_sc.wait_for_timeout(300)
    p_sc.screenshot(path=str(showcase_out), full_page=True)
    p_sc.close()

    # Keep pc_png / mob_png updated as clean copies so any legacy scripts see crisp non-stale files
    pc_out = slug_dir / f"esboco_{slug}_pc.png"
    mob_out = slug_dir / f"esboco_{slug}_mobile.png"
    shutil.copy2(showcase_out, pc_out)
    shutil.copy2(showcase_out, mob_out)

    for tmp in (raw_pc, raw_mob2, showcase_wrap):
        if tmp.exists():
            tmp.unlink()

    return {
        "slug_dir": str(slug_dir),
        "showcase_png": str(showcase_out),
        "pc_png": str(pc_out),
        "mob_png": str(mob_out),
    }


def ensure_company_mockup(lead: dict[str, Any], force: bool = False) -> dict[str, str]:
    """Ensure HTML + labeled PC/Mobile PNG mockups exist for a given B2B lead."""
    from playwright.sync_api import sync_playwright

    slug = slugify_company(lead.get("name", ""))
    slug_dir = ESBOCOS_DIR / slug
    pc_png = slug_dir / f"esboco_{slug}_pc.png"
    mob_png = slug_dir / f"esboco_{slug}_mobile.png"
    if not force and pc_png.exists() and mob_png.exists():
        return {"slug_dir": str(slug_dir), "pc_png": str(pc_png), "mob_png": str(mob_png)}

    generate_company_mockup(lead)
    niche_key = detect_niche_key(lead.get("niche", ""), lead.get("name", ""))
    wrap_bg = NICHE_CONFIGS[niche_key]["palette"]["wrap_bg"]
    display_name = lead_auditor.clean_business_name(lead.get("name", ""))
    domain_hint = slug.replace("_", "")[:24] + ".com.br"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        res = render_labeled_showcases(slug_dir, browser, display_name, domain_hint, wrap_bg=wrap_bg)
        browser.close()
    try:
        import portfolio_builder
        portfolio_builder.sync_preview_to_portfolio(slug_dir)
    except Exception:
        pass
    return res


def batch_generate_for_crm(force: bool = False) -> list[dict[str, str]]:
    """Pre-generate labeled PC + Mobile mockups for every approved CRM lead."""
    from playwright.sync_api import sync_playwright

    with CRM_CSV_PATH.open("r", encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r.get("approved") == "True" and not r.get("status", "").startswith("RECUSOU")]

    # Skip hand-crafted custom directories already built for Impactar & Prisma
    custom_done = ("impactar", "prisma")
    generated: list[dict[str, str]] = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for r in rows:
            low = r.get("name", "").lower()
            if not force and any(k in low for k in custom_done):
                continue
            slug = slugify_company(r["name"])
            slug_dir = ESBOCOS_DIR / slug
            pc_png = slug_dir / f"esboco_{slug}_pc.png"
            mob_png = slug_dir / f"esboco_{slug}_mobile.png"
            if not force and pc_png.exists() and mob_png.exists():
                continue
            generate_company_mockup(r)
            niche_key = detect_niche_key(r.get("niche", ""), r.get("name", ""))
            wrap_bg = NICHE_CONFIGS[niche_key]["palette"]["wrap_bg"]
            display_name = lead_auditor.clean_business_name(r["name"])
            domain_hint = slug.replace("_", "")[:24] + ".com.br"
            res = render_labeled_showcases(slug_dir, browser, display_name, domain_hint, wrap_bg=wrap_bg)
            try:
                import portfolio_builder
                portfolio_builder.sync_preview_to_portfolio(slug_dir)
            except Exception:
                pass
            res["name"] = r["name"]
            generated.append(res)
        browser.close()
    return generated


def refresh_existing_mockups() -> list[dict[str, str]]:
    """Re-render all already-generated mockup directories and rebuild site_portfolio."""
    from playwright.sync_api import sync_playwright

    with CRM_CSV_PATH.open("r", encoding="utf-8-sig", newline="") as f:
        crm_by_slug = {slugify_company(r["name"]): r for r in csv.DictReader(f) if r.get("name")}

    refreshed: list[dict[str, str]] = []
    existing_dirs = [
        d for d in sorted(ESBOCOS_DIR.iterdir())
        if d.is_dir() and not d.name.startswith("_") and (d / "index.html").exists()
    ]
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for slug_dir in existing_dirs:
            slug = slug_dir.name
            lead = crm_by_slug.get(slug)
            if not lead:
                continue
            generate_company_mockup(lead)
            niche_key = detect_niche_key(lead.get("niche", ""), lead.get("name", ""))
            wrap_bg = NICHE_CONFIGS[niche_key]["palette"]["wrap_bg"]
            display_name = lead_auditor.clean_business_name(lead["name"])
            domain_hint = slug.replace("_", "")[:24] + ".com.br"
            res = render_labeled_showcases(slug_dir, browser, display_name, domain_hint, wrap_bg=wrap_bg)
            res["name"] = lead["name"]
            refreshed.append(res)
        browser.close()
    try:
        import portfolio_builder
        portfolio_builder.build_portfolio()
    except Exception:
        pass
    return refreshed


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate labeled PC & Mobile editorial mockups for CRM leads.")
    parser.add_argument("--all-crm", action="store_true", help="Pre-generate mockups for all approved CRM leads.")
    parser.add_argument("--refresh-existing", action="store_true", help="Re-render all existing esbocos + rebuild portfolio.")
    parser.add_argument("--company", default="", help="Generate mockup for one exact CRM company name.")
    parser.add_argument("--force", action="store_true", help="Overwrite existing generated mockups.")
    args = parser.parse_args()
    if args.refresh_existing:
        res = refresh_existing_mockups()
        print(json.dumps({"refreshed_count": len(res), "items": res}, ensure_ascii=False, indent=2))
        return 0
    if args.company:
        with CRM_CSV_PATH.open("r", encoding="utf-8-sig", newline="") as f:
            matches = [r for r in csv.DictReader(f) if r.get("name") == args.company]
        if not matches:
            print(json.dumps({"error": f"Company not found: {args.company}"}, ensure_ascii=False))
            return 1
        res = ensure_company_mockup(matches[0], force=args.force)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    if args.all_crm:
        res = batch_generate_for_crm(force=args.force)
        print(json.dumps({"generated_count": len(res), "items": res}, ensure_ascii=False, indent=2))
        return 0
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
