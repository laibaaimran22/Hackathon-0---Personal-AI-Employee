# CEO Briefing Skill

## Description
Autonomous Monday Morning CEO Briefing - Weekly executive summary generated every Sunday night

## Prompt Template
"Every Sunday night, audit week: Read Odoo transactions via MCP, analyze revenue/expenses/bottlenecks from logs/tasks, review Gmail/LinkedIn activity. Generate report in briefings/YYYY-MM-DD.md with sections: Revenue Summary, Bottlenecks, Tasks Completed, Recommendations. Use Ralph Wiggum loop until complete."

## Schedule
- **Frequency**: Every Sunday at 10:00 PM
- **Delivery**: Monday morning (ready when CEO arrives)
- **Format**: Markdown report in `/briefings/` folder

## Data Sources

### 1. Odoo ERP (via MCP)
- Recent transactions (account.move)
- Sales orders (sale.order)
- Invoices (account.move)
- CRM leads (crm.lead)
- Partner activities (res.partner)

### 2. Communication Channels
- Gmail unread messages
- LinkedIn messages and posts
- WhatsApp messages

### 3. System Logs
- Task completion logs
- Processing logs from needs_action
- Approval requests from pending_approval

## Report Sections

### 1. Executive Summary
- 3-5 key highlights from the week
- Critical issues requiring immediate attention
- Overall business health indicator

### 2. Revenue Summary
- Total revenue this week (from Odoo)
- Total expenses this week (from Odoo)
- Net profit/loss
- Comparison with previous week
- Top revenue sources

### 3. Bottlenecks
- Stuck transactions awaiting approval
- Delayed responses to customer inquiries
- System errors or failures
- Resource constraints identified

### 4. Tasks Completed
- Number of tasks processed
- Success rate
- Average processing time
- Notable achievements

### 5. Communication Summary
- Emails processed
- LinkedIn interactions
- Customer inquiries responded
- Pending communications

### 6. Recommendations
- Actions requiring CEO approval
- Process improvements suggested
- Opportunities identified
- Risks to mitigate

## Ralph Wiggum Loop Process

1. **Collect Data** → Read all sources
2. **Analyze** → Process and identify patterns
3. **Draft Report** → Create initial brief
4. **Review** → Check completeness
5. **Refine** → Add missing information
6. **Repeat** until all sections are complete and accurate

## Output Format

```markdown
# CEO Weekly Briefing
## Week of [YYYY-MM-DD] to [YYYY-MM-DD]

### Executive Summary
[Key highlights]

### Revenue Summary
- Revenue: $X
- Expenses: $Y
- Net: $Z
- [Chart/trend analysis]

### Bottlenecks
[List with severity ratings]

### Tasks Completed
[Summary with metrics]

### Communication Summary
[Email, LinkedIn, WhatsApp stats]

### Recommendations
[Prioritized action items]

---
Generated: [timestamp]
Next briefing: [date]
```

## Integration Points

- **MCP Odoo Server**: Port 3001
- **Gmail Watcher**: Automated email monitoring
- **LinkedIn Poster**: Social media activity
- **File System Watcher**: Task processing logs
- **Dashboard**: Update Gold Tier dashboard with summary

## Error Handling

- If Odoo unavailable: Note in report, use cached data
- If communication channels fail: Report connectivity issues
- If data incomplete: Flag in executive summary
- Always generate report even with partial data

## Security

- Reports stored in `/briefings/` folder
- Sensitive financial data encrypted
- Access limited to CEO and authorized personnel
- Audit trail maintained
