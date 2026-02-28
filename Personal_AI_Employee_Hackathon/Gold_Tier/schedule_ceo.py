#!/usr/bin/env python3
"""
Autonomous CEO briefing scheduler.

Schedules:
- Test mode: every 5 minutes (default ON for hackathon validation)
- Production mode: every Monday at 08:00
"""

import json
import os
import time
from datetime import datetime, timedelta
from pathlib import Path
from xmlrpc import client as xmlrpc_client

import requests
import schedule
from dotenv import load_dotenv

try:
    from update_dashboard import update_dashboard
except ModuleNotFoundError:
    from .update_dashboard import update_dashboard

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
BRIEFINGS_DIR = BASE_DIR / "briefings"
LOGS_DIR = BASE_DIR / "logs"
BRIEFINGS_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)

MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:3001")
ODOO_URL = os.getenv("ODOO_URL", "http://localhost:8069")
ODOO_DB = os.getenv("ODOO_DB", "")
ODOO_USERNAME = os.getenv("ODOO_USERNAME", "")
ODOO_PASSWORD = os.getenv("ODOO_PASSWORD", "")
ENABLE_TEST_5_MIN = os.getenv("CEO_BRIEFING_TEST_MODE", "true").lower() == "true"
WEEKLY_DAY = os.getenv("CEO_BRIEFING_WEEKLY_DAY", "monday").lower()
WEEKLY_TIME = os.getenv("CEO_BRIEFING_WEEKLY_TIME", "08:00")
RALPH_MAX_ITERATIONS = 3


def _week_window():
    now = datetime.now()
    week_start = now - timedelta(days=now.weekday())
    week_end = week_start + timedelta(days=6)
    return week_start.date().isoformat(), week_end.date().isoformat()


def _post_json(url, payload, timeout=12):
    try:
        resp = requests.post(
            url,
            headers={"Content-Type": "application/json", "Accept": "application/json, text/event-stream"},
            json=payload,
            timeout=timeout,
        )
        if resp.status_code != 200:
            return {}
        return resp.json()
    except Exception:
        return {}


def fetch_odoo_audit():
    health = {}
    transactions = {}
    partners = {}

    try:
        health_resp = requests.get(f"{MCP_SERVER_URL}/health", timeout=8)
        if health_resp.status_code == 200:
            health = health_resp.json()
    except Exception:
        health = {"status": "unreachable"}

    # Prefer direct invoke endpoint (no MCP handshake requirement).
    transactions = _post_json(
        f"{MCP_SERVER_URL}/invoke",
        {"name": "read_transactions", "arguments": {"limit": 100, "state": "posted"}},
    )

    # Backward compatibility: if direct invoke not available, try MCP style endpoint.
    if not transactions or not transactions.get("success", False):
        transactions = _post_json(
        f"{MCP_SERVER_URL}/mcp",
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/invoke",
            "params": {"name": "read_transactions", "arguments": {"limit": 100, "state": "posted"}},
        },
        )

    partners = _post_json(
        f"{MCP_SERVER_URL}/invoke",
        {"name": "get_partner_info", "arguments": {}},
    )
    if not partners or not partners.get("success", False):
        partners = _post_json(
        f"{MCP_SERVER_URL}/mcp",
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/invoke",
            "params": {"name": "get_partner_info", "arguments": {}},
        },
        )

    # Fallback path: direct XML-RPC if MCP is unreachable or returns no usable data.
    if _extract_transactions_count(transactions) == 0:
        fallback = fetch_odoo_direct_xmlrpc()
        if fallback.get("success"):
            transactions = fallback
            if not health:
                health = {"status": "degraded", "reason": "mcp_unavailable_direct_xmlrpc_used"}

    return {"health": health, "transactions": transactions, "partners": partners}


def fetch_odoo_direct_xmlrpc(limit=100):
    if not (ODOO_DB and ODOO_USERNAME and ODOO_PASSWORD):
        return {"success": False, "transactions": [], "error": "missing_odoo_env_credentials"}
    try:
        common = xmlrpc_client.ServerProxy(f"{ODOO_URL}/xmlrpc/2/common")
        uid = common.authenticate(ODOO_DB, ODOO_USERNAME, ODOO_PASSWORD, {})
        if not uid:
            return {"success": False, "transactions": [], "error": "xmlrpc_auth_failed"}
        objects = xmlrpc_client.ServerProxy(f"{ODOO_URL}/xmlrpc/2/object")
        domain = [["state", "=", "posted"]]
        fields = ["id", "name", "date", "state", "amount_total", "ref"]
        rows = objects.execute_kw(
            ODOO_DB,
            uid,
            ODOO_PASSWORD,
            "account.move",
            "search_read",
            [domain],
            {"fields": fields, "limit": limit, "order": "date desc"},
        )
        return {"success": True, "transactions": rows, "count": len(rows), "source": "direct_xmlrpc"}
    except Exception as exc:
        return {"success": False, "transactions": [], "error": str(exc), "source": "direct_xmlrpc"}


def _extract_transactions_count(raw):
    # Supports typical MCP shapes without hard-coding one schema.
    if not raw:
        return 0
    if raw.get("success") and isinstance(raw.get("transactions"), list):
        return len(raw["transactions"])
    result = raw.get("result", raw)
    content = result.get("content", [])
    if isinstance(content, list):
        return len(content)
    if isinstance(content, dict):
        return len(content.keys())
    return 0


def scan_ops_state():
    bronze_done = BASE_DIR.parent / "Bronze_Tier" / "done"
    silver_done = BASE_DIR.parent / "Silver_Tier" / "done"
    silver_pending = BASE_DIR.parent / "Silver_Tier" / "pending_approval"
    social_done = BASE_DIR / "Social_Manager" / "Done"
    social_approved = BASE_DIR / "Social_Manager" / "Approved"

    return {
        "bronze_done": len(list(bronze_done.glob("*.md"))) if bronze_done.exists() else 0,
        "silver_done": len(list(silver_done.glob("*.md"))) if silver_done.exists() else 0,
        "silver_pending_approval": len(list(silver_pending.glob("*.md"))) if silver_pending.exists() else 0,
        "social_done": len(list(social_done.glob("*.md"))) if social_done.exists() else 0,
        "social_approved_queue": len(list(social_approved.glob("*.md"))) if social_approved.exists() else 0,
    }


def _build_briefing_markdown(context):
    health = context["odoo"]["health"]
    tx_count = context["tx_count"]
    ops = context["ops"]

    return f"""# Monday Morning CEO Briefing

**Generated:** {context["generated_at"]}
**Week:** {context["week_start"]} to {context["week_end"]}

## Executive Summary
- Autonomous pipeline status: {"healthy" if health.get("status") == "healthy" else "degraded"}.
- Posted Odoo transactions audited: {tx_count}.
- Human approval queue (Silver): {ops["silver_pending_approval"]}.
- Social queue waiting in Approved/: {ops["social_approved_queue"]}.

## Odoo Audit Summary
- MCP health: {json.dumps(health)}
- Posted transactions observed: {tx_count}

## Operations Throughput
- Bronze done items: {ops["bronze_done"]}
- Silver done items: {ops["silver_done"]}
- Social posts done: {ops["social_done"]}

## Bottlenecks
- Pending approvals: {ops["silver_pending_approval"]}
- Social approved queue: {ops["social_approved_queue"]}

## Recommendations
1. Keep human approval SLA under 15 minutes.
2. Investigate if Odoo MCP health is not `healthy`.
3. Review any queue growth trend across three consecutive briefings.
"""


def generate_ceo_briefing():
    week_start, week_end = _week_window()
    odoo = fetch_odoo_audit()
    ops = scan_ops_state()
    tx_count = _extract_transactions_count(odoo.get("transactions", {}))

    context = {
        "generated_at": datetime.now().isoformat(),
        "week_start": week_start,
        "week_end": week_end,
        "odoo": odoo,
        "ops": ops,
        "tx_count": tx_count,
    }

    # Ralph loop: iterate until required sections exist.
    content = ""
    for _ in range(RALPH_MAX_ITERATIONS):
        content = _build_briefing_markdown(context)
        required = ["Executive Summary", "Odoo Audit Summary", "Recommendations"]
        if all(section in content for section in required):
            break

    filename = f"{datetime.now().strftime('%Y-%m-%d_%H%M%S')}_CEO_Briefing.md"
    path = BRIEFINGS_DIR / filename
    path.write_text(content, encoding="utf-8")

    log = {
        "timestamp": datetime.now().isoformat(),
        "briefing_file": str(path),
        "odoo_health": odoo.get("health", {}),
        "transaction_count": tx_count,
        "ops_state": ops,
    }
    log_path = LOGS_DIR / f"ceo_briefing_{datetime.now().strftime('%Y-%m-%d')}.json"
    log_path.write_text(json.dumps(log, indent=2), encoding="utf-8")
    print(f"[CEO] Briefing generated: {path}")
    return path


def run_job():
    try:
        generate_ceo_briefing()
        try:
            update_dashboard()
        except Exception:
            pass
    except Exception as exc:
        err_path = LOGS_DIR / f"ceo_briefing_error_{datetime.now().strftime('%Y-%m-%d')}.json"
        err_path.write_text(
            json.dumps({"timestamp": datetime.now().isoformat(), "error": str(exc)}, indent=2),
            encoding="utf-8",
        )
        print(f"[CEO] Error: {exc}")


def _schedule_weekly(day_name: str, at_time: str):
    mapping = {
        "monday": schedule.every().monday,
        "tuesday": schedule.every().tuesday,
        "wednesday": schedule.every().wednesday,
        "thursday": schedule.every().thursday,
        "friday": schedule.every().friday,
        "saturday": schedule.every().saturday,
        "sunday": schedule.every().sunday,
    }
    job = mapping.get(day_name, schedule.every().monday)
    job.at(at_time).do(run_job)


def main():
    print("=" * 72)
    print("CEO Briefing Scheduler (autonomous)")
    print(f"Test schedule every 5 min: {ENABLE_TEST_5_MIN}")
    print(f"Weekly schedule: {WEEKLY_DAY} {WEEKLY_TIME}")
    print("=" * 72)

    if ENABLE_TEST_5_MIN:
        schedule.every(5).minutes.do(run_job)

    _schedule_weekly(WEEKLY_DAY, WEEKLY_TIME)

    # Immediate first run for bootstrap automation.
    run_job()

    while True:
        schedule.run_pending()
        time.sleep(15)


if __name__ == "__main__":
    main()
