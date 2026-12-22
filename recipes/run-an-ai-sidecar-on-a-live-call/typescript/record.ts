/**
 * The recorder verify.py drives. It starts the server on a free port, posts each
 * request in argv[2] over HTTP, and prints the replies with every line the
 * server logged meanwhile. Expected values live in verify.py.
 */
import type { AddressInfo } from "node:net";
import { server } from "./index.js";

type Probe = { path: string; body: unknown; login?: string };
const probes = JSON.parse(process.argv[2] ?? "[]") as Probe[];
await new Promise<void>((done) => server.listen(0, "127.0.0.1", done));
const { port } = server.address() as AddressInfo;

const replies: unknown[] = [];
const screen: string[] = [];
const print = console.log;
console.log = (...parts: unknown[]) => { screen.push(parts.join(" ")); };
for (const { path, body, login } of probes) {
  const headers: Record<string, string> = { "content-type": "application/json" };
  if (login) headers["authorization"] = `Basic ${Buffer.from(login).toString("base64")}`;
  const res = await fetch(`http://127.0.0.1:${port}${path}`, {
    method: "POST", headers, body: JSON.stringify(body) });
  const text = await res.text();
  replies.push({ status: res.status, json: text ? JSON.parse(text) : null });
}
server.close();
print(JSON.stringify({ replies, screen }));
