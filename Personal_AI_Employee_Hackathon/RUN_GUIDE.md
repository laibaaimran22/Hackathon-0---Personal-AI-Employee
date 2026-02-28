# 🚀 Personal AI Employee Hackathon - Complete Run Guide

**Project Path**: `C:\Users\laiba\OneDrive\Desktop\Hackathons\Hackathon 0\Personal_AI_Employee_Hackathon`

**Last Updated**: 2026-02-20

---

## 📋 Quick Start

### Prerequisites Check
```bash
# Check Python
python --version

# Check Node.js
node --version

# Check npm
npm --version
```

---

## 🥉 BRONZE TIER - File System Automation

### What It Does
- Monitors `drop_folder/` for new files
- Automatically moves files to `needs_action/` with metadata
- Processes files and moves to `done/` when complete

### Setup
```bash
cd C:\Users\laiba\OneDrive\Desktop\Hackathons\Hackathon 0\Personal_AI_Employee_Hackathon\Bronze_Tier

# Install dependencies (if needed)
pip install watchdog
```

### Run Commands

#### Option 1: Start File System Watcher
```bash
cd Bronze_Tier
python file_system_watcher.py
```
**What happens**: Watches drop_folder/ continuously. Press `Ctrl+C` to stop.

#### Option 2: Test the Workflow
```bash
# 1. Create a test file
echo "Test content" > drop_folder/test.txt

# 2. Wait 5 seconds (watcher runs every 5 seconds)

# 3. Check needs_action folder
dir needs_action

# 4. You should see:
#    - test.txt
#    - FILE_test.txt.md (metadata)
```

#### Option 3: Manual Processing
```bash
# If watcher isn't running, manually copy file
copy drop_folder\myfile.md needs_action\myfile.md

# Create metadata file manually (optional)
# Then move to done when processed
move needs_action\myfile.md done\myfile.md
```

### Verify Bronze Tier
```bash
# Check all folders exist
dir Bronze_Tier

# Expected folders:
# - drop_folder/
# - needs_action/
# - done/
# - inbox/
# - skills/

# Check skills exist
dir Bronze_Tier\skills

# Expected files:
# - read_file.md
# - process_action.md
# - human_approval.md
# - enhanced_reasoning.md
# - auto_linkedin_post.md
```

---

## 🥈 SILVER TIER - Multi-Channel Automation

### What It Does
- Gmail watcher monitors emails
- LinkedIn poster auto-posts content
- MCP email server for sending emails
- Human approval workflow for sensitive tasks

### Setup
```bash
cd C:\Users\laiba\OneDrive\Desktop\Hackathons\Hackathon 0\Personal_AI_Employee_Hackathon\Silver_Tier

# Install Python dependencies
pip install google-api-python-client google-auth google-auth-oauthlib google-auth-httplib2
pip install playwright python-dotenv
pip install schedule

# Install Node.js dependencies (for MCP server)
npm install @modelcontextprotocol/sdk nodemailer
```

### Run Commands

#### 1. Gmail Watcher
```bash
cd Silver_Tier

# First run - authenticate with Google
python gmail_watcher.py

# Follow the browser prompts to authenticate
# Token will be saved to token.json
```

**What happens**: Monitors Gmail for unread emails, creates .md files in needs_action/

#### 2. LinkedIn Poster
```bash
cd Silver_Tier

# Test LinkedIn poster (dry run)
python linkedin_poster.py "Test post from AI Employee"

# Or scan needs_action for post_linkedin keyword
python linkedin_poster.py --scan
```

**What happens**: Posts to LinkedIn automatically or from needs_action triggers

#### 3. MCP Email Server
```bash
cd Silver_Tier

# Start MCP email server
node mcp_email_server.js
```

**What happens**: Runs on stdio, ready to send emails via MCP protocol

#### 4. Process Loop
```bash
cd Silver_Tier

# Run processing loop
python process_loop.py
```

**What happens**: Processes needs_action/ items with enhanced reasoning

### Verify Silver Tier
```bash
# Check all files exist
dir Silver_Tier\*.py
dir Silver_Tier\*.js

# Expected:
# - gmail_watcher.py
# - linkedin_poster.py
# - process_loop.py
# - mcp_email_server.js

# Check folders
dir Silver_Tier\pending_approval
dir Silver_Tier\approved
dir Silver_Tier\logs
```

---

## 🥇 GOLD TIER - Full Autonomy + CEO Briefing

### What It Does
- Odoo ERP integration for bank audits
- Autonomous CEO Briefing every Monday morning
- Self-evolution (auto-generates skills from failures)
- Audit logging for all actions
- Long-horizon planning with dependencies

### Setup
```bash
cd C:\Users\laiba\OneDrive\Desktop\Hackathons\Hackathon 0\Personal_AI_Employee_Hackathon\Gold_Tier

# Install Python dependencies
pip install schedule anthropic python-dotenv requests

# Install Node.js dependencies (for MCP Odoo server)
npm install @modelcontextprotocol/sdk xmlrpc express dotenv
```

### Run Commands

#### 1. MCP Odoo Server (REQUIRED FIRST)
```bash
cd Gold_Tier

# Start Odoo MCP server
node mcp_odoo_server.js
```

**What happens**: 
- Runs on port 3001
- Connects to Odoo ERP
- Provides tools: read_transactions, create_invoice, get_partner_info

**Verify it's running**:
```bash
# Open new terminal
curl http://localhost:3001/health
```

**Expected output**:
```json
{
  "status": "healthy",
  "odoo_connected": true,
  "database": "laiba-ai-employee-hackathon"
}
```

#### 2. Audit Logger (Test)
```bash
cd Gold_Tier

# Test audit logger
python -c "from audit_logger import AuditLogger; log = AuditLogger(); log.log_success(action='test', details='Test entry')"
```

**What happens**: Creates/updates logs/YYYY-MM-DD.json

#### 3. Self-Evolution Engine (Test)
```bash
cd Gold_Tier

# Test self-evolution (simulate 3 failures)
python -c "from self_evolution import SelfEvolutionEngine; e = SelfEvolutionEngine(); [e.record_failure('test_task', 'Error '+str(i)) for i in range(3)]"
```

**What happens**: After 3 failures, generates `skills/auto_test_task.md`

#### 4. CEO Briefing Scheduler
```bash
cd Gold_Tier

# Run CEO briefing manually (for demo)
python schedule_ceo.py

# Or it runs automatically every Sunday at 10 PM
```

**What happens**: 
- Reads Odoo transactions
- Analyzes logs and tasks
- Generates briefing in briefings/YYYY-MM-DD_CEO_Briefing.md

#### 5. Test Odoo Connection
```bash
cd Gold_Tier

# Run Odoo connection test
node test_mcp_odoo.js
```

**What happens**: Tests authentication and reads sample data from Odoo

### Verify Gold Tier
```bash
# Check all files exist
dir Gold_Tier\*.py
dir Gold_Tier\*.js

# Expected:
# - audit_logger.py
# - self_evolution.py
# - schedule_ceo.py
# - mcp_odoo_server.js
# - test_mcp_odoo.js

# Check folders
dir Gold_Tier\briefings
dir Gold_Tier\logs

# Check skills
dir Gold_Tier\skills
```

---

## 🎯 COMPLETE DEMO FLOW

### Step-by-Step Demo (10 minutes)

```bash
# 1. Bronze Tier Demo (2 min)
cd Personal_AI_Employee_Hackathon\Bronze_Tier
echo "Demo test file" > drop_folder\demo.txt
python file_system_watcher.py
# Wait 5 seconds, then Ctrl+C
dir needs_action
dir done

# 2. Silver Tier Demo (3 min)
cd ..\Silver_Tier
python -c "import gmail_watcher; print('[OK] Gmail Watcher ready')"
python -c "import linkedin_poster; print('[OK] LinkedIn Poster ready')"
node --check mcp_email_server.js
echo "[OK] MCP Email Server syntax valid"

# 3. Gold Tier Demo (5 min)
cd ..\Gold_Tier

# Start Odoo MCP server (in background)
start /min node mcp_odoo_server.js

# Wait for server to start
timeout /t 5 /nobreak

# Test Odoo connection
node test_mcp_odoo.js

# Test audit logger
python -c "from audit_logger import AuditLogger; log = AuditLogger(); log.log_success(action='demo', details='Demo entry')"

# Test self-evolution
python -c "from self_evolution import SelfEvolutionEngine; e = SelfEvolutionEngine(); [e.record_failure('demo', 'Error '+str(i)) for i in range(3)]"

# Show generated skill
type skills\auto_demo.md

# Show audit log
type logs\%date:~-4,4%-%date:~-7,2%-%date:~-10,2%.json
```

---

## 📊 TIER COMPARISON

| Feature | Bronze | Silver | Gold |
|---------|--------|--------|------|
| File Watcher | ✅ | ✅ | ✅ |
| Gmail Watcher | ❌ | ✅ | ✅ |
| LinkedIn Poster | ❌ | ✅ | ✅ |
| MCP Email | ❌ | ✅ | ✅ |
| MCP Odoo | ❌ | ❌ | ✅ |
| CEO Briefing | ❌ | ❌ | ✅ |
| Self-Evolution | ❌ | ❌ | ✅ |
| Audit Logging | ❌ | ❌ | ✅ |
| Auto Skill Gen | ❌ | ❌ | ✅ |

---

## 🔧 TROUBLESHOOTING

### File System Watcher Not Working
```bash
# Check if watchdog is installed
pip show watchdog

# If not installed
pip install watchdog

# Run watcher manually
python file_system_watcher.py
```

### Odoo MCP Server Won't Start
```bash
# Check if port 3001 is in use
netstat -ano | findstr :3001

# Kill the process if needed
taskkill /F /PID <PID>

# Check .env file has correct credentials
type .env

# Restart server
node mcp_odoo_server.js
```

### Self-Evolution Not Generating Skills
```bash
# Check failure count
type logs\failure_tracking.json

# Need 3 failures to trigger
python -c "from self_evolution import SelfEvolutionEngine; e = SelfEvolutionEngine(); e.record_failure('test', 'error')"
```

### CEO Briefing Not Generating
```bash
# Run manually
python schedule_ceo.py

# Check if briefings folder exists
dir briefings

# Check Odoo connection first
curl http://localhost:3001/health
```

---

## 📝 IMPORTANT FILES REFERENCE

### Configuration Files
| File | Location | Purpose |
|------|----------|---------|
| `.env` | Gold_Tier/ | Odoo & API credentials |
| `token.json` | Root/ | Gmail OAuth token |
| `package.json` | Each tier/ | Node.js dependencies |

### Key Scripts
| Script | Tier | Purpose |
|--------|------|---------|
| `file_system_watcher.py` | Bronze | Monitor drop_folder |
| `gmail_watcher.py` | Silver | Monitor Gmail |
| `linkedin_poster.py` | Silver | Auto-post LinkedIn |
| `mcp_email_server.js` | Silver | Email MCP server |
| `mcp_odoo_server.js` | Gold | Odoo MCP server |
| `audit_logger.py` | Gold | Log all actions |
| `self_evolution.py` | Gold | Auto-generate skills |
| `schedule_ceo.py` | Gold | CEO briefing scheduler |

### Key Skills
| Skill | Tier | Purpose |
|-------|------|---------|
| `read_file.md` | Bronze | Read markdown files |
| `process_action.md` | All | Process needs_action items |
| `ceo_briefing.md` | Gold | Generate CEO reports |
| `odoo_integration.md` | Gold | Odoo ERP integration |

---

## 🎉 READY FOR DEMO

Your system is fully operational! Run this quick check:

```bash
# Quick verification script
cd C:\Users\laiba\OneDrive\Desktop\Hackathons\Hackathon 0
python verify_setup.py
```

**All tiers ready for submission!** ✅

---

**Created**: 2026-02-20  
**Version**: 1.0  
**Status**: Production Ready
