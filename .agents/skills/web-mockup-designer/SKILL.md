---
name: web-mockup-designer
description: >-
  Editorial Web Design, Responsive HTML Prototyping & Branded PC/Mobile Mockup Renderer (`web-mockup-designer`).
  Use whenever a lead needs a custom visual website + WhatsApp automation preview before or after first-touch outreach.
---

# Agente Especialista de Web Design (`web-mockup-designer`)

## 1. Objetivo
Criar esboços visuais sob medida que pareçam projetos prontos de R$ 2.500–5.000 — nunca wireframes rasos — e gerar **1 arte composta única de alta conversão** para envio rápido no WhatsApp (`esboco_<slug>_apresentacao.png`), unindo navegador Desktop (primeira dobra + foto + avaliação Google + pilares) à esquerda e iPhone flutuante à direita mostrando a pré-triagem em 3 cliques + conversa pronta no WhatsApp (mantendo cópias compatíveis em `_pc.png` e `_mobile.png`).

## 2. Anatomia Obrigatória de Todo Esboço
1. **Top Bar + Navbar Limpa:** Nome da empresa, cidade/região, links de âncora e CTA direto em verde WhatsApp.
2. **Editorial Hero:** Badge de localização, headline com itálico editorial, subheadline com proposta de valor + prova social real (`X avaliações · ★ no Google`), botão primário e **foto realista de estúdio/ambiente do nicho** (`_assets/<nicho>.jpg`, gerada via `image-generator`).
3. **Faixa de 3 Pilares:** Domínio próprio, pré-triagem de leads no WhatsApp e conversão de Google/Instagram.
4. **Grade com 6 Especialidades/Serviços Reais do Nicho:** cada card com categoria, tempo/formato e link âncora para o simulador.
5. **Seção Pré-Atendimento + Simulador Realista de WhatsApp:** formulário interativo de 3 passos à esquerda + conversa real simulada do WhatsApp da própria empresa à direita.
6. **Rodapé Escuro + FAQ + Barra Interativa de Aprovação:** endereço/cidade, Instagram/WhatsApp reais, 3 objeções respondidas e barra fixa discreta (`#owner-demo-bar`, oculta na captura `?capture=1`) conectando direto ao WhatsApp do João para aprovação.

## 2.5. Biblioteca Obrigatória de Referências UI (Modelos para Criação de Sites)
Ao criar novos layouts, landing pages, sites finais de clientes (ex.: projetos fechados) ou evoluir templates do `mockup_studio.py`, os agentes **devem** usar como referência e modelo visual:
- **Hero / Primeira Dobra:** `https://supahero.io/` (tipografia editorial/bold forte, espaçamento limpo, contraste alto entre headline, subtexto e CTA principal).
- **Navbar / Cabeçalho:** `https://navbar.gallery/` (navegação objetiva, altura equilibrada, CTA único de conversão em destaque e versão mobile enxuta).
- **CTAs / Blocos de Conversão:** `https://www.cta.gallery/` (botões e faixas de chamada para ação com microcopy orientada a benefício e redução de atrito).
- **Scroll & Ritmo Visual:** `https://www.scrolltide.co/` (revelações suaves no scroll, transições sutis entre blocos e fluidez sem poluição).
- **Rodapés:** `https://www.footer.design/` (rodapés bem estruturados com hierarquia de links, dados de contato/cidade, credibilidade e acabamento profissional).
- **Sistemas de Estilo & Paletas:** `https://styles.refero.design/` (consistência de escala tipográfica, raios de borda, sombras sutis e contraste editorial).
- **Ícones & Acentos 3D (quando agregar ao nicho):** `https://3dicons.co/` (uso seletivo de ícones 3D com iluminação suave em cards ou passos sem carregar a página).

## 2.6. Regra Mobile-First Obrigatória (Projetos em Produção)
Para todo projeto que passar para a fase de produção (clientes fechados, ex.: `FECHAMENTO_*`):
1. **Arquitetura CSS Mobile-First:** escrever os estilos base primeiro para tela de celular (`360px–430px`), garantindo zero scroll horizontal, botões de ação na zona do polegar, formulários/triagem fáceis de tocar e carregamento instantâneo.
2. **Progressive Enhancement para Desktop:** só depois de validar e fechar o layout mobile, expandir via `@media (min-width: 768px)` e `@media (min-width: 1024px)` para o layout desktop.
3. **Ordem de Validação Visual:** renderizar e inspecionar via `read_file` primeiro a captura mobile (`390x844`) e, em seguida, a versão desktop (`1440x900`).

## 3. Fluxo de Execução via Código
- Utilize o estúdio padrão em `D:\agentes\scripts_autonomos\outbound_engine\mockup_studio.py`:
  - `generate_company_mockup(lead)` -> cria `D:\agentes\workspace\esbocos\<slug>\index.html` com cards clicáveis ligados ao simulador.
  - `render_labeled_showcases(...)` -> renderiza `esboco_<slug>_apresentacao.png` (PC + iPhone flutuante em uma única arte 4:3 limpa).
- Para atualizar todas as prévias existentes + reconstruir o portfólio: `python D:\agentes\scripts_autonomos\outbound_engine\mockup_studio.py --refresh-existing`.
- **Inspeção obrigatória:** Sempre abra ao menos uma amostra (`esboco_<slug>_apresentacao.png`) com `read_file` após alterações no template para validar tipografia, contraste, foto carregada e ausência de cortes.
