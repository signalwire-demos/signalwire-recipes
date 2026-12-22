/**
 * Call an MCP server from a live call.
 *
 * This agent defines no tools. It names an MCP server in its SWML, and
 * SignalWire connects to that server when the call starts, lists its tools and
 * offers them to the model.
 *
 * The server has to know who is calling, and the model should not be the one to
 * say. Header values are sent exactly as written, so a SWML variable would
 * arrive as its own name. The header is set here instead, per call, from the
 * number in SignalWire's request.
 *
 * Written against @signalwire/sdk 2.0.5. ../python/mcp_server.py is a server to
 * try it with.
 */
import "dotenv/config";
import { pathToFileURL } from "node:url";
import { AgentBase } from "@signalwire/sdk";

const MCP_URL = process.env["MCP_URL"] ?? "";
const MCP_TOKEN = process.env["MCP_TOKEN"] ?? "";
if (!MCP_URL || !MCP_TOKEN) {
  throw new Error("MCP_URL and MCP_TOKEN are required; see .env.example");
}

type InboundCall = { call?: { from?: string } };

export class ServiceDesk extends AgentBase {
  constructor() {
    super({ name: "service-desk", route: "/service-desk" });
    this.promptAddSection("Role", { body:
      "You answer the phone for Ridgeline Cycles, a bike shop. Use your tools "
      + "to read the caller their repair bookings and to move one to another "
      + "day. Read back the booking and the new day before you move it. If you "
      + "have no booking tools, say the booking system is down and offer to "
      + "take a message." });

    // runs once per call, on a copy of this agent
    this.setDynamicConfigCallback((_query, body, _headers, agent) => {
      const caller = (body as InboundCall).call?.from ?? "";
      // In 2.0.5 the copy shares this list with every other call, and
      // addMcpServer appends to it. Without a new list, each caller's document
      // would carry the numbers of the callers before them.
      (agent as unknown as { _mcpServers: unknown[] })._mcpServers = [];
      (agent as AgentBase).addMcpServer(MCP_URL, { headers: {
        "Authorization": `Bearer ${MCP_TOKEN}`,
        "X-Caller-Number": caller,
      } });
    });
  }
}

export const agent = new ServiceDesk();

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  for (const name of ["SWML_BASIC_AUTH_USER", "SWML_BASIC_AUTH_PASSWORD"]) {
    if (!process.env[name]) throw new Error(`${name} is required; see .env.example`);
  }
  await agent.serve({ port: Number(process.env["PORT"] ?? 3000) });
}
