/**
 * The recorder verify.py drives. It sends each request in argv[2] to the app in
 * process and prints the replies. Expected values live in verify.py.
 */
import { agent, app } from "./index.js";

type Probe = { path: string; body: string; headers: Record<string, string>;
               method?: string };
const replies: unknown[] = [];
for (const { path, body, headers, method = "POST" } of
     JSON.parse(process.argv[2] ?? "[]") as Probe[]) {
  const res = await app.fetch(new Request(`http://local${path}`, {
    method, headers: { "content-type": "application/json", ...headers },
    ...(method === "POST" ? { body } : {}) }));
  const text = await res.text();
  let json: unknown = null;
  try { json = JSON.parse(text); } catch { /* an empty or plain text body */ }
  replies.push({ status: res.status, json });
}
console.log(JSON.stringify({ doc: JSON.parse(agent.renderSwml()), replies }));
