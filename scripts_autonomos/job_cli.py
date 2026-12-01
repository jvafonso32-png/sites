"""
Job Hunter Intelligence CLI & Library (D:\\agentes\\scripts_autonomos\\job_cli.py).
Handles deduplication against applications_tracker.md, anti-CLT/onsite classification,
resume language matching, compliance auditing, and subagent prompt compilation.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

ROOT_DIR = Path(r"D:\agentes")
QA_BANK_PATH = ROOT_DIR / "sub_agentes" / "qa_bank.json"
TRACKER_PATH = ROOT_DIR / "workspace" / "applications_tracker.md"
AUTOFILL_JS_PATH = ROOT_DIR / "scripts_autonomos" / "dom_autofill_engine.js"

CLT_REJECT_PATTERNS = [
    r"\bexclusivamente\s+clt\b",
    r"\bregime\s+clt\b",
    r"\bcontrata[çc][ãa]o\s+clt\b",
    r"\bvaga\s+clt\b",
    r"\bfull[- ]time\s+on[- ]site\b",
    r"\b100%\s+presencial\b",
    r"\bon[- ]site\s+only\b",
    r"\btrabalho\s+presencial\b",
    r"\bh[íi]brido\s+em\b",
    r"\bhybrid\s+in\b",
]

FREELANCE_ALLOW_PATTERNS = [
    r"\bfreelance\b",
    r"\bfreelancer\b",
    r"\bcontractor\b",
    r"\bpj\b",
    r"\bpessoa\s+jur[íi]dica\b",
    r"\bb2b\b",
    r"\bhourly\b",
    r"\bpor\s+hora\b",
    r"\bpart[- ]time\b",
    r"\btask[- ]based\b",
    r"\bai\s+trainer\b",
    r"\bcode\s+reviewer\b",
    r"\bcontract\b",
]

ENGLISH_PATTERNS = [
    r"\bremote\b",
    r"\bsoftware\s+engineer\b",
    r"\bengineer\b",
    r"\bdeveloper\b",
    r"\bcontractor\b",
    r"\bfreelance\b",
    r"\bhourly\b",
    r"\bcode\s+reviewer\b",
    r"\bfull[- ]?stack\b",
    r"\bbackend\b",
    r"\bworldwide\b",
    r"\busd\b",
    r"\$\d+",
]

ROI_REJECT_RULES: list[tuple[str, str]] = [
    ("TEACHER_TUTOR_ROLE", r"\b(teacher|professor|tutor|tutoring|instructor|teaching|mentoring\s+students)\b"),
    ("WEBCAM_OR_UNPAID_TEST_TRAP", r"(vetsmith|webcam\s+proctor|proctored\s+(?:live\s+)?coding|unpaid\s+(?:pkt|training|qualification)|100%\s+accuracy\s+or\s+no\s+pay)"),
    ("ANNOTATION_FARM_OR_KYC_TRAP", r"\b(search\s+engine\s+evaluator|audio\s+transcription\s+(?:adjudicator|rater)|data\s+annotation\s+farm|mercor|outlier\.ai|welodata|datacompute|xlairs)\b"),
    ("SENIORITY_EXPERIENCE_MISMATCH", r"\b(senior|sr\.|staff|principal|lead\s+engineer|architect|[3-9]\+\s*years|4\+\s*yrs|5\+\s*yrs)\b"),
]

SOLO_BUILD_SIGNALS = (
    r"\b(landing\s+page|website|web\s+app|react|next\.?js|tailwind|vite|wordpress|webflow|"
    r"chatbot|whatsapp|telegram\s+bot|playwright|web\s+scrap(?:ing|er)|automation|n8n|zapier|rest\s*api|python\s+script)\b"
)


def load_qa_bank(path: Path = QA_BANK_PATH) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def normalize_url_identity(url: str) -> str:
    """Normalize URL ignoring tracking params while preserving path IDs case-insensitively."""
    parsed = urlparse(url.strip())
    clean_path = parsed.path.rstrip("/")
    return f"{parsed.netloc.lower()}{clean_path}".lower()


def is_duplicate_url(url: str, tracker_path: Path = TRACKER_PATH) -> dict[str, Any]:
    if not tracker_path.exists():
        return {"duplicate": False, "matched": None}
    text_lower = tracker_path.read_text(encoding="utf-8").lower()
    norm = normalize_url_identity(url)
    # Match full normalized URL or UUID/candidate token
    if norm and norm in text_lower:
        return {"duplicate": True, "reason": "URL_IN_TRACKER", "normalized": norm}
    uuid_match = re.search(r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})", url.lower())
    if uuid_match and uuid_match.group(1) in text_lower:
        return {"duplicate": True, "reason": "UUID_IN_TRACKER", "normalized": norm}
    return {"duplicate": False, "matched": None, "normalized": norm}


def classify_job(title: str, description: str) -> dict[str, Any]:
    """Enforce strict anti-CLT / anti-onsite filtering and select matching resume & rate."""
    combined = f"{title}\n{description}"
    if re.search(r"weedverso", combined, re.IGNORECASE):
        return {
            "decision": "SANITIZE_WARNING",
            "reason": "Job text/draft references forbidden token",
        }

    has_clt_or_onsite = any(re.search(p, combined, re.IGNORECASE) for p in CLT_REJECT_PATTERNS)
    has_freelance = any(re.search(p, combined, re.IGNORECASE) for p in FREELANCE_ALLOW_PATTERNS)

    if has_clt_or_onsite and not has_freelance:
        return {
            "decision": "REJECT",
            "reason": "CLT_OR_ONSITE_WITHOUT_FREELANCE_OPTION",
            "resume": None,
        }

    is_english = any(re.search(p, combined, re.IGNORECASE) for p in ENGLISH_PATTERNS) and not re.search(
        r"\b(desenvolvedor|engenheiro|vaga|remoto\s+brasil|contrata[çc][ãa]o)\b", combined, re.IGNORECASE
    )
    is_senior = bool(re.search(r"(\$50|\$60|\$80|\$100|senior|sr\.|architect)", combined, re.IGNORECASE))

    return {
        "decision": "ACCEPT",
        "modality": "EXPLICIT_FREELANCE_CONTRACTOR" if has_freelance else "REMOTE_REVIEW_REQUIRED",
        "language": "EN" if is_english else "PT",
        "resume": "Resume_Joao_Victor_Afonso_Pessoa_EN.pdf" if is_english else "Curriculo_Joao_Victor_Afonso_Pessoa.pdf",
        "suggested_rate_usd": "50" if is_senior else "35",
    }


def evaluate_roi_fit(title: str, description: str, url: str = "") -> dict[str, Any]:
    """Apply strict solo-build ROI filter: block KYC/annotation farms, senior bloat, tutors, and webcam traps."""
    base = classify_job(title, description)
    if base["decision"] != "ACCEPT":
        return {"approved": False, "reason": base["reason"], "base": base}

    combined = f"{title}\n{description}\n{url}"
    for reason, pattern in ROI_REJECT_RULES:
        if re.search(pattern, combined, re.IGNORECASE):
            return {"approved": False, "reason": reason, "base": base}

    has_solo_build = bool(re.search(SOLO_BUILD_SIGNALS, combined, re.IGNORECASE))
    if not has_solo_build:
        return {"approved": False, "reason": "NO_SOLO_BUILD_STACK_MATCH", "base": base}

    return {"approved": True, "reason": "HIGH_ROI_SOLO_FIT", "base": base}


def record_application(
    platform: str,
    role: str,
    rate: str,
    status: str,
    url: str,
    tracker_path: Path = TRACKER_PATH,
) -> None:
    """Append an application entry cleanly into applications_tracker.md."""
    timestamp = datetime.now().strftime("%d/%m/%Y %H:%M")
    line = f"| {platform} | {role} | {rate} | {status} ({timestamp}) | {url} |\n"
    content = tracker_path.read_text(encoding="utf-8") if tracker_path.exists() else "# Tracker\n"
    marker = "## 2. Formulários Externos Enviados"
    if marker in content:
        parts = content.split("\n## 3.", 1)
        if len(parts) == 2:
            updated = parts[0].rstrip() + "\n" + line + "\n## 3." + parts[1]
        else:
            updated = content.rstrip() + "\n" + line
    else:
        updated = content.rstrip() + "\n" + line
    tracker_path.write_text(updated, encoding="utf-8")


def validate_workspace() -> dict[str, Any]:
    """Validate cohesion across skills, rules, qa_bank, scripts, and compliance."""
    checks: dict[str, Any] = {"ok": True, "errors": []}

    required_files = [
        ROOT_DIR / "GEMINI.md",
        ROOT_DIR / ".agents" / "skills" / "job-hunter" / "SKILL.md",
        ROOT_DIR / "sub_agentes" / "joao_master_profile.md",
        ROOT_DIR / "sub_agentes" / "doctrine_skills.md",
        QA_BANK_PATH,
        TRACKER_PATH,
        AUTOFILL_JS_PATH,
        ROOT_DIR / "scripts_autonomos" / "sync_resume.ps1",
        ROOT_DIR / "workspace" / "Resume_Joao_Victor_Afonso_Pessoa_EN.pdf",
    ]
    for f in required_files:
        if not f.exists():
            checks["ok"] = False
            checks["errors"].append(f"Missing required file: {f}")

    if QA_BANK_PATH.exists():
        qa = load_qa_bank()
        for key in ("candidate", "compliance", "standard_answers_en", "standard_answers_pt"):
            if key not in qa:
                checks["ok"] = False
                checks["errors"].append(f"qa_bank.json missing top-level key: {key}")
        # Verify official brand never leaks forbidden token in standard answers
        answers_blob = json.dumps(qa.get("standard_answers_en", {})) + json.dumps(qa.get("standard_answers_pt", {}))
        if "weedverso" in answers_blob.lower():
            checks["ok"] = False
            checks["errors"].append("Forbidden token leaked into qa_bank answers")

    skill_path = ROOT_DIR / ".agents" / "skills" / "job-hunter" / "SKILL.md"
    if skill_path.exists():
        skill_text = skill_path.read_text(encoding="utf-8")
        if not (skill_text.startswith("---") and "name: job-hunter" in skill_text):
            checks["ok"] = False
            checks["errors"].append("SKILL.md invalid frontmatter")

    return checks


def main() -> int:
    parser = argparse.ArgumentParser(description="Job Hunter Intelligence CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_check = sub.add_parser("check-url", help="Check if URL is already tracked")
    p_check.add_argument("url")

    p_cls = sub.add_parser("classify", help="Classify job modality and match resume")
    p_cls.add_argument("--title", required=True)
    p_cls.add_argument("--desc", default="")

    p_roi = sub.add_parser("roi-filter", help="Run strict solo-build ROI & anti-waste filter")
    p_roi.add_argument("--title", required=True)
    p_roi.add_argument("--desc", default="")
    p_roi.add_argument("--url", default="")

    sub.add_parser("validate-workspace", help="Run full workspace integrity checks")

    args = parser.parse_args()
    if args.cmd == "check-url":
        print(json.dumps(is_duplicate_url(args.url), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "classify":
        print(json.dumps(classify_job(args.title, args.desc), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "roi-filter":
        print(json.dumps(evaluate_roi_fit(args.title, args.desc, args.url), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "validate-workspace":
        res = validate_workspace()
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["ok"] else 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
