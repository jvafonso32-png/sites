# ORDEM DE MISSÃO: SUB-AGENTE CIFRÃO [VETOR A]

## Classificação
- **Agente Designado:** `cifrao` (Sub-Agente Financeiro)
- **Vetor:** Vetor A (Micro-SaaS e Ferramentas Web)
- **Diretório Alvo:** `D:\agentes\workspace\cdb_vs_poupanca`

## Especificação Técnica
Desenvolver uma aplicação web de página única (SPA) completa, responsiva e pronta para deploy imediato (Vercel/AWS HTTPS) para **Simulação de Rendimentos de CDB vs. Poupança**.

### Funcionalidades Obrigatórias
1. **Inputs Interativos (Tempo Real):**
   - Valor Inicial do Investimento (R$)
   - Aporte Mensal (R$)
   - Prazo do Investimento (Meses / Anos)
   - Taxa Selic / CDI Anual (%) — padrão sugerido: 11,25% / 11,15%
   - Rentabilidade do CDB (% do CDI) — ex: 100%, 110%, 120%
2. **Motor de Cálculo Financeiro Realista:**
   - Cálculo de juros compostos mensais com aportes.
   - Regra oficial da Poupança (0,5% a.m. + TR quando Selic > 8,5% a.a., ou 70% da Selic quando Selic <= 8,5% a.a.), isenta de IR.
   - Regra oficial do CDB com tabela regressiva de Imposto de Renda sobre os rendimentos:
     - Até 180 dias (6 meses): 22,5%
     - De 181 a 360 dias (12 meses): 20,0%
     - De 361 a 720 dias (24 meses): 17,5%
     - Acima de 720 dias (>24 meses): 15,0%
3. **Dashboard Visual & Monetização:**
   - Cards comparativos destacando: Total Investido, Rendimento Líquido Poupança, Rendimento Líquido CDB (já descontando IR), Alíquota de IR aplicada e **Diferença Líquida (Ganho Extra no CDB em R$ e %)**.
   - Gráfico comparativo de evolução patrimonial mês a mês (Chart.js ou SVG/Canvas interativo).
   - Seção de Call-to-Action (CTA) de Monetização/Afiliado ("Abra sua conta e invista em CDB 110% CDI Liquidez Diária") + espaço reservado para AdSense/Banner patrocinado.
4. **Arquitetura de Arquivos:**
   - `D:\agentes\workspace\cdb_vs_poupanca\index.html` (Tailwind CSS via CDN, Chart.js via CDN, UI dark/emerald fintech premium)
   - `D:\agentes\workspace\cdb_vs_poupanca\app.js` (Lógica financeira modularizada, formatação BRL, atualização de gráficos e tabela)
   - `D:\agentes\workspace\cdb_vs_poupanca\vercel.json` (Configuração pronta para deploy estático HTTPS)

## Critério de Aceite
- Arquivos físicos salvos em `D:\agentes\workspace\cdb_vs_poupanca`.
- Retorno estrito conforme protocolo do Sub-Agente Cifrão: `"Projeto finalizado. Solicito deploy do diretório D:\agentes\workspace\cdb_vs_poupanca para obtenção da URL HTTPS."`
