# Personal AI Employee Hackathon 0 (2026)

End-to-end autonomous AI employee pipeline with Bronze, Silver, and Gold tiers.

Core rule:
- Human-in-the-loop is restricted to one action: moving files from `Silver_Tier/pending_approval/` to `Silver_Tier/approved/`.
- After approval, execution is fully automatic.

## 1. What This Project Does

This system watches local folders and Gmail, routes work across tiers, executes actions, and generates CEO reporting.

- Bronze: local file watcher (`drop_folder -> needs_action`)
- Silver: Gmail ingestion + approval queue
- Gold: autonomous routing, social posting orchestration, Odoo audit, CEO briefing scheduler

## 2. Important Folders

- `Bronze_Tier/drop_folder/`: raw input files
- `Bronze_Tier/needs_action/`: Bronze-processed queue
- `Silver_Tier/needs_action/`: Silver incoming tasks (including emails)
- `Silver_Tier/pending_approval/`: waiting for human approval
- `Silver_Tier/approved/`: approved tasks
- `Silver_Tier/done/`: completed tasks
- `Gold_Tier/Social_Manager/Approved/`: social queue
- `Gold_Tier/Social_Manager/Done/`: successful posts
- `Gold_Tier/Social_Manager/Pending_Approval/`: failed/re-approval posts
- `Gold_Tier/briefings/`: CEO briefings
- `Gold_Tier/logs/`: autonomous logs

## 3. Prerequisites

Install:
- Python 3.10+
- Node.js + npm
- Docker Desktop

Verify:
```powershell
python --version
node --version
npm --version
docker --version
docker compose version
```

## 4. Full Startup (All Tiers)

Open separate PowerShell windows and run these commands.

### Step 0: Go to project root

```powershell
Set-Location "C:\Users\laiba\OneDrive\Desktop\Hackathons\Hackathon 0\Personal_AI_Employee_Hackathon"
Get-ChildItem
```

You should see: `Bronze_Tier`, `Silver_Tier`, `Gold_Tier`.

### Step 1: Start Odoo backend (Docker)

```powershell
Set-Location ".\Gold_Tier\odoo"
docker compose up -d
docker ps
```

Expected: `odoo-db-1`, `odoo-web-1`.

### Step 2: Bronze watcher

```powershell
Set-Location "C:\Users\laiba\OneDrive\Desktop\Hackathons\Hackathon 0\Personal_AI_Employee_Hackathon\Bronze_Tier"
python ".\file_system_watcher.py"
```

### Step 3: Silver Gmail watcher

```powershell
Set-Location "C:\Users\laiba\OneDrive\Desktop\Hackathons\Hackathon 0\Personal_AI_Employee_Hackathon\Silver_Tier"
python ".\gmail_watcher.py"
```

### Step 4: Silver MCP email server

```powershell
Set-Location "C:\Users\laiba\OneDrive\Desktop\Hackathons\Hackathon 0\Personal_AI_Employee_Hackathon\Silver_Tier"
node ".\mcp_email_server.js"
```

### Step 5: Gold always-on loop

```powershell
Set-Location "C:\Users\laiba\OneDrive\Desktop\Hackathons\Hackathon 0\Personal_AI_Employee_Hackathon\Gold_Tier"
python ".\always_on_process_loop.py"
```

### Step 6: Gold MCP Odoo server

```powershell
Set-Location "C:\Users\laiba\OneDrive\Desktop\Hackathons\Hackathon 0\Personal_AI_Employee_Hackathon\Gold_Tier"
node ".\mcp_odoo_server.js"
```

### Step 7: Gold CEO scheduler

```powershell
Set-Location "C:\Users\laiba\OneDrive\Desktop\Hackathons\Hackathon 0\Personal_AI_Employee_Hackathon\Gold_Tier"
python ".\schedule_ceo.py"
```

### Step 8: Gold social orchestrator

```powershell
Set-Location "C:\Users\laiba\OneDrive\Desktop\Hackathons\Hackathon 0\Personal_AI_Employee_Hackathon\Gold_Tier\Social_Manager"
python ".\scripts\master_orchestrator.py"
```

If you see `master_orchestrator already running with PID ...`, it is already active. Do not start another copy.

## 5. Health Checks

### Odoo MCP health

```powershell
Invoke-WebRequest http://localhost:3001/health | Select-Object -Expand Content
```

Expected: `"status":"healthy"` and `"odoo_connected":true`.

### Process check (all runtime services)

```powershell
Get-CimInstance Win32_Process | Where-Object {
  $_.Name -in 'python.exe','node.exe' -and
  $_.CommandLine -match 'file_system_watcher.py|gmail_watcher.py|always_on_process_loop.py|schedule_ceo.py|master_orchestrator.py|mcp_email_server.js|mcp_odoo_server.js'
} | Select-Object ProcessId,Name,CommandLine
```

## 6. End-to-End Demo Flow

### A. Create social task in Bronze drop folder

```powershell
Set-Location "C:\Users\laiba\OneDrive\Desktop\Hackathons\Hackathon 0\Personal_AI_Employee_Hackathon\Bronze_Tier\drop_folder"
"Create LinkedIn post: Gold Tier complete!" | Set-Content ".\video_demo_linkedin.md"
```

### B. Wait for pending approval

```powershell
Set-Location "C:\Users\laiba\OneDrive\Desktop\Hackathons\Hackathon 0\Personal_AI_Employee_Hackathon\Silver_Tier\pending_approval"
Get-ChildItem ".\video_demo_linkedin.md"
```

### C. Human-only approval move

```powershell
Move-Item ".\video_demo_linkedin.md" "..\approved\video_demo_linkedin.md"
```

### D. Verify social done

```powershell
Set-Location "C:\Users\laiba\OneDrive\Desktop\Hackathons\Hackathon 0\Personal_AI_Employee_Hackathon\Gold_Tier\Social_Manager\Done"
Get-ChildItem | Sort-Object LastWriteTime -Descending | Select-Object -First 5 Name,LastWriteTime
```

## 7. Gmail Demo (Silver)

1. Send yourself a fresh unread email.
2. Verify generated markdown file:

```powershell
Set-Location "C:\Users\laiba\OneDrive\Desktop\Hackathons\Hackathon 0\Personal_AI_Employee_Hackathon\Silver_Tier\needs_action"
Get-ChildItem ".\email_*.md" | Sort-Object LastWriteTime -Descending | Select-Object -First 5 Name,LastWriteTime
```

## 8. CEO Briefing and Dashboard Proof

### Briefings

```powershell
Set-Location "C:\Users\laiba\OneDrive\Desktop\Hackathons\Hackathon 0\Personal_AI_Employee_Hackathon\Gold_Tier\briefings"
Get-ChildItem "*_CEO_Briefing.md" | Sort-Object LastWriteTime -Descending | Select-Object -First 5 Name,LastWriteTime
```

### Dashboard

```powershell
Set-Location "C:\Users\laiba\OneDrive\Desktop\Hackathons\Hackathon 0\Personal_AI_Employee_Hackathon\Gold_Tier"
Get-Content ".\dashboard.md" -TotalCount 60
```

## 9. Common Errors and Fixes

### Error: `Cannot find path ... Bronze_Tier`
Cause: wrong folder.
Fix:
```powershell
Set-Location "C:\Users\laiba\OneDrive\Desktop\Hackathons\Hackathon 0\Personal_AI_Employee_Hackathon"
```

### Error: `can't open file ...file_system_watcher.py`
Cause: wrong working directory.
Fix:
```powershell
Set-Location ".\Bronze_Tier"
python ".\file_system_watcher.py"
```

### Error: `master_orchestrator already running`
Cause: duplicate launch attempt.
Fix: keep existing instance; do not start second one.

### Odoo health refused on port 3001
Cause: `mcp_odoo_server.js` not running.
Fix: rerun Gold Step 6.

### Gmail OAuth invalid_grant
Watcher supports non-interactive IMAP fallback.
Ensure `Shared/.env` contains:
- `GMAIL_USER`
- `GMAIL_APP_PASSWORD`

## 10. Demo Closing Proof Commands

```powershell
docker ps
Get-ChildItem "C:\Users\laiba\OneDrive\Desktop\Hackathons\Hackathon 0\Personal_AI_Employee_Hackathon\Silver_Tier\done" | Sort-Object LastWriteTime -Descending | Select-Object -First 5 Name,LastWriteTime
Get-ChildItem "C:\Users\laiba\OneDrive\Desktop\Hackathons\Hackathon 0\Personal_AI_Employee_Hackathon\Gold_Tier\Social_Manager\Done" | Sort-Object LastWriteTime -Descending | Select-Object -First 5 Name,LastWriteTime
Get-ChildItem "C:\Users\laiba\OneDrive\Desktop\Hackathons\Hackathon 0\Personal_AI_Employee_Hackathon\Gold_Tier\briefings" | Sort-Object LastWriteTime -Descending | Select-Object -First 5 Name,LastWriteTime
```

