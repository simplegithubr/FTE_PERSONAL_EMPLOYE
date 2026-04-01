---
name: filesystem-watcher
description: |
  Monitors a drop folder for new files and creates actionable tasks in the Obsidian vault.
  Use when you need to automatically detect and process files dropped into a monitored directory.
  Creates structured markdown files with metadata for each detected file.
---

# File System Watcher

Automatically monitors the Drop_Folder and creates action files in Needs_Action when new files are detected.

## Quick Start

```bash
# Start the watcher
python filesystem_watcher.py

# Or via orchestrator
python orchestrator.py
```

## Configuration

Set in `.env`:
```env
VAULT_PATH=E:\Personal AI Employee Hackathon 0\AI_Employee_Vault
FILE_WATCHER_CHECK_INTERVAL=30  # seconds
ENABLE_FILE_WATCHER=true
```

## How It Works

1. **Monitors**: `AI_Employee_Vault/Drop_Folder/` every 30 seconds
2. **Detects**: New files added to the folder
3. **Creates**: Action file in `Needs_Action/` with metadata:
   - File name and size
   - Detection timestamp
   - File type
   - Suggested actions

## Action File Format

```markdown
---
type: file_drop
original_name: document.pdf
size: 1.2 MB
detected: 2026-03-10T10:30:00
priority: medium
status: pending
---

## File Details
- **Name**: document.pdf
- **Size**: 1.2 MB
- **Type**: PDF Document

## Suggested Actions
- [ ] Review file content
- [ ] Process or archive
- [ ] Move to appropriate folder
```

## Usage Example

1. Drop a file into `AI_Employee_Vault/Drop_Folder/`
2. Watcher detects it within 30 seconds
3. Action file created in `Needs_Action/`
4. Claude Code can read and process the task

## Verification

```bash
# Test the watcher
python test_vault_access.py

# Check if watcher is running
ps aux | grep filesystem_watcher  # Linux/Mac
tasklist | findstr python         # Windows
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Files not detected | Check VAULT_PATH in .env |
| Permission errors | Ensure write access to Needs_Action folder |
| Watcher stops | Check logs for errors, restart watcher |
| Duplicate files | Watcher tracks processed files, shouldn't duplicate |

## Integration with Claude Code

Claude Code can:
- Read action files from Needs_Action
- Process file metadata
- Create plans in Plans folder
- Move completed tasks to Done folder

## Features

- ✓ Automatic file detection
- ✓ File type identification
- ✓ Human-readable file sizes
- ✓ YAML frontmatter metadata
- ✓ Duplicate prevention
- ✓ Error handling and logging
- ✓ Configurable check intervals
