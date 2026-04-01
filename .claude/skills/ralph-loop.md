---
name: ralph-loop
description: Autonomous multi-step task completion loop that keeps working until task is done
---

# Ralph Wiggum Loop

Implements autonomous multi-step task completion. Claude will continue working on a task until it's marked as complete, with automatic re-prompting on exit attempts.

## Usage

```
/ralph-loop "Process all files in /Needs_Action"
```

With completion promise:

```
/ralph-loop "Process all files in /Needs_Action" --completion-promise "TASK_COMPLETE" --max-iterations 10
```

## What This Skill Does

1. Creates a state file with the task prompt
2. Claude works on the task
3. On exit attempt, checks if task file moved to `/Done`
4. If not complete, blocks exit and re-injects prompt
5. Loop continues until completion or max iterations

## Implementation

```python
import os
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from ralph_loop import RalphLoop
from audit_logger import AuditLogger

def main():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('task', help='Task description')
    parser.add_argument('--completion-promise', default='TASK_COMPLETE', help='Completion marker')
    parser.add_argument('--max-iterations', type=int, default=10, help='Max iterations')
    args = parser.parse_args()

    vault_path = os.getenv('VAULT_PATH', 'AI_Employee_Vault')

    # Start Ralph loop
    loop = RalphLoop(vault_path)
    result = loop.start(
        task=args.task,
        completion_promise=args.completion_promise,
        max_iterations=args.max_iterations
    )

    # Log action
    logger = AuditLogger(vault_path)
    logger.log_action(
        action='ralph_loop',
        actor='RalphLoop',
        target='Task Execution',
        parameters={'task': args.task, 'max_iterations': args.max_iterations},
        result=result,
        success=True
    )

    print(f"Ralph Loop: {result}")

if __name__ == '__main__':
    main()
```

## Notes

- Named after Ralph Wiggum from The Simpsons ("I'm helping!")
- Useful for multi-step tasks that require persistence
- Prevents premature exit before task completion
- Includes safety limit via max_iterations
