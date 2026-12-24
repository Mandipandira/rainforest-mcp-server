#!/usr/bin/env node
/**
 * Official Zero-Dependency STDIO <-> Streamable HTTP Client for the RainForest MCP Server (KratonCode).
 * Connects Claude Desktop, Cursor, Windsurf, VS Code, LangChain, CrewAI, and n8n directly to
 * https://rainforest.kratoncode.com/api/mcp without hosting any local backend.
 *
 * Environment variables:
 *   RAINFOREST_API_KEY     Scoped rf_agent_live_... key from https://rainforest.kratoncode.com/developers
 *   RAINFOREST_AGENT_KEY   Alias for RAINFOREST_API_KEY
 *   RAINFOREST_MCP_URL     Optional override (default: https://rainforest.kratoncode.com/api/mcp)
 */

import readline from 'node:readline';

const MCP_URL = (process.env.RAINFOREST_MCP_URL || 'https://rainforest.kratoncode.com/api/mcp').trim();
const AGENT_KEY = (process.env.RAINFOREST_API_KEY || process.env.RAINFOREST_AGENT_KEY || '').trim();

const rl = readline.createInterface({
  input: process.stdin,
  crlfDelay: Infinity,
});

function writeJsonRpc(obj) {
  process.stdout.write(`${JSON.stringify(obj)}\n`);
}

async function handleLine(line) {
  const trimmed = line.trim();
  if (!trimmed) return;

  let msg;
  try {
    msg = JSON.parse(trimmed);
  } catch {
    return;
  }

  // Notifications without an id do not expect a JSON-RPC response over stdio
  const hasId = Object.prototype.hasOwnProperty.call(msg, 'id') && msg.id !== undefined && msg.id !== null;

  const headers = {
    'Content-Type': 'application/json',
    Accept: 'application/json',
    'User-Agent': 'rainforest-mcp-server/1.0.2',
  };
  if (AGENT_KEY) {
    headers['Authorization'] = `Bearer ${AGENT_KEY}`;
  }

  try {
    const res = await fetch(MCP_URL, {
      method: 'POST',
      headers,
      body: JSON.stringify(msg),
    });
    const text = await res.text();
    if (!hasId) return;
    try {
      const parsed = JSON.parse(text);
      writeJsonRpc(parsed);
    } catch {
      writeJsonRpc({
        jsonrpc: '2.0',
        id: msg.id,
        error: { code: -32603, message: `Upstream HTTP ${res.status}: ${text.slice(0, 200)}` },
      });
    }
  } catch (err) {
    if (!hasId) return;
    writeJsonRpc({
      jsonrpc: '2.0',
      id: msg.id,
      error: { code: -32603, message: `Network error contacting RainForest MCP: ${err?.message || err}` },
    });
  }
}

rl.on('line', (line) => {
  handleLine(line).catch(() => {});
});
