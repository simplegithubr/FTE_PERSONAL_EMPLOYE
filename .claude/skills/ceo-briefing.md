---
name: ceo-briefing
description: Generate weekly CEO briefing with business metrics, completed tasks, and recommendations
---

# CEO Briefing Generator

Generates a comprehensive weekly business briefing including:
- Revenue and expense summary
- Completed tasks from the week
- Outstanding issues and bottlenecks
- Proactive recommendations
- Accounting data from Odoo (if configured)

## Usage

```
/ceo-briefing
```

Or with custom date range:

```
/ceo-briefing --start-date 2024-01-01 --end-date 2024-01-07
```

## What This Skill Does

1. Reads `Business_Goals.md` for targets and metrics
2. Analyzes `/Done/` folder for completed tasks
3. Queries Odoo for financial data (revenue, expenses, bank balance)
4. Reviews `/Needs_Action/` for bottlenecks
5. Generates markdown briefing in `/Briefings/` folder
6. Logs action to audit trail

## Implementation

```python
import os
import sys
from pathlib import Path
from datetime import datetime, timedelta

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from ceo_briefing import CEOBriefingGenerator
from audit_logger import AuditLogger

def main():
    vault_path = os.getenv('VAULT_PATH', 'AI_Employee_Vault')

    # Generate briefing
    generator = CEOBriefingGenerator(vault_path)
    briefing_path = generator.generate_briefing()

    # Log action
    logger = AuditLogger(vault_path)
    logger.log_ceo_briefing(
        success=True,
        result=f'Briefing generated: {briefing_path.name}'
    )

    print(f"CEO Briefing generated: {briefing_path}")
    print(f"Location: {briefing_path}")

if __name__ == '__main__':
    main()
```
