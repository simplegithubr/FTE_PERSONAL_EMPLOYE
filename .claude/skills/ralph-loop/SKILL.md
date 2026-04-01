# ralph-loop

Autonomous multi-step task completion using the "Ralph Wiggum" pattern.

## Description

The Ralph Loop skill implements a Stop hook pattern that keeps Claude iterating on a task until completion. Named after the Ralph Wiggum character, it prevents Claude from stopping prematurely and ensures multi-step tasks are fully completed.

## When to Use

- User has a complex multi-step task
- User wants autonomous task completion
- User asks Claude to "keep working until done"
- User needs unattended task processing
- Task requires multiple iterations to complete

## Prerequisites

- Vault with task tracking folders
- State directory for loop management
- Understanding of completion criteria

## Setup

No additional setup required. The Ralph Loop uses existing vault structure.

## Usage

### Start a Loop

```bash
# Promise-based completion
python ralph_loop.py start "Process all files in /Needs_Action" --promise "TASK_COMPLETE" --max-iterations 10

# File-movement completion
python ralph_loop.py start "Create invoices for all pending clients"
```

### Check Loop Status

```bash
python ralph_loop.py check LOOP_ID --output "Claude's output text"
```

### Stop a Loop

```bash
python ralph_loop.py stop LOOP_ID
```

### List Active Loops

```bash
python ralph_loop.py list
```

### Get Loop Details

```bash
python ralph_loop.py status LOOP_ID
```

## Completion Methods

### 1. Promise-Based (Simple)

Claude outputs a specific promise string when done:

```python
ralph.start_loop(
    task_prompt="Process all emails",
    completion_promise="TASK_COMPLETE",
    max_iterations=10
)
```

Claude must output: `<promise>TASK_COMPLETE</promise>`

### 2. File-Movement (Advanced)

Task is complete when file moves to `/Done`:

```python
ralph.start_loop(
    task_prompt="Process invoice for Client A",
    max_iterations=10
)
```

Loop checks if task file moved to `/Done` folder.

## How It Works

1. **Start**: Orchestrator creates state file with task prompt
2. **Execute**: Claude works on task
3. **Exit Attempt**: Claude tries to exit
4. **Stop Hook**: Checks completion criteria
5. **Complete?**
   - YES → Allow exit
   - NO → Block exit, re-inject prompt
6. **Iterate**: Claude sees previous output and continues
7. **Repeat**: Until complete or max iterations

## State Management

### State File Location
`.ralph_state/loop_YYYYMMDD_HHMMSS.json`

### State Contents
```json
{
  "loop_id": "20260311_140530",
  "task_prompt": "Process all files in /Needs_Action",
  "completion_promise": "TASK_COMPLETE",
  "max_iterations": 10,
  "current_iteration": 3,
  "status": "active",
  "started": "2026-03-11T14:05:30",
  "last_check": "2026-03-11T14:08:15",
  "completion_method": "promise"
}
```

## Configuration

### Max Iterations

Default: 10 iterations

```bash
python ralph_loop.py start "Task" --max-iterations 20
```

### Check Interval

Default: 30 seconds between checks

Edit in `ralph_loop.py`:
```python
check_interval=60  # 1 minute
```

## Example Workflows

### Email Processing Loop

```bash
# Start loop
python ralph_loop.py start "Process all emails in /Needs_Action, draft replies, move to /Done" --promise "ALL_EMAILS_PROCESSED"

# Claude will:
# 1. Read first email
# 2. Draft reply
# 3. Move to Done
# 4. Check for more emails
# 5. Repeat until all processed
# 6. Output: <promise>ALL_EMAILS_PROCESSED</promise>
```

### Invoice Creation Loop

```bash
# Start loop
python ralph_loop.py start "Create invoices for all clients in pending_invoices.md"

# Claude will:
# 1. Read client list
# 2. Create invoice for first client
# 3. Log action
# 4. Move to next client
# 5. Repeat until all done
# 6. Move task file to /Done (triggers completion)
```

### Data Processing Loop

```bash
# Start loop
python ralph_loop.py start "Process all CSV files in Drop_Folder, extract data, create summary" --max-iterations 15

# Claude will:
# 1. Find CSV files
# 2. Process first file
# 3. Extract data
# 4. Update summary
# 5. Repeat for all files
# 6. Output completion promise
```

## Integration with Orchestrator

The orchestrator can start Ralph loops automatically:

```python
from ralph_loop import RalphLoop

ralph = RalphLoop(vault_path)
loop_id = ralph.start_loop(
    task_prompt="Process all pending tasks",
    completion_promise="TASKS_COMPLETE",
    max_iterations=10
)
```

## Best Practices

### Clear Task Prompts
- Be specific about what "done" means
- Include completion criteria
- Specify expected output

### Reasonable Iteration Limits
- Simple tasks: 5-10 iterations
- Complex tasks: 10-20 iterations
- Very complex: 20-50 iterations

### Completion Promises
- Use unique, specific strings
- Make them easy to output
- Document in task prompt

### Error Handling
- Monitor loop status
- Set reasonable timeouts
- Have fallback plans

## Troubleshooting

### Loop Never Completes
- Check completion criteria are achievable
- Increase max iterations
- Review Claude's output for errors
- Check if task file is moving to /Done

### Loop Stops Prematurely
- Verify completion promise is correct
- Check file movement detection
- Review state file for errors

### Too Many Iterations
- Task may be too complex
- Break into smaller subtasks
- Adjust completion criteria

## Safety Features

### Max Iterations
Prevents infinite loops by limiting iterations.

### State Persistence
Loop state survives crashes and restarts.

### Manual Override
Can stop loops manually at any time.

### Audit Trail
All loop activity is logged.

## Files

- `ralph_loop.py` - Main loop implementation
- `.ralph_state/*.json` - Loop state files

## Related Skills

- `orchestrator` - Can start and manage loops
- All watchers - Can trigger loops

## Limitations

- Requires clear completion criteria
- May need tuning for complex tasks
- Not suitable for real-time interactions
- Depends on Claude's ability to self-assess completion

## Advanced Usage

### Nested Loops

```python
# Outer loop: Process all clients
outer_loop = ralph.start_loop("Process all clients")

# Inner loop: For each client, process invoices
# (Started by Claude during outer loop execution)
```

### Conditional Completion

```python
# Complete when specific condition met
task_prompt = """
Process emails until:
1. All urgent emails replied
2. No emails older than 24 hours
3. Inbox count < 10
Then output: <promise>INBOX_CLEAN</promise>
"""
```

## Resources

- [Ralph Wiggum Reference](https://github.com/anthropics/claude-code/tree/main/.claude/plugins/ralph-wiggum)
- [Stop Hook Pattern](https://docs.anthropic.com/claude/docs/hooks)

---

*Part of Personal AI Employee Hackathon 0 - Gold Tier*
