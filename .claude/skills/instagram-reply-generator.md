# Instagram Reply Generator

Automatically generates replies for Instagram messages and creates approval requests.

## Usage

```bash
/instagram-reply-generator
```

## What it does

1. Scans `/Needs_Action` folder for Instagram messages
2. Reads message content and sender information
3. Checks `Company_Handbook.md` for response rules
4. Generates appropriate reply using AI
5. Creates approval request in `/Pending_Approval`
6. Moves original message to `/Processing`

## Workflow

```
/Needs_Action/INSTAGRAM_MSG_*.md
    ↓
Read message + Check rules
    ↓
Generate AI reply
    ↓
/Pending_Approval/REPLY_INSTAGRAM_*.md
    ↓
Human approves (moves to /Approved)
    ↓
Auto-send via Instagram poster
    ↓
/Done/
```

## Rules

- Always check `Company_Handbook.md` for response guidelines
- Never auto-approve sensitive replies
- Include original message context in approval request
- Log all actions to `/Logs`

---

**Instructions for Claude:**

When this skill is invoked:

1. Find all `INSTAGRAM_MSG_*.md` files in `AI_Employee_Vault/Needs_Action/`
2. For each message file:
   - Read the message content and sender
   - Read `AI_Employee_Vault/Company_Handbook.md` for response rules
   - Generate an appropriate reply (friendly, professional, contextual)
   - Create approval request file in `AI_Employee_Vault/Pending_Approval/` with format:
     ```markdown
     ---
     type: instagram_reply_approval
     original_message: [message content]
     sender: [sender name]
     proposed_reply: [generated reply]
     created: [timestamp]
     status: pending_approval
     ---

     ## Instagram Reply Approval Request

     **From**: [sender]
     **Original Message**: [message]

     **Proposed Reply**:
     [generated reply]

     ## Actions
     - Move to `/Approved` to send
     - Move to `/Rejected` to discard
     - Edit reply text before approving
     ```
   - Move original message file to `AI_Employee_Vault/Processing/`
3. Report summary of processed messages
