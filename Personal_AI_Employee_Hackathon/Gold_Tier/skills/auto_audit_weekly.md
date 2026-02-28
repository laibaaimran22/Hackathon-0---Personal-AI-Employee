# Auto Audit Weekly Skill

## Description
Perform weekly automated audit of all system activities, transactions, and communications

## Prompt Template
"Audit all actions from [start_date] to [end_date]. Check compliance with company_handbook_gold.md rules. Flag anomalies. Generate report in briefings/weekly_audit_[date].md"

## Audit Scope
- All email communications
- All LinkedIn posts and interactions
- All WhatsApp messages
- All file system operations
- All Odoo transactions
- All financial transactions
- All approval requests

## Output Format
```markdown
# Weekly Audit Report - [Date Range]

## Summary
- Total Actions: [count]
- Compliant: [count]
- Flagged: [count]

## Flagged Items
[List with reasons]

## Recommendations
[Auto-generated suggestions]
```

## Schedule
- Every Friday at 5:00 PM
- Auto-generate and store in briefings/
- Notify CEO if critical issues found
