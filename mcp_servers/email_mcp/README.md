# Email MCP Server

MCP server for sending emails via Gmail API.

## Setup

1. Install dependencies:
```bash
cd mcp_servers/email_mcp
npm install
```

2. Configure in Claude Code settings (`~/.config/claude-code/mcp.json`):
```json
{
  "mcpServers": {
    "email": {
      "command": "node",
      "args": ["E:\\Personal AI Employee Hackathon 0\\mcp_servers\\email_mcp\\server.js"],
      "env": {
        "GMAIL_TOKEN_PATH": "E:\\Personal AI Employee Hackathon 0\\token.json"
      }
    }
  }
}
```

## Available Tools

### send_email
Send an email via Gmail.

**Parameters:**
- `to` (required): Recipient email address
- `subject` (required): Email subject
- `body` (required): Email body (plain text)
- `cc` (optional): CC recipients (comma-separated)

### draft_email
Create an email draft in Gmail.

**Parameters:**
- `to` (required): Recipient email address
- `subject` (required): Email subject
- `body` (required): Email body (plain text)

## Usage in Claude Code

```
Use the send_email tool to send an email to client@example.com with subject "Invoice" and body "Please find attached..."
```
