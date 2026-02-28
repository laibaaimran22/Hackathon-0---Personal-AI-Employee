# Process Action Skill - Gold Tier (Enhanced with Self-Evolution)

## Description
Advanced task processing with self-evolution, long-horizon planning, and audit logging

## Prompt Template
"Check the needs_action folder for new .md files. Read their content. Follow the rules in company_handbook_gold.md. Use enhanced_reasoning skill to create or update plan.md with todo checkboxes and dependencies. Update dashboard_gold.md with CEO briefing section. When processing is complete, move the file and its metadata to the done folder. Use Ralph Wiggum loop: keep iterating step-by-step until the task is fully complete. Stop only when no pending items remain. Log all actions to logs/YYYY-MM-DD.json. If a task fails 3+ times, auto-generate a new skill file to handle similar tasks in the future."

## Self-Evolution Mechanism

### Failure Detection & Skill Generation
- **Track failures**: Monitor task execution failures
- **Threshold**: 3+ failures on similar tasks triggers skill creation
- **Auto-generate**: Create new skill file (e.g., `fix_invoice.md`, `handle_refund.md`)
- **Learning**: New skill includes analysis of what went wrong and how to fix it

### Skill Generation Template
```markdown
# [Auto-Generated Skill Name]

## Description
[Auto-generated from failure analysis]

## Trigger Conditions
[Patterns that caused failures]

## Solution Steps
[Learned solution process]

## Validation
[How to verify success]

## Related Skills
[Links to parent/related skills]
```

## Long-Horizon Planning

### Task Breakdown
Break complex tasks into sub-tasks with dependencies:

```markdown
## Task: Process Monthly Financial Reports

### Sub-tasks:
- [ ] 1. Gather all invoices from Odoo (dependency: none)
- [ ] 2. Categorize expenses (dependency: 1)
- [ ] 3. Calculate totals (dependency: 2)
- [ ] 4. Generate report (dependency: 3)
- [ ] 5. Send to CEO (dependency: 4)
```

### Dependency Management
- **Sequential**: Task B requires Task A completion
- **Parallel**: Multiple tasks can run simultaneously
- **Conditional**: Task C runs only if Task B succeeds
- **Circular Detection**: Prevent infinite loops

### Planning Format
```json
{
  "task_id": "unique_id",
  "task_name": "Task description",
  "status": "pending|in_progress|completed|failed",
  "dependencies": ["task_id_1", "task_id_2"],
  "sub_tasks": [],
  "retry_count": 0,
  "max_retries": 3,
  "created_at": "timestamp",
  "completed_at": "timestamp"
}
```

## Audit Logging

### Log Format (logs/YYYY-MM-DD.json)
```json
{
  "date": "2026-02-18",
  "logs": [
    {
      "timestamp": "2026-02-18T10:30:00Z",
      "action": "read_file",
      "file": "needs_action/invoice_123.md",
      "result": "success",
      "details": "Read invoice processing request"
    },
    {
      "timestamp": "2026-02-18T10:31:00Z",
      "action": "mcp_call",
      "tool": "create_invoice",
      "result": "success",
      "details": "Created invoice #INV-2026-001"
    },
    {
      "timestamp": "2026-02-18T10:32:00Z",
      "action": "move_file",
      "from": "needs_action/invoice_123.md",
      "to": "done/invoice_123.md",
      "result": "success",
      "details": "Moved processed file to done"
    },
    {
      "timestamp": "2026-02-18T10:33:00Z",
      "action": "skill_generated",
      "skill": "skills/auto_process_invoice.md",
      "result": "success",
      "details": "Auto-generated skill after 3 failures"
    }
  ]
}
```

### Log Levels
- **INFO**: Normal operation
- **SUCCESS**: Task completed successfully
- **WARNING**: Minor issues, task still completed
- **ERROR**: Task failed, may retry
- **CRITICAL**: Task failed multiple times, skill generation triggered

## Ralph Wiggum Loop (Enhanced)

### Iteration Process
1. **Read** task from needs_action
2. **Plan** sub-tasks with dependencies
3. **Execute** first available task (no pending dependencies)
4. **Log** action and result
5. **Check** if task succeeded
   - If **success**: Mark complete, move to next task
   - If **failure**: Increment retry count
     - If retries < 3: Retry with adjusted approach
     - If retries >= 3: Trigger skill generation
6. **Update** plan.md with current status
7. **Repeat** until all tasks complete
8. **Generate** audit log entry
9. **Move** completed task to done

### Stop Conditions
- ✅ All tasks completed successfully
- ✅ No more tasks in needs_action
- ⚠️ Critical failure (manual intervention required)
- ⚠️ Dependency cycle detected

## Error Handling & Recovery

### Retry Strategy
- **Attempt 1**: Standard processing
- **Attempt 2**: Add additional validation
- **Attempt 3**: Use alternative approach
- **Attempt 4+**: Trigger skill generation

### Recovery Actions
1. **Rollback**: Undo partial changes if possible
2. **Isolate**: Move problematic task to `pending_approval/`
3. **Notify**: Alert via dashboard and logs
4. **Learn**: Generate new skill to prevent future failures

## Integration Points

### MCP Tools Used
- `read_transactions`: Get Odoo data
- `create_invoice`: Process invoices
- `get_partner_info`: Lookup customer data

### Folder Structure
```
Gold_Tier/
├── needs_action/          # Incoming tasks
├── done/                  # Completed tasks
├── pending_approval/      # Tasks needing human review
├── skills/                # Skill files (auto-generated here)
├── logs/                  # Audit logs (YYYY-MM-DD.json)
├── briefings/             # CEO briefings
└── plan.md                # Current task plan with dependencies
```

### Dashboard Updates
Update `dashboard_gold.md` with:
- Tasks processed today
- Success/failure rates
- New skills generated
- Pending approvals count
- CEO briefing status

## Example Workflow

### Input Task
```markdown
# Invoice Processing Request

Customer: Acme Corp
Amount: $5,000
Items: Consulting services
Due: 30 days
```

### Generated Plan
```markdown
# Plan

## Task: Process Invoice for Acme Corp

### Sub-tasks:
- [x] 1. Lookup customer in Odoo (dependency: none)
- [x] 2. Create draft invoice (dependency: 1)
- [ ] 3. Send for approval (dependency: 2)
- [ ] 4. Post invoice (dependency: 3)
- [ ] 5. Send to customer (dependency: 4)

### Status: In Progress
### Started: 2026-02-18T10:30:00Z
```

### Audit Log Entry
```json
{
  "timestamp": "2026-02-18T10:30:00Z",
  "action": "process_invoice",
  "customer": "Acme Corp",
  "amount": 5000,
  "result": "in_progress",
  "sub_task": 2,
  "total_sub_tasks": 5
}
```

## Metrics & Analytics

### Track Over Time
- Tasks processed per day/week/month
- Average processing time
- Success rate percentage
- Most common failure types
- Skills generated count
- ROI of automation

### Continuous Improvement
- Weekly review of failure patterns
- Monthly skill optimization
- Quarterly process refinement
- Annual system audit

## Security & Compliance

### Audit Trail
- All actions logged with timestamps
- Immutable log files (append-only)
- Regular log backups
- Compliance with data retention policies

### Access Control
- Logs readable by admin/CEO only
- Skill generation requires approval
- Sensitive data redacted in logs
