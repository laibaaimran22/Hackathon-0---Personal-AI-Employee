# CEO Briefings Folder

This folder contains automated weekly CEO briefings generated every Sunday night.

## File Naming Convention
`YYYY-MM-DD_ceo_briefing.md`

## Contents
Each briefing includes:
- Executive Summary
- Revenue Summary (from Odoo)
- Bottlenecks Identified
- Tasks Completed
- Communication Summary (Gmail, LinkedIn, WhatsApp)
- Recommendations

## Schedule
- **Generation**: Every Sunday at 10:00 PM
- **Delivery**: Ready Monday morning
- **Format**: Markdown

## How to Run Manually

```bash
cd Gold_Tier
python schedule_ceo.py
```

## Automated Scheduling

The scheduler runs automatically:
- Every Sunday at 10:00 PM
- Generates briefing using Claude AI
- Saves to this folder
- Logs results in `/logs/` folder

## Prerequisites

Install required packages:
```bash
pip install schedule anthropic python-dotenv requests
```

Set environment variables in `.env`:
```env
ANTHROPIC_API_KEY=your_key
MCP_SERVER_URL=http://localhost:3001
ODOO_URL=http://localhost:8069
ODOO_DB=laiba-ai-employee-hackathon
ODOO_USERNAME=laibaaaimran22@gmail.com
ODOO_PASSWORD=your_password
```

## Integration

The CEO briefing skill integrates with:
- **MCP Odoo Server**: For financial data
- **Gmail Watcher**: For email activity
- **LinkedIn Poster**: For social media metrics
- **File System Watcher**: For task processing stats
- **System Logs**: For bottleneck identification

## Ralph Wiggum Loop

The briefing uses iterative refinement:
1. Collect data from all sources
2. Analyze and identify patterns
3. Draft initial report
4. Review for completeness
5. Refine with missing information
6. Repeat until complete

## Security

- Briefings contain sensitive business data
- Store securely
- Limit access to authorized personnel
- Maintain audit trail in logs
