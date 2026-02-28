# Predictive Task Prioritization Skill

## Description
Use AI to predict and prioritize tasks based on multiple factors

## Prompt Template
"Analyze all pending tasks. Predict priority based on sender importance, keywords, historical patterns, and business impact. Sort and flag high-priority items for immediate attention."

## Priority Factors
1. **Sender Importance** (from Odoo contacts)
   - VIP customers: High priority
   - Regular customers: Medium priority
   - Unknown: Low priority

2. **Keyword Analysis**
   - Urgent keywords: "urgent", "asap", "emergency"
   - Revenue keywords: "purchase", "order", "contract"
   - Relationship keywords: "complaint", "issue", "problem"

3. **Historical Patterns**
   - Response time expectations
   - Previous interaction outcomes
   - Conversion probability

4. **Business Impact**
   - Revenue potential (from Odoo CRM)
   - Strategic importance
   - Resource requirements

## Output Format
```markdown
## Priority Tasks

### Critical (Immediate)
- [List with justification]

### High (Within 1 hour)
- [List with justification]

### Medium (Within 4 hours)
- [List with justification]

### Low (Within 24 hours)
- [List with justification]
```

## Integration
- Updates dashboard_gold.md
- Creates entries in plan.md
- Notifies via appropriate channel
