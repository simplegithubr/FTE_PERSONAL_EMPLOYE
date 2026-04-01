# ceo-briefing

Generates weekly CEO briefings with business metrics, insights, and proactive suggestions.

## Description

The CEO Briefing skill provides automated weekly business audits that analyze completed tasks, financial data, bottlenecks, and generate actionable insights. It transforms raw operational data into executive-level summaries.

## When to Use

- User wants a weekly business summary
- User asks for "CEO briefing" or "business audit"
- User needs to review weekly performance
- Scheduled automatically every Sunday at 8 PM
- User wants to analyze business metrics

## Prerequisites

- Vault with completed tasks in `/Done` folder
- Audit logs in `/Logs` folder
- Optional: Odoo integration for financial data
- `/Briefings` folder for output

## Setup

No additional setup required. The briefing generator uses existing vault data.

### Scheduled Execution

The orchestrator automatically runs CEO briefing generation every Sunday at 8 PM.

## Usage

### Manual Generation

```bash
python ceo_briefing.py
```

This generates a briefing for the last 7 days.

### Orchestrator Mode

The briefing is automatically generated when orchestrator is running:
- Schedule: Every Sunday at 8 PM
- Output: `/Briefings/CEO_BRIEFING_YYYYMMDD_YYYYMMDD.md`

### Custom Date Range

Edit `ceo_briefing.py` to specify custom dates:
```python
from datetime import datetime, timedelta

start_date = datetime(2026, 3, 1)
end_date = datetime(2026, 3, 31)
generator.generate_briefing(start_date, end_date)
```

## Briefing Contents

### Executive Summary
- Tasks completed
- Revenue generated
- Invoices created
- Payments received

### Task Completion Analysis
- Total tasks completed
- Breakdown by task type (email, file, payment, etc.)
- Breakdown by priority (high, medium, low)
- Average tasks per day

### Financial Summary
- Total revenue
- Total expenses
- Net position
- Invoice and payment counts
- Recent transactions

### Bottlenecks & Issues
- Tasks that took longer than expected (>3 days)
- Duration analysis
- Type categorization
- Recommended actions

### Proactive Suggestions
- Productivity insights
- Financial recommendations
- Operational improvements
- Automation opportunities

### Trends & Insights
- Week-over-week comparison (requires historical data)
- Performance trends
- Strategic recommendations

## Data Sources

### Completed Tasks
- Source: `/Done/*.md` files
- Extracts: Type, priority, creation date, completion date
- Analysis: Count, categorization, duration

### Financial Data
- Source: `/Logs/*.json` files
- Extracts: Invoice creation, payment recording, amounts
- Analysis: Revenue, expenses, net position

### Bottlenecks
- Source: Task creation vs completion timestamps
- Identifies: Tasks taking >3 days
- Prioritizes: By duration (longest first)

## Example Briefing

```markdown
# CEO Briefing
## Week of March 04 - March 11, 2026

## Executive Summary
- Tasks Completed: 23
- Revenue Generated: $8,450.00
- Invoices Created: 5
- Payments Received: 3

## Task Completion Analysis
- Email: 12
- File Processing: 6
- LinkedIn Posts: 3
- Facebook Posts: 2

## Financial Summary
- Total Revenue: $8,450.00
- Total Expenses: $1,200.00
- Net: $7,250.00

## Bottlenecks & Issues
### FILE_20260304_client_proposal.md
- Duration: 5 days
- Type: file
- Action: Review process and identify delays

## Proactive Suggestions
### Finance
Revenue generated: $8,450.00. Review profit margins and pricing.

### Operations
Review automation rules in Company_Handbook.md for optimization opportunities.
```

## Configuration

### Briefing Schedule

Edit in `orchestrator.py`:
```python
# Change from Sunday 8 PM to Friday 5 PM
schedule.every().friday.at("17:00").do(self._generate_ceo_briefing)
```

### Bottleneck Threshold

Edit in `ceo_briefing.py`:
```python
# Change from 3 days to 5 days
if duration > 5:
    bottlenecks.append(...)
```

### Suggestion Rules

Customize in `_generate_suggestions()` method:
```python
if tasks['total'] > 100:  # Adjust threshold
    suggestions.append(...)
```

## Integration with Odoo

When Odoo integration is active, the briefing includes:
- Actual revenue from invoices
- Payment reconciliation status
- Accounts receivable aging
- Expense tracking
- Profit/loss summary

## Workflow

1. **Scheduled Trigger**: Sunday 8 PM (or manual execution)
2. **Data Collection**: Read `/Done`, `/Logs`, `/Accounting`
3. **Analysis**: Calculate metrics, identify bottlenecks
4. **Insights**: Generate proactive suggestions
5. **Formatting**: Create markdown briefing
6. **Output**: Save to `/Briefings` folder
7. **Notification**: Log completion

## Best Practices

### Review Regularly
- Read briefing every Monday morning
- Act on high-priority suggestions
- Track week-over-week trends
- Update business goals based on insights

### Customize for Your Business
- Adjust bottleneck thresholds
- Add custom metrics
- Modify suggestion rules
- Include industry-specific KPIs

### Use for Planning
- Identify recurring bottlenecks
- Allocate resources based on task types
- Adjust pricing based on revenue trends
- Plan capacity based on workload

## Files

- `ceo_briefing.py` - Main generator implementation
- `/Briefings/*.md` - Generated briefings
- `/Logs/*.json` - Source data for analysis

## Related Skills

- `odoo-integration` - Provides financial data
- `orchestrator` - Schedules automatic generation

## Limitations

- Requires historical data for trends
- Financial data depends on logging quality
- Bottleneck detection is heuristic-based
- Suggestions are rule-based (not ML)

## Future Enhancements

- Machine learning for better suggestions
- Predictive analytics for revenue forecasting
- Automated goal tracking
- Comparison with industry benchmarks
- Integration with more data sources

## Resources

- [Business Intelligence Best Practices](https://en.wikipedia.org/wiki/Business_intelligence)
- [KPI Tracking](https://en.wikipedia.org/wiki/Performance_indicator)

---

*Part of Personal AI Employee Hackathon 0 - Gold Tier*
