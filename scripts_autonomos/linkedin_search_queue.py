"""
Pre-Filtered LinkedIn Search URL Queue Builder (D:\\agentes\\scripts_autonomos\\linkedin_search_queue.py).
Eliminates wasted browser turns clicking Remote / Easy Apply / Last 24h filters manually.
"""

from __future__ import annotations

import json
import urllib.parse

# LinkedIn filters: f_AL=true (Easy Apply), f_WT=2 (Remote), f_TPR=r86400 (Last 24h), f_JT=C%2CT (Contract/Temp), f_E=2%2C3 (Entry/Associate)
SEARCH_PRESETS = [
    {
        "label": "PJ Brasil: Sites, Landing Pages, React / Next.js / Frontend Remoto",
        "keywords": '(React OR "Next.js" OR Tailwind OR "Landing Page" OR WordPress OR Frontend) (PJ OR Freelance OR Contrato) NOT Senior NOT Sênior NOT Pleno NOT Staff NOT CLT NOT Presencial',
        "location": "Brazil",
        "contract_only": False,
        "entry_mid_only": True,
    },
    {
        "label": "PJ Brasil: Automação, Bots WhatsApp, n8n, Python & APIs",
        "keywords": '(Playwright OR n8n OR Zapier OR Chatbot OR WhatsApp OR "Web Scraping" OR Automação OR Python) (PJ OR Freelance OR Contrato) NOT Senior NOT Sênior NOT Staff NOT CLT NOT Presencial',
        "location": "Brazil",
        "contract_only": False,
        "entry_mid_only": True,
    },
    {
        "label": "Brasil Contrato: Desenvolvedor Web / Python Júnior (PJ / Temporário)",
        "keywords": '("Desenvolvedor Web" OR "Desenvolvedor Frontend" OR "Desenvolvedor Python" OR "Desenvolvedor Full Stack") (PJ OR Freelance) NOT Senior NOT Sênior NOT Lead NOT CLT NOT Professor',
        "location": "Brazil",
        "contract_only": True,
        "entry_mid_only": True,
    },
    {
        "label": "Global Contractor: React / Next.js / Landing Page / Web Builder",
        "keywords": '(React OR "Next.js" OR Tailwind OR "Landing Page" OR Webflow OR WordPress) (Freelance OR Contractor OR Contract OR "Part-Time") NOT Senior NOT Staff NOT Principal NOT Lead NOT Tutor',
        "location": "Worldwide",
        "contract_only": True,
        "entry_mid_only": True,
    },
    {
        "label": "LATAM / Worldwide: AI Agents, Chatbots, Python & API Automation",
        "keywords": '(Chatbot OR WhatsApp OR n8n OR Playwright OR Scraping OR "AI Automation" OR "API Integration") (Freelance OR Contractor OR Contract OR Hourly) NOT Senior NOT Staff NOT Principal NOT Teacher',
        "location": "Latin America",
        "contract_only": True,
        "entry_mid_only": True,
    },
]


def build_linkedin_urls(last_24h: bool = True) -> list[dict[str, str]]:
    urls = []
    for preset in SEARCH_PRESETS:
        params = {
            "keywords": preset["keywords"],
            "location": preset["location"],
            "f_AL": "true",
            "f_WT": "2",
        }
        if last_24h:
            params["f_TPR"] = "r86400"
        if preset["contract_only"]:
            params["f_JT"] = "C,T"
        if preset.get("entry_mid_only"):
            params["f_E"] = "2,3"
        qs = urllib.parse.urlencode(params)
        urls.append({
            "label": preset["label"],
            "url": f"https://www.linkedin.com/jobs/search/?{qs}",
        })
    return urls


if __name__ == "__main__":
    print(json.dumps(build_linkedin_urls(), ensure_ascii=False, indent=2))
