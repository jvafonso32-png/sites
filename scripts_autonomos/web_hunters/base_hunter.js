/**
 * AGENTE MASTER — BASE WEB HUNTER (Playwright Engine)
 * Diretório: D:\agentes\scripts_autonomos\web_hunters\base_hunter.js
 * Recursos: Headless Chromium, Headers realistas, Wait dinâmico, Parse limpo do DOM, Export JSON/CSV e Kill Switch (try/finally).
 */

const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const OUTPUT_DIR = 'D:\\agentes\\workspace\\leads_extraidos';

function ensureOutputDir() {
    if (!fs.existsSync(OUTPUT_DIR)) {
        fs.mkdirSync(OUTPUT_DIR, { recursive: true });
    }
}

function saveAsJson(filename, data) {
    ensureOutputDir();
    const filePath = path.join(OUTPUT_DIR, filename.endsWith('.json') ? filename : `${filename}.json`);
    fs.writeFileSync(filePath, JSON.stringify(data, null, 2), 'utf-8');
    return filePath;
}

function saveAsCsv(filename, rows) {
    ensureOutputDir();
    if (!rows || rows.length === 0) return null;
    const headers = Object.keys(rows[0]);
    const csvLines = [
        headers.join(','),
        ...rows.map(row =>
            headers.map(h => {
                const val = row[h] === null || row[h] === undefined ? '' : String(row[h]);
                return `"${val.replace(/"/g, '""')}"`;
            }).join(',')
        )
    ];
    const filePath = path.join(OUTPUT_DIR, filename.endsWith('.csv') ? filename : `${filename}.csv`);
    fs.writeFileSync(filePath, csvLines.join('\n'), 'utf-8');
    return filePath;
}

async function runHunter({ url, waitSelector = 'body', extractorFn, outputName = 'extraction_result' }) {
    let browser = null;
    let context = null;
    try {
        browser = await chromium.launch({
            headless: true,
            args: [
                '--disable-blink-features=AutomationControlled',
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-dev-shm-usage'
            ]
        });

        context = await browser.newContext({
            userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36',
            viewport: { width: 1440, height: 900 },
            locale: 'pt-BR',
            timezoneId: 'America/Sao_Paulo',
            extraHTTPHeaders: {
                'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7',
                'Upgrade-Insecure-Requests': '1'
            }
        });

        const page = await context.newPage();
        await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 45000 });
        await page.waitForLoadState('networkidle', { timeout: 15000 }).catch(() => {});

        if (waitSelector) {
            await page.waitForSelector(waitSelector, { timeout: 15000 });
        }

        const extractedData = await extractorFn(page);

        const jsonPath = saveAsJson(outputName, extractedData);
        const csvPath = Array.isArray(extractedData) ? saveAsCsv(outputName, extractedData) : null;

        return {
            status: 'SUCCESS',
            url,
            recordsCount: Array.isArray(extractedData) ? extractedData.length : 1,
            jsonPath,
            csvPath
        };
    } finally {
        if (context) {
            await context.close().catch(() => {});
        }
        if (browser) {
            await browser.close().catch(() => {});
        }
    }
}

module.exports = { runHunter, saveAsJson, saveAsCsv, OUTPUT_DIR };
