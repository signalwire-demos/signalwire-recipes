/**
 * Expose a voice AI agent as an MCP server.
 *
 * One table of tools has two doors. A phone call reaches all of them through the
 * agent. An MCP client, such as Claude, reaches the ones marked `shared` through
 * /mcp, and the same function runs either way.
 *
 * SDK 2.0.5 has an enableMcpServer() that lists every tool and checks no
 * credential on that route. The endpoint here is written out instead, which is
 * where the `shared` rule and the token go.
 *
 * Written against @signalwire/sdk 2.0.5.
 */
import "dotenv/config";
import { timingSafeEqual } from "node:crypto";
import { pathToFileURL } from "node:url";
import { AgentBase, FunctionResult } from "@signalwire/sdk";

type Json = Record<string, any>;
type Tool = {
  run: (args: Json) => string | FunctionResult;
  shared: boolean; description: string; parameters: Json;
};

const MCP_TOKEN = process.env["MCP_TOKEN"] ?? "";
const SHOP_NUMBER = process.env["SHOP_NUMBER"] ?? "";
if (!MCP_TOKEN || !SHOP_NUMBER) {
  throw new Error("MCP_TOKEN and SHOP_NUMBER are required; see .env.example");
}

// the MCP revisions that open with an initialize handshake, newest last
const VERSIONS = ["2025-03-26", "2025-06-18", "2025-11-25"];

const ORDERS = new Map([
  ["1042", "Order 1042 is a touring bike. It is built and ready to collect."],
  ["1043", "Order 1043 is a rear wheel. It is waiting for spokes until Friday."],
]);

const TOOLS = new Map<string, Tool>([
  ["order_status", {
    run: (args) => ORDERS.get(String(args["order_number"] ?? "").trim())
      ?? "NOT_FOUND: no order has that number.",
    shared: true,
    description: "Look up a Ridgeline Cycles order by its number.",
    parameters: { type: "object", required: ["order_number"], properties: {
      order_number: { type: "string", description: "Such as 1042." } } },
  }],
  // acts on a live call, and an MCP client does not have one
  ["call_the_shop", {
    run: () =>
      new FunctionResult("Putting you through to the shop.").connect(SHOP_NUMBER),
    shared: false,
    description: "Connect the caller to a person at the shop.",
    parameters: { type: "object", properties: {} },
  }],
]);

export class OrderLine extends AgentBase {
  constructor() {
    super({ name: "order-line", route: "/orders" });
    this.promptAddSection("Role", { body:
      "You answer the order line for Ridgeline Cycles, a bike shop. Ask for the "
      + "order number and call order_status. If the caller wants a person, call "
      + "call_the_shop." });
    for (const [name, tool] of TOOLS) {
      this.defineTool({ name, description: tool.description, parameters: tool.parameters,
        handler: (args) => {
          // 2.0.5 hands over `argument` as posted: {parsed: [args], raw}
          const posted = args as Json;
          const result = tool.run(posted["parsed"]?.[0] ?? posted);
          return typeof result === "string" ? new FunctionResult(result) : result;
        } });
    }
  }
}

/** One JSON-RPC request in, its result or error out. */
function answer(message: Json): Json {
  const params: Json = message["params"] ?? {};
  const shared = [...TOOLS].filter(([, tool]) => tool.shared);
  switch (message["method"]) {
    case "initialize": {
      const asked = params["protocolVersion"];
      return { result: {
        protocolVersion: VERSIONS.includes(asked) ? asked : VERSIONS.at(-1),
        capabilities: { tools: {} },
        serverInfo: { name: "ridgeline-orders", version: "1.0.0" } } };
    }
    case "ping":
      return { result: {} };
    case "tools/list":
      return { result: { tools: shared.map(([name, tool]) => (
        { name, description: tool.description, inputSchema: tool.parameters })) } };
    case "tools/call": {
      const tool = new Map(shared).get(params["name"]);
      const args = params["arguments"] ?? {};
      if (!tool || typeof args !== "object" || Array.isArray(args)) {
        return { error: { code: -32602, message: "Unknown tool or arguments" } };
      }
      const text = String(tool.run(args));
      return { result: { content: [{ type: "text", text }],
                         isError: text.startsWith("NOT_FOUND") } };
    }
    default:
      return { error: { code: -32601, message: "Method not found" } };
  }
}

function hasToken(header: string | undefined) {
  const sent = Buffer.from(header ?? "");
  const want = Buffer.from(`Bearer ${MCP_TOKEN}`);
  return sent.length === want.length && timingSafeEqual(sent, want);
}

export const agent = new OrderLine();
export const app = agent.getApp();

app.post("/mcp", async (c) => {
  if (c.req.header("origin") !== undefined) {
    return c.body(null, 403);  // a web page sent this, not an MCP client
  }
  if (!hasToken(c.req.header("authorization"))) {
    return c.body(null, 401, { "WWW-Authenticate": "Bearer" });
  }
  const refuse = (code: number, message: string) =>
    c.json({ jsonrpc: "2.0", id: null, error: { code, message } }, 400);
  if (!VERSIONS.includes(c.req.header("mcp-protocol-version") ?? VERSIONS[0]!)) {
    return refuse(-32600, "Supported versions: " + VERSIONS.join(", "));
  }
  let message: Json;
  try { message = JSON.parse(await c.req.text()); } catch {
    return refuse(-32700, "Parse error");
  }
  if (message?.["jsonrpc"] !== "2.0") {
    return refuse(-32600, "Send one JSON-RPC 2.0 message");
  }
  if (!("id" in message)) return c.body(null, 202);  // a notification has no reply
  return c.json({ jsonrpc: "2.0", id: message["id"], ...answer(message) });
});
// a GET asks for an event stream, and this server has nothing to push
app.get("/mcp", (c) => c.body(null, 405, { Allow: "POST" }));

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  for (const name of ["SWML_BASIC_AUTH_USER", "SWML_BASIC_AUTH_PASSWORD"]) {
    if (!process.env[name]) throw new Error(`${name} is required; see .env.example`);
  }
  await agent.serve({ port: Number(process.env["PORT"] ?? 3000) });
}
