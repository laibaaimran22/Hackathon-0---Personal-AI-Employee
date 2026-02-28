# CEO Briefing Daily Skill

## Description
Generate daily executive briefing for CEO with key metrics, pending actions, and insights

## Prompt Template
"Compile CEO briefing for [date]. Extract key metrics from Odoo. Summarize pending actions. Highlight revenue-impacting items. Generate brief in briefings/ceo_briefing_[date].md"

## Content Sections
1. **Executive Summary** (3-5 bullet points)
2. **Key Metrics** (from Odoo dashboard)
3. **Pending Approvals** (high-value items)
4. **Urgent Communications** (flagged emails/messages)
5. **Sales Pipeline** (from Odoo CRM)
6. **Financial Summary** (from Odoo Accounting)
7. **Action Required** (clear call-to-action items)

## Data Sources
- Odoo CRM (sales pipeline)
- Odoo Accounting (revenue/expenses)
- Gmail (urgent communications)
- LinkedIn (business inquiries)
- WhatsApp (customer messages)
- pending_approval folder

## Schedule
- Daily at 8:00 AM
- Auto-generate and store in briefings/
- Send notification to CEO

## Format
```markdown
# CEO Daily Briefing - [Date]

## Executive Summary
[Key highlights]

## Key Metrics
[Auto-populated from Odoo]

## Action Required
[Priority items needing attention]
```
