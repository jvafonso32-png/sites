"""
Zero-Login Concurrent Remote Job Radar (D:\\agentes\\scripts_autonomos\\remote_radar.py).
Fetches open global remote software/automation/AI contract & freelance jobs from public JSON APIs
without browser overhead, CAPTCHA, or LinkedIn rate limits.
"""

from __future__ import annotations

import html
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT_DIR = Path(r"D:\agentes")
sys.path.insert(0, str(ROOT_DIR / "scripts_autonomos"))
sys.path.insert(0, str(ROOT_DIR / "scripts_autonomos" / "outbound_engine"))

import job_cli  # noqa: E402
import outbound_automator  # noqa: E402

OUTPUT_MD = ROOT_DIR / "workspace" / "remote_opportunities_today.md"

TECH_TITLE_RE = re.compile(
    r"\b(software\s+engineer|engineer|developer|dev\b|programmer|"
    r"automation|rpa|playwright|python|javascript|typescript|react|node|"
    r"full[- ]?stack|backend|frontend|ai\s+trainer|ai\s+content|code\s+reviewer|"
    r"ai\s+coding|ai\s+developer|qa|tester|annotation|annotator|evaluator|"
    r"no[- ]?code|n8n|zapier|chatbot|support\s+engineer|technical\s+support|specialist)\b",
    re.IGNORECASE,
)

STACK_RE = re.compile(
    r"\b(python|javascript|typescript|react|node\.?js|playwright|automation|rpa|"
    r"scraping|rest\s*api|apis?|chatbot|llm|full[- ]?stack|backend|software\s+engineer|"
    r"portuguese|bilingual|ai\s+trainer|annotation|qa|testing|no[- ]?code|n8n|wordpress)\b",
    re.IGNORECASE,
)

HEAVY_SENIOR_PENALTY_RE = re.compile(
    r"\b(staff|principal|distinguished|vp\s+of|director|head\s+of|architect|"
    r"devops|sre|kubernetes|embedded|firmware|kernel|c\+\+|rust|golang)\b",
    re.IGNORECASE,
)

FAST_CASH_BOOST_RE = re.compile(
    r"\b(ai\s+trainer|ai\s+coding|code\s+reviewer|annotation|annotator|evaluator|"
    r"bilingual|portuguese|automation|rpa|playwright|chatbot|whatsapp|n8n|no[- ]?code|"
    r"junior|mid|associate|freelance|contractor|hourly|part[- ]?time|qa|support)\b",
    re.IGNORECASE,
)

NON_DEV_TITLE_REJECT_RE = re.compile(
    r"\b(copywriter|account\s+executive|business\s+development|sales|recruiter|"
    r"marketing|market\s+analyst|operations\s+coach|designer)\b",
    re.IGNORECASE,
)

GEO_ACCEPT = (
    "worldwide", "anywhere", "global", "latam", "latin america", "south america",
    "brazil", "brasil", "remote", "americas"
)

GEO_REJECT = (
    "usa only", "us only", "united states only", "us-only", "u.s. only",
    "canada only", "uk only", "europe only", "eu only", "germany only",
    "australia only", "philippines only", "must reside in the philippines",
    "onsite", "on-site", "in-office", "relocation required"
)


def _clean_text(text: str) -> str:
    s = html.unescape(text or "")
    # Repair common UTF-8 bytes decoded as latin-1 (e.g. "â€“" -> "–")
    if "â€" in s or "Ã" in s:
        try:
            s = s.encode("latin-1", errors="ignore").decode("utf-8", errors="ignore") or s
        except Exception:
            pass
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s)).strip()


def _fetch_json(url: str, timeout: int = 12) -> Any:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; JobRadar/1.0)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def fetch_remotive() -> list[dict[str, Any]]:
    data = _fetch_json("https://remotive.com/api/remote-jobs?category=software-dev&limit=50")
    out = []
    for j in data.get("jobs", []):
        out.append({
            "source": "Remotive",
            "title": _clean_text(j.get("title", "")),
            "company": _clean_text(j.get("company_name", "")),
            "location": _clean_text(j.get("candidate_required_location", "Worldwide")),
            "job_type": _clean_text(j.get("job_type", "")),
            "salary": _clean_text(j.get("salary", "")) or "A combinar",
            "url": j.get("url", ""),
            "description": _clean_text(j.get("description", ""))[:1500],
            "published": j.get("publication_date", "")[:10],
        })
    return out


def fetch_remoteok() -> list[dict[str, Any]]:
    data = _fetch_json("https://remoteok.com/api")
    out = []
    for j in data[1:51] if isinstance(data, list) else []:
        if not isinstance(j, dict) or not j.get("position"):
            continue
        tags = " ".join(j.get("tags") or [])
        out.append({
            "source": "RemoteOK",
            "title": _clean_text(j.get("position", "")),
            "company": _clean_text(j.get("company", "")),
            "location": _clean_text(j.get("location", "Worldwide")) or "Worldwide",
            "job_type": "contract" if "contract" in tags.lower() or "freelance" in tags.lower() else "remote",
            "salary": f"${j['salary_min']}-${j['salary_max']}" if j.get("salary_min") else "A combinar",
            "url": j.get("url", ""),
            "description": f"{tags} " + _clean_text(j.get("description", ""))[:1400],
            "published": str(j.get("date", ""))[:10],
        })
    return out


def fetch_jobicy() -> list[dict[str, Any]]:
    data = _fetch_json("https://jobicy.com/api/v2/remote-jobs?count=40&tag=python")
    out = []
    for j in data.get("jobs", []):
        job_type = ", ".join(j.get("jobType") or []) if isinstance(j.get("jobType"), list) else str(j.get("jobType", ""))
        out.append({
            "source": "Jobicy",
            "title": _clean_text(j.get("jobTitle", "")),
            "company": _clean_text(j.get("companyName", "")),
            "location": _clean_text(j.get("jobGeo", "Anywhere")),
            "job_type": _clean_text(job_type),
            "salary": f"{j.get('annualSalaryMin', '')}-{j.get('annualSalaryMax', '')} {j.get('salaryCurrency', '')}".strip("- "),
            "url": j.get("url", ""),
            "description": _clean_text(j.get("jobDescription", ""))[:1500],
            "published": str(j.get("pubDate", ""))[:10],
        })
    return out


def fetch_himalayas() -> list[dict[str, Any]]:
    data = _fetch_json("https://himalayas.app/jobs/api?limit=50")
    out = []
    for j in data.get("jobs", []):
        locs = j.get("locationRestrictions") or []
        loc_str = ", ".join(locs) if locs else "Worldwide"
        out.append({
            "source": "Himalayas",
            "title": _clean_text(j.get("title", "")),
            "company": _clean_text(j.get("companyName", "")),
            "location": _clean_text(loc_str),
            "job_type": _clean_text(j.get("employmentType", "remote")),
            "salary": "A combinar",
            "url": j.get("applicationLink") or j.get("guid") or "",
            "description": _clean_text(j.get("excerpt") or j.get("description") or "")[:1500],
            "published": str(j.get("pubDate", ""))[:10],
        })
    return out


def parse_weworkremotely_rss(xml_bytes: bytes) -> list[dict[str, Any]]:
    root = ET.fromstring(xml_bytes)
    out = []
    for item in root.findall("./channel/item")[:40]:
        raw_title = _clean_text(item.findtext("title") or "")
        company, role = (raw_title.split(":", 1) + [""])[:2] if ":" in raw_title else ("Company", raw_title)
        link = (item.findtext("link") or "").strip()
        region = _clean_text(item.findtext("region") or "Anywhere in the World")
        jtype = _clean_text(item.findtext("type") or "remote")
        desc = _clean_text(item.findtext("description") or "")[:1500]
        out.append({
            "source": "WeWorkRemotely",
            "title": role.strip(),
            "company": company.strip(),
            "location": region or "Anywhere in the World",
            "job_type": jtype,
            "salary": "A combinar",
            "url": link,
            "description": desc,
            "published": _clean_text(item.findtext("pubDate") or "")[:16],
        })
    return out


def fetch_weworkremotely() -> list[dict[str, Any]]:
    req = urllib.request.Request(
        "https://weworkremotely.com/categories/remote-programming-jobs.rss",
        headers={"User-Agent": "Mozilla/5.0 (compatible; JobRadar/1.0)"},
    )
    with urllib.request.urlopen(req, timeout=12) as resp:
        return parse_weworkremotely_rss(resp.read())


def filter_and_score(raw_jobs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Filter strictly for Brazil/LATAM/Worldwide eligible, non-CLT, engineering/AI stack matches."""
    selected: list[dict[str, Any]] = []
    seen_urls: set[str] = set()

    for job in raw_jobs:
        url = (job.get("url") or "").strip()
        if not url:
            continue
        norm = job_cli.normalize_url_identity(url)
        if norm in seen_urls or job_cli.is_duplicate_url(url)["duplicate"]:
            continue

        title = job.get("title", "")
        loc = (job.get("location") or "").lower()
        title_desc = f"{title} {job.get('job_type', '')} {job.get('description', '')}"

        if NON_DEV_TITLE_REJECT_RE.search(title) or not TECH_TITLE_RE.search(title):
            continue
        if any(bad in loc or bad in title_desc[:500].lower() for bad in GEO_REJECT):
            continue
        if loc and not any(ok in loc for ok in GEO_ACCEPT):
            continue
        if not STACK_RE.search(title_desc):
            continue

        cls = job_cli.classify_job(job.get("title", ""), f"{job.get('job_type', '')} {job.get('description', '')}")
        if cls["decision"] != "ACCEPT":
            continue

        # Prefer explicit contract / freelance / part-time / hourly / AI trainer roles
        is_explicit_contract = cls["modality"] == "EXPLICIT_FREELANCE_CONTRACTOR" or any(
            k in f"{job.get('job_type', '')} {job.get('title', '')}".lower()
            for k in ("contract", "freelance", "part-time", "part time", "hourly", "b2b", "contractor")
        )

        scored = outbound_automator.score_opportunity({
            "title": job.get("title", ""),
            "description": f"{job.get('job_type', '')} {job.get('description', '')}",
        })
        if not scored["approved"]:
            continue

        seen_urls.add(norm)
        bonus = 10 if is_explicit_contract else 0
        if FAST_CASH_BOOST_RE.search(title_desc):
            bonus += 20
        penalty = 28 if HEAVY_SENIOR_PENALTY_RE.search(title) else 0
        final_score = max(10, min(100, scored["score"] + bonus - penalty))
        pitch = outbound_automator.generate_pitch({
            "company": job.get("company", ""),
            "title": job.get("title", ""),
            "description": job.get("description", ""),
        })
        selected.append({
            **job,
            "score": final_score,
            "explicit_contract": is_explicit_contract,
            "feasible_fast_cash": bool(FAST_CASH_BOOST_RE.search(title_desc)) and penalty == 0,
            "resume": cls["resume"],
            "pitch": pitch,
        })

    selected.sort(key=lambda x: (x["feasible_fast_cash"], x["explicit_contract"], x["score"]), reverse=True)
    return selected


def run_radar(max_items: int = 25) -> dict[str, Any]:
    fetchers = [fetch_remotive, fetch_remoteok, fetch_jobicy, fetch_himalayas, fetch_weworkremotely]
    raw_jobs: list[dict[str, Any]] = []
    source_stats: dict[str, str] = {}

    with ThreadPoolExecutor(max_workers=5) as pool:
        fut_map = {pool.submit(fn): fn.__name__ for fn in fetchers}
        for fut in as_completed(fut_map):
            name = fut_map[fut]
            try:
                rows = fut.result()
                raw_jobs.extend(rows)
                source_stats[name] = f"ok ({len(rows)})"
            except Exception as exc:
                source_stats[name] = f"error ({exc})"

    ranked = filter_and_score(raw_jobs)[:max_items]
    write_markdown_report(ranked, source_stats, len(raw_jobs))
    return {"raw_count": len(raw_jobs), "matched_count": len(ranked), "sources": source_stats, "output": str(OUTPUT_MD)}


def write_markdown_report(items: list[dict[str, Any]], source_stats: dict[str, str], raw_count: int) -> None:
    lines = [
        f"# Radar Remoto Multi-Plataforma — {datetime.now().strftime('%d/%m/%Y %H:%M')}",
        f"- **Fontes consultadas:** {', '.join(f'`{k}`: {v}' for k, v in source_stats.items())}",
        f"- **Bruto coletado:** {raw_count} | **Aprovadas (Worldwide/LATAM/Brazil + Stack + Compliance):** {len(items)}",
        "",
        "| # | Fonte | Empresa | Vaga | Tipo / Modalidade | Região | Score | Link |",
        "| :---: | :--- | :--- | :--- | :--- | :--- | :---: | :--- |",
    ]
    for i, it in enumerate(items, 1):
        badge = "Contractor/Freelance" if it["explicit_contract"] else (it["job_type"] or "Remote")
        lines.append(
            f"| {i} | {it['source']} | {it['company']} | {it['title']} | {badge} | {it['location']} | {it['score']}/100 | [Aplicar]({it['url']}) |"
        )

    if items:
        lines.extend(["", "## Pitches Prontos (Top 5)", ""])
        for i, it in enumerate(items[:5], 1):
            lines.extend([
                f"### {i}. {it['company']} — {it['title']} (`{it['resume']}`)",
                f"**Link:** {it['url']}",
                "```text",
                it["pitch"],
                "```",
                "",
            ])

    OUTPUT_MD.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    summary = run_radar()
    print(json.dumps(summary, ensure_ascii=False, indent=2))
