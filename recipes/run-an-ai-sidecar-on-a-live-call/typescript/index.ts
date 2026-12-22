/**
 * Run an AI sidecar on a live call.
 *
 * A caller reaches a support agent, and `ai_sidecar` listens to both of them.
 * It has no voice. After each customer turn it either posts one line of advice
 * to /events or calls its built-in `sidecar_skip` tool and stays quiet. When
 * the advice needs a fact, the model calls `check_outage` on /swaig.
 *
 * In SWML the verb attaches and returns, so it goes before `connect`: anything
 * after `connect` waits until the bridged call is over.
 *
 * Written against node:http. The document is plain JSON and needs no SDK.
 */
import "dotenv/config";
import { timingSafeEqual } from "node:crypto";
import { createServer, type IncomingMessage } from "node:http";
import { pathToFileURL } from "node:url";

type Json = Record<string, any>;

function required(name: string): string {
  const value = process.env[name];
  if (!value) throw new Error(`${name} is required; see .env.example`);
  return value;
}
const USER = required("SWML_BASIC_AUTH_USER");
const PASSWORD = required("SWML_BASIC_AUTH_PASSWORD");
const PUBLIC_URL = required("PUBLIC_URL");
const FROM_NUMBER = required("FROM_NUMBER");
const AGENT_NUMBER = required("AGENT_NUMBER");

const PROMPT =
  "You coach a support agent at Harborline, an internet provider. After each "
  + "customer turn, give the agent one short sentence they can act on. When the "
  + "customer says their ZIP code, call check_outage before you advise. If you "
  + "have nothing useful to add, call sidecar_skip.";

// Stands in for your network status system.
const OUTAGES = new Map([
  ["98101", "Fiber cut in 98101. Crew on site, repair expected by 6 PM."],
]);

/** This server's URL with the credentials SignalWire needs to call it. */
export function publicUrl(path: string) {
  const base = new URL(PUBLIC_URL);
  const login = `${encodeURIComponent(USER)}:${encodeURIComponent(PASSWORD)}`;
  return `${base.protocol}//${login}@${base.host}${path}`;
}

export function sidecar() {
  return {
    prompt: PROMPT,
    lang: "en-US",
    url: publicUrl("/events"),
    hints: ["Harborline", "ZIP code", "router"],
    // a tool's result can inform the advice but cannot move the call
    params: { act_on_channel: false },
    SWAIG: {
      defaults: { web_hook_url: publicUrl("/swaig") },
      functions: [{
        function: "check_outage",
        description: "Check for a network outage in a ZIP code.",
        parameters: {
          type: "object",
          properties: { zip: { type: "string",
                               description: "Five digits, such as 98101." } },
          required: ["zip"],
        },
      }],
    },
  };
}

export function document() {
  return { version: "1.0.0", sections: { main: [
    { answer: {} },
    { ai_sidecar: sidecar() },
    { connect: { from: FROM_NUMBER, to: AGENT_NUMBER } },
    { hangup: {} },
  ] } };
}

/** The sidecar does not check arguments against the schema, so this does. */
export function checkOutage(args: Json) {
  const zip = args["zip"];
  if (typeof zip !== "string" || !/^[0-9]{5}$/.test(zip)) {
    return "That is not a five digit ZIP code. Advise the agent to ask for it again.";
  }
  return OUTAGES.get(zip) ?? `No outage reported in ${zip}.`;
}

/** What the agent's screen shows for one callback, or undefined for the rest. */
function forScreen(payload: Json) {
  const event = payload["sidecar_event"] ?? {};  // transcription events have none
  const texts: Record<string, () => string> = {
    insight: () => event.raw ?? "",
    error: () => `Coaching problem: ${event.error_reason ?? "unknown"}`,
    final: () => `Coaching ended: ${event.stop_reason ?? "unknown"}`,
  };
  const text = texts[event.type]?.();
  if (text === undefined) return undefined;
  return { call_id: event.channel_data?.call_id, type: event.type as string, text };
}

function loggedIn(req: IncomingMessage) {
  const login = Buffer.from(`${USER}:${PASSWORD}`).toString("base64");
  const want = Buffer.from(`Basic ${login}`);
  const sent = Buffer.from(req.headers.authorization ?? "");
  return sent.length === want.length && timingSafeEqual(sent, want);
}

async function readJson(req: IncomingMessage): Promise<Json> {
  const chunks: Buffer[] = [];
  for await (const chunk of req) chunks.push(chunk as Buffer);
  return JSON.parse(Buffer.concat(chunks).toString() || "{}");
}

/** One request in, a status and a JSON body out. */
async function route(req: IncomingMessage): Promise<[number, unknown?]> {
  if (!loggedIn(req)) return [401];
  if (req.method !== "POST") return [405];
  const body = await readJson(req);
  if (req.url === "/call") return [200, document()];
  if (req.url === "/swaig") {
    if (body["function"] !== "check_outage") {
      return [200, { response: "There is no tool with that name." }];
    }
    return [200, { response: checkOutage(body["argument"]?.parsed?.[0] ?? {}) }];
  }
  if (req.url === "/events") {
    const line = forScreen(body);
    if (line) console.log(`[${line.call_id}] ${line.text}`);  // push to your UI here
    return [204];
  }
  return [404];
}

export const server = createServer(async (req, res) => {
  // node:http does not await this listener: an error that escapes ends the process
  const [status, body] = await route(req).catch((): [number] => [400]);
  const auth = status === 401 ? { "www-authenticate": 'Basic realm="sidecar"' } : {};
  res.writeHead(status, { "content-type": "application/json", ...auth });
  res.end(body === undefined ? undefined : JSON.stringify(body));
});

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  server.listen(Number(process.env["PORT"] ?? 8080));
}
