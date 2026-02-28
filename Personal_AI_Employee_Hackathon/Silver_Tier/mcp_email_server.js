/**
 * MCP Email Server
 * Run with: node mcp_email_server.js
 * Setup: npm install @modelcontextprotocol/sdk nodemailer
 */

const express = require('express');
const { McpServer } = require('@modelcontextprotocol/sdk/server/mcp.js');
const stdio = require('@modelcontextprotocol/sdk/server/stdio.js');
const nodemailer = require('nodemailer');
require('dotenv').config();

// Create transporter using Gmail SMTP
const transporter = nodemailer.createTransport({
  service: 'gmail',
  auth: {
    user: process.env.GMAIL_USER || process.env.LINKEDIN_EMAIL, // Using the email from env
    pass: process.env.GMAIL_APP_PASSWORD, // Using app password from env
  },
});

// Initialize MCP server
const mcpServer = new McpServer({
  name: 'email-mcp-server',
  version: '1.0.0'
});

// Define the send_email tool
mcpServer.registerTool('send_email', {
  description: 'Send an email using Gmail SMTP',
  inputSchema: {
    to: { type: 'string', description: 'Recipient email address' },
    subject: { type: 'string', description: 'Email subject line' },
    body: { type: 'string', description: 'Email body content' }
  }
}, async ({ to, subject, body }) => {
  try {
    // Verify transporter configuration before sending (only when needed)
    await new Promise((resolve, reject) => {
      transporter.verify((error, success) => {
        if (error) {
          console.error('Error setting up email transporter:', error);
          reject(error);
        } else {
          console.log('Email server is ready to send messages');
          resolve(success);
        }
      });
    });

    // Send email
    const mailOptions = {
      from: process.env.GMAIL_USER || process.env.LINKEDIN_EMAIL,
      to: to,
      subject: subject,
      text: body
    };

    const result = await transporter.sendMail(mailOptions);
    
    return {
      success: true,
      messageId: result.messageId,
      message: `Email sent successfully to ${to}`
    };
  } catch (error) {
    console.error('Error sending email:', error);
    return {
      success: false,
      error: error.message
    };
  }
});

async function main() {
  console.log('Initializing MCP Email Server...');
  
  const transport = new stdio.StdioServerTransport();
  await mcpServer.connect(transport);
  
  console.log('MCP Email Server is running...');
  console.log('Available tools:');
  console.log('- send_email (to, subject, body)');
  console.log('');
  console.log('Note: Email functionality requires valid Gmail credentials in .env file');
}

main().catch(error => {
  console.error('Server error:', error);
  process.exit(1);
});