# Personal AI Employee Hackathon 0 (2026)

End-to-end autonomous AI employee pipeline with Bronze, Silver, and Gold tiers.

Core rule:
- Human-in-the-loop is restricted to one action: moving files from `pending_approval/` to `approved/`.
- After approval, execution is fully automatic.

## What This Project Does

This system continuously monitors business inputs (files, email, and operational queues), routes work through tiered automation, and executes real actions:
- Detects new tasks from local folders and Gmail.
- Classifies and routes tasks to auto-process or approval-gated flow.
- Auto-routes approved social posts to LinkedIn posting orchestrator.
- Runs MCP servers for email and Odoo ERP operations.
- Generates autonomous CEO briefings on schedule.
- Logs actions and outcomes for traceability.

## Tier Overview

### Bronze Tier (Local-first file automation)
- Watches `Bronze_Tier/drop_folder/`.
- Moves actionable files into workflow processing.
- Maintains local markdown-based memory and ops context.
- Key script: `Bronze_Tier/file_system_watcher.py`.

### Silver Tier (Multi-channel + approval gate)
- Gmail watcher ingests incoming items.
- MCP email server enables automated email actions.
- Approval gating via folder move:
  - `Silver_Tier/pending_approval/` -> `Silver_Tier/approved/`.
- Key scripts:
  - `Silver_Tier/gmail_watcher.py`
  - `Silver_Tier/mcp_email_server.js`
  - `Silver_Tier/process_loop.py` (batch processor)

### Gold Tier (Full autonomy + executive intelligence)
- Always-on autonomous processor across Bronze/Silver queues.
- Social orchestrator auto-posts approved LinkedIn content.
- Odoo MCP integration for finance/audit reads and actions.
- CEO briefing scheduler:
  - test mode every 5 minutes
  - weekly Monday briefing schedule
- Key scripts:
  - `Gold_Tier/always_on_process_loop.py`
  - `Gold_Tier/Social_Manager/scripts/master_orchestrator.py`
  - `Gold_Tier/Social_Manager/scripts/social_media_executor_v2.py`
  - `Gold_Tier/mcp_odoo_server.js`
  - `Gold_Tier/schedule_ceo.py`

## System Architecture (How It Works)

1. Input ingestion:
- Bronze watcher reads local file drops.
- Silver Gmail watcher reads email inputs.

2. Autonomous processing:
- Gold always-on loop scans `needs_action/`.
- Uses iterative retry logic ("Ralph loop") for robustness.
- Sensitive/social actions are routed to `pending_approval/`.

3. Human approval (only step):
- Human moves file from `pending_approval/` to `approved/`.

4. Automatic execution:
- Gold loop detects approved social items and routes to `Gold_Tier/Social_Manager/Approved/`.
- Social orchestrator posts to LinkedIn automatically.
- Success -> `Done/`, failures -> `Pending_Approval/` with error note.

5. Executive reporting:
- Odoo MCP provides transaction visibility.
- CEO scheduler auto-generates markdown briefings in `Gold_Tier/briefings/`.

## Local Memory and Dashboard

This project uses local markdown as memory/ops state:
- `dashboard.md`
- `company_handbook.md`
- `skills/*.md`

Obsidian can be used optionally, but the system itself works directly on local markdown files.

## Folder Map (Important)

- `Bronze_Tier/drop_folder/`: raw local inputs
- `Bronze_Tier/needs_action/`: queued tasks
- `Silver_Tier/pending_approval/`: waiting for human approval
- `Silver_Tier/approved/`: approved for automatic execution
- `Silver_Tier/done/`: completed tasks
- `Gold_Tier/Social_Manager/Approved/`: auto-post queue
- `Gold_Tier/Social_Manager/Done/`: successfully posted
- `Gold_Tier/Social_Manager/Pending_Approval/`: posting failures for re-approval
- `Gold_Tier/briefings/`: generated CEO reports
- `Gold_Tier/logs/`: autonomous logs and run history

## Run Commands (Autonomous Startup)

Open separate terminals and run:

1. Bronze watcher
```powershell
cd Bronze_Tier
python file_system_watcher.py
```

2. Silver Gmail watcher
```powershell
cd Silver_Tier
python gmail_watcher.py
```

3. Silver MCP email server
```powershell
cd Silver_Tier
node mcp_email_server.js
```

4. Gold always-on loop
```powershell
cd Gold_Tier
python always_on_process_loop.py
```

5. Gold Odoo MCP server
```powershell
cd Gold_Tier
node mcp_odoo_server.js
```

6. Gold CEO scheduler
```powershell
cd Gold_Tier
python schedule_ceo.py
```

7. Gold social orchestrator
```powershell
cd Gold_Tier/Social_Manager
python scripts/master_orchestrator.py
```

## Comprehensive Start Order (Recommended)

From project root `Personal_AI_Employee_Hackathon`, start in this order:

1. Odoo backend (Docker)
```powershell
cd Gold_Tier/odoo
docker compose up -d
```

2. Bronze watcher
```powershell
cd Bronze_Tier
python file_system_watcher.py
```

3. Silver services
```powershell
cd Silver_Tier
python gmail_watcher.py
node mcp_email_server.js
```

4. Gold services
```powershell
cd Gold_Tier
node mcp_odoo_server.js
python always_on_process_loop.py
python schedule_ceo.py
```

5. Social posting orchestrator
```powershell
cd Gold_Tier/Social_Manager
python scripts/master_orchestrator.py
```

## Quick Verification Checklist

1. Odoo health
```powershell
curl http://localhost:3001/health
```
Expected: `status=healthy`, `odoo_connected=true`

2. End-to-end smoke flow
- Drop one `.md` task in `Bronze_Tier/drop_folder/`
- Wait for `Silver_Tier/pending_approval/`
- Move file to `Silver_Tier/approved/`
- Confirm social post file reaches `Gold_Tier/Social_Manager/Done/`

3. CEO briefing generation
- Confirm new file in `Gold_Tier/briefings/`
- Confirm `Gold_Tier/logs/ceo_briefing_YYYY-MM-DD.json` updates

4. Dashboard refresh
- Open `Gold_Tier/dashboard_gold.md`
- Verify `Last Updated` changes and counts refresh

## Troubleshooting

### Gmail watcher exits with `invalid_grant`

Cause: Google OAuth token expired/revoked.

Fix:
```powershell
# delete old token from any existing location
del Silver_Tier\token.json
del Shared\token.json
del ..\token.json

# then re-run watcher and complete Google login once
cd Silver_Tier
python gmail_watcher.py
```

After first successful login, watcher runs normally with saved token.

## Environment Requirements

Set in `Gold_Tier/.env`:
- `ANTHROPIC_API_KEY`
- `LINKEDIN_EMAIL`
- `LINKEDIN_PASSWORD`
- `ODOO_URL`
- `ODOO_DB`
- `ODOO_USERNAME`
- `ODOO_PASSWORD`
- `MCP_SERVER_PORT` (default `3001`)

## Autonomous Test Flow

1. Drop a task file in `Bronze_Tier/drop_folder/`.
2. Wait for automatic routing to `Silver_Tier/pending_approval/` (for sensitive/social tasks).
3. Move file to `Silver_Tier/approved/` (human-only step).
4. System auto-routes and executes:
   - social -> LinkedIn post orchestrator
   - finance/audit -> Odoo data pipeline
5. Verify outputs:
   - posted files in `Gold_Tier/Social_Manager/Done/`
   - briefings in `Gold_Tier/briefings/`
   - logs in `Gold_Tier/logs/`

## Current Outcome

Project is implemented as a practical autonomous operations stack with:
- local-first event watchers
- approval-gated execution
- automated social posting
- Odoo-based audit access
- autonomous CEO briefings

This repository is demo-ready for a Personal AI Employee workflow where only approval moves are manual.
