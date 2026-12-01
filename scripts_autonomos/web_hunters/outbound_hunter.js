/**
 * AGENTE MASTER — SKILL 6: 99FREELAS & WEB OPPORTUNITY HUNTER
 * Caminho: D:\agentes\scripts_autonomos\web_hunters\outbound_hunter.js
 * Varre projetos abertos de Desenvolvimento Web, Automação, Python, React e Sistemas,
 * aplica filtro de viabilidade e aciona o gerador de propostas e relatórios em /workspace/outbound_logs/.
 */

const { runHunter } = require('./base_hunter');
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const TARGET_URL = process.argv[2] || 'https://www.99freelas.com.br/projects?categoria=web-mobile-e-software';

(async () => {
    const result = await runHunter({
        url: TARGET_URL,
        waitSelector: 'body',
        outputName: 'oportunidades_outbound_raw',
        extractorFn: async (page) => {
            const items = await page.evaluate(() => {
                const cards = Array.from(document.querySelectorAll('.result-item, li.result-item, .project-item, [data-project-id]'));
                return cards.slice(0, 15).map(card => {
                    const titleEl = card.querySelector('h1.title a, .title a, h2 a, a[href*="/project/"]');
                    const descEl = card.querySelector('.description, .item-text, p.description');
                    const infoEl = card.querySelector('.information, .item-info, .client-name');
                    const title = titleEl ? titleEl.textContent.trim() : '';
                    const url = titleEl ? titleEl.href : '';
                    const description = descEl ? descEl.textContent.replace(/\s+/g, ' ').trim() : '';
                    const meta = infoEl ? infoEl.textContent.replace(/\s+/g, ' ').trim() : '';
                    return { title, url, description, meta };
                }).filter(x => x.title && x.url);
            });
            return items;
        }
    });

    console.log(JSON.stringify(result));
})();
