"""
Master Agent Telemetry & Command Dashboard (D:\\agentes\\scripts_autonomos\\master_status.py).
Provides instant (<0.5s) state awareness: micro1 interview deadlines, tracker counts,
resume desktop/workspace sync status, and top remote contractor opportunities.
"""

from __future__ import annotations

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT_DIR = Path(r"D:\agentes")
TRACKER_PATH = ROOT_DIR / "workspace" / "applications_tracker.md"
OPPS_PATH = ROOT_DIR / "workspace" / "remote_opportunities_today.md"
RESUME_SRC = ROOT_DIR / "workspace" / "Resume_Joao_Victor_Afonso_Pessoa_EN.pdf"


def parse_micro1_deadlines(tracker_text: str, now: datetime | None = None) -> list[dict[str, str]]:
    now = now or datetime.now()
    deadlines = []
    pattern = re.compile(
        r"\|\s*([^|\n]+?)\s*\|\s*([^|\n]*\$\d+[^|\n]*)\|\s*[^|\n]+\|\s*(\d{2}/\d{2}/\d{4}\s+\d{2}:\d{2})\s*\|"
    )
    for match in pattern.finditer(tracker_text):
        role, pay, dt_str = match.group(1).strip(), match.group(2).strip(), match.group(3).strip()
        try:
            due = datetime.strptime(dt_str, "%d/%m/%Y %H:%M")
            hours_left = round((due - now).total_seconds() / 3600.0, 1)
        except ValueError:
            hours_left = -1.0
        deadlines.append({
            "role": role,
            "pay": pay,
            "due": dt_str,
            "hours_left": str(hours_left),
        })
    return deadlines


def collect_status(now: datetime | None = None) -> dict:
    now = now or datetime.now()
    tracker_text = TRACKER_PATH.read_text(encoding="utf-8") if TRACKER_PATH.exists() else ""
    opps_text = OPPS_PATH.read_text(encoding="utf-8") if OPPS_PATH.exists() else ""

    desktop = Path(os.path.join(os.path.expanduser("~"), "OneDrive", "Documentos", "Desktop"))
    if not desktop.exists():
        desktop = Path(os.path.join(os.path.expanduser("~"), "Desktop"))
    desktop_resume = desktop / "Resume_Joao_Victor_Afonso_Pessoa_EN.pdf"

    linkedin_match = re.search(r"\*\*(\d+)\s+candidaturas enviadas\*\*", tracker_text)
    radar_match = re.search(r"\*\*Aprovadas[^:]*:\*\*\s*(\d+)", opps_text)

    return {
        "generated_at": now.strftime("%Y-%m-%d %H:%M:%S"),
        "micro1_pending_interviews": parse_micro1_deadlines(tracker_text, now=now),
        "linkedin_applied_count": int(linkedin_match.group(1)) if linkedin_match else 0,
        "remote_radar_matched_count": int(radar_match.group(1)) if radar_match else 0,
        "resume_workspace_exists": RESUME_SRC.exists(),
        "resume_desktop_exists": desktop_resume.exists(),
    }


if __name__ == "__main__":
    print(json.dumps(collect_status(), ensure_ascii=False, indent=2))
