#!/usr/bin/env node

/**
 * Email MCP Server
 * Provides email sending capabilities via Gmail API for Claude Code
 */

import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from '@modelcontextprotocol/sdk/types.js';
import { google } from 'googleapis';
import { readFileSync } from 'fs';
import { resolve } from 'path';

class EmailMCPServer {
  constructor() {
    this.server = new Server(
      {
        name: 'email-mcp',
        version: '1.0.0',
      },
      {
        capabilities: {
          tools: {},
        },
      }
    );

    this.gmail = null;
    this.setupHandlers();
    this.initializeGmail();
  }

  async initializeGmail() {
    try {
      const tokenPath = process.env.GMAIL_TOKEN_PATH || 'token.json';
      const token = JSON.parse(readFileSync(tokenPath, 'utf-8'));

      const oauth2Client = new google.auth.OAuth2();
      oauth2Client.setCredentials(token);

      this.gmail = google.gmail({ version: 'v1', auth: oauth2Client });
      console.error('[INFO] Gmail API initialized');
    } catch (error) {
      console.error('[ERROR] Failed to initialize Gmail:', error.message);
    }
  }

  setupHandlers() {
    // List available tools
    this.server.setRequestHandler(ListToolsRequestSchema, async () => ({
      tools: [
        {
          name: 'send_email',
          description: 'Send an email via Gmail',
          inputSchema: {
            type: 'object',
            properties: {
              to: {
                type: 'string',
                description: 'Recipient email address',
              },
              subject: {
                type: 'string',
                description: 'Email subject',
              },
              body: {
                type: 'string',
                description: 'Email body (plain text)',
              },
              cc: {
                type: 'string',
                description: 'CC recipients (comma-separated)',
              },
            },
            required: ['to', 'subject', 'body'],
          },
        },
        {
          name: 'draft_email',
          description: 'Create an email draft in Gmail',
          inputSchema: {
            type: 'object',
            properties: {
              to: {
                type: 'string',
                description: 'Recipient email address',
              },
              subject: {
                type: 'string',
                description: 'Email subject',
              },
              body: {
                type: 'string',
                description: 'Email body (plain text)',
              },
            },
            required: ['to', 'subject', 'body'],
          },
        },
      ],
    }));

    // Handle tool calls
    this.server.setRequestHandler(CallToolRequestSchema, async (request) => {
      const { name, arguments: args } = request.params;

      if (!this.gmail) {
        return {
          content: [
            {
              type: 'text',
              text: 'Error: Gmail API not initialized. Check credentials.',
            },
          ],
        };
      }

      try {
        switch (name) {
          case 'send_email':
            return await this.sendEmail(args);
          case 'draft_email':
            return await this.draftEmail(args);
          default:
            return {
              content: [
                {
                  type: 'text',
                  text: `Unknown tool: ${name}`,
                },
              ],
            };
        }
      } catch (error) {
        return {
          content: [
            {
              type: 'text',
              text: `Error: ${error.message}`,
            },
          ],
        };
      }
    });
  }

  async sendEmail(args) {
    const { to, subject, body, cc } = args;

    // Create email message
    const message = [
      `To: ${to}`,
      cc ? `Cc: ${cc}` : '',
      `Subject: ${subject}`,
      '',
      body,
    ]
      .filter(Boolean)
      .join('\n');

    // Encode message
    const encodedMessage = Buffer.from(message)
      .toString('base64')
      .replace(/\+/g, '-')
      .replace(/\//g, '_')
      .replace(/=+$/, '');

    // Send email
    const result = await this.gmail.users.messages.send({
      userId: 'me',
      requestBody: {
        raw: encodedMessage,
      },
    });

    return {
      content: [
        {
          type: 'text',
          text: `Email sent successfully!\nMessage ID: ${result.data.id}\nTo: ${to}\nSubject: ${subject}`,
        },
      ],
    };
  }

  async draftEmail(args) {
    const { to, subject, body } = args;

    // Create email message
    const message = [`To: ${to}`, `Subject: ${subject}`, '', body].join('\n');

    // Encode message
    const encodedMessage = Buffer.from(message)
      .toString('base64')
      .replace(/\+/g, '-')
      .replace(/\//g, '_')
      .replace(/=+$/, '');

    // Create draft
    const result = await this.gmail.users.drafts.create({
      userId: 'me',
      requestBody: {
        message: {
          raw: encodedMessage,
        },
      },
    });

    return {
      content: [
        {
          type: 'text',
          text: `Draft created successfully!\nDraft ID: ${result.data.id}\nTo: ${to}\nSubject: ${subject}`,
        },
      ],
    };
  }

  async run() {
    const transport = new StdioServerTransport();
    await this.server.connect(transport);
    console.error('[INFO] Email MCP Server running on stdio');
  }
}

// Start server
const server = new EmailMCPServer();
server.run().catch(console.error);
