#!/usr/bin/env python3
"""
Generate a live markdown dashboard for demo/judging.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import requests


BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent

BRONZE_DIR = PROJECT_ROOT / "Bronze_Tier"
SILVER_DIR = PROJECT_ROOT / "Silver_Tier"
SOCIAL_DIR = BASE_DIR / "Social_Manager"
LOGS_DIR = BASE_DIR / "logs"
BRIEFINGS_DIR = BASE_DIR / "briefings"

DASHBOARD_FILES = [
    BASE_DIR / "dashboard_gold.md",
    BASE_DIR / "dashboard.md",
]
MCP_SERVER_URL = "http://localhost:3001"


def _safe_count(path: Path, pattern: str = "*.md") -> int:
    if not path.exists():
        return 0
    return len(list(path.glob(pattern)))


def _read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _latest_file(path: Path, pattern: str):
    files = sorted(path.glob(pattern), key=lambda p: p.stat().st_mtime, reverse=True)
    return files[0] if files else None


def _get_odoo_health() -> dict:
    try:
        resp = requests.get(f"{MCP_SERVER_URL}/health", timeout=4)
        if resp.status_code == 200:
            return resp.json()
    except Exception:
        pass
    return {"status": "unreachable", "odoo_connected": False}


def _latest_social_events(limit=5):
    log_file = SOCIAL_DIR / "Logs" / f"{datetime.now().strftime('%Y-%m-%d')}_orchestrator.json"
    data = _read_json(log_file)
    events = data.get("events", [])
    return events[-limit:]


def _latest_autonomous_events(limit=5):
    log_file = LOGS_DIR / f"{datetime.now().strftime('%Y-%m-%d')}_autonomous.json"
    data = _read_json(log_file)
    actions = data.get("actions", [])
    return actions[-limit:]


def _latest_ceo_log():
    return _read_json(LOGS_DIR / f"ceo_briefing_{datetime.now().strftime('%Y-%m-%d')}.json")


def render_dashboard() -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    odoo = _get_odoo_health()

    bronze_needs = _safe_count(BRONZE_DIR / "needs_action")
    silver_pending = _safe_count(SILVER_DIR / "pending_approval")
    silver_approved = _safe_count(SILVER_DIR / "approved")
    silver_done = _safe_count(SILVER_DIR / "done")
    social_approved = _safe_count(SOCIAL_DIR / "Approved")
    social_pending = _safe_count(SOCIAL_DIR / "Pending_Approval")
    social_done = _safe_count(SOCIAL_DIR / "Done")

    latest_briefing = _latest_file(BRIEFINGS_DIR, "*_CEO_Briefing.md")
    ceo_log = _latest_ceo_log()
    tx_count = ceo_log.get("transaction_count", 0)

    social_events = _latest_social_events(limit=5)
    auto_events = _latest_autonomous_events(limit=5)

    def row(k, v):
        return f"| {k} | {v} |"

    lines = []
    lines.append("# AI Employee Live Dashboard (Gold Tier)")
    lines.append("")
    lines.append(f"**Last Updated:** {now}")
    lines.append("")
    lines.append("## Executive Status")
    lines.append("")
    lines.append("| Metric | Value |")
    lines.append("|---|---|")
    lines.append(row("Odoo MCP Health", odoo.get("status", "unknown")))
    lines.append(row("Odoo Connected", str(odoo.get("odoo_connected", False))))
    lines.append(row("Audited Posted Transactions", str(tx_count)))
    lines.append(row("Latest CEO Briefing", latest_briefing.name if latest_briefing else "none"))
    lines.append("")
    lines.append("## Workflow Queues")
    lines.append("")
    lines.append("| Queue | Count |")
    lines.append("|---|---|")
    lines.append(row("Bronze needs_action", bronze_needs))
    lines.append(row("Silver pending_approval", silver_pending))
    lines.append(row("Silver approved", silver_approved))
    lines.append(row("Silver done", silver_done))
    lines.append(row("Social Approved", social_approved))
    lines.append(row("Social Pending_Approval", social_pending))
    lines.append(row("Social Done", social_done))
    lines.append("")
    lines.append("## Recent Social Events")
    lines.append("")
    if not social_events:
        lines.append("- No social events logged today.")
    else:
        for e in social_events:
            lines.append(f"- `{e.get('timestamp','')}` {e.get('file','')} -> **{e.get('status','')}**")
    lines.append("")
    lines.append("## Recent Autonomous Actions")
    lines.append("")
    if not auto_events:
        lines.append("- No autonomous actions logged today.")
    else:
        for e in auto_events:
            lines.append(
                f"- `{e.get('timestamp','')}` {e.get('action','')} `{e.get('file','')}` -> **{e.get('status','')}**"
            )
    lines.append("")
    lines.append("## Human Approval Rule")
    lines.append("")
    lines.append("- Human action allowed: move files `pending_approval/` -> `approved/`.")
    lines.append("- Everything after approval runs automatically.")
    lines.append("")
    return "\n".join(lines) + "\n"


def update_dashboard() -> Path:
    content = render_dashboard()
    for dashboard_file in DASHBOARD_FILES:
        dashboard_file.write_text(content, encoding="utf-8")
    return DASHBOARD_FILES[0]


if __name__ == "__main__":
    path = update_dashboard()
    print(path)
