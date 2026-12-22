/**
 * The recorder verify.py drives. It posts each request in argv[2] to the app in
 * process and prints the replies, along with everything the server logged.
 * Expected values live in verify.py.
 */
const logged: string[] = [];
const print = console.log;
console.log = (...parts: unknown[]) => { logged.push(parts.join(" ")); };

const { agent, app } = await import("./index.js");
type Probe = { path: string; body: string; headers: Record<string, string> };
const probes = JSON.parse(process.argv[2] ?? "[]") as Probe[];

const replies: unknown[] = [];
for (const { path, body, headers } of probes) {
  const res = await app.fetch(new Request(`http://local${path}`, {
    method: "POST", headers: { "content-type": "application/json", ...headers }, body }));
  const text = await res.text();
  let json: unknown = null;
  try { json = JSON.parse(text); } catch { /* a 401 is plain text */ }
  replies.push({ status: res.status, json });
}
print(JSON.stringify({ doc: JSON.parse(agent.renderSwml()), replies, logged }));
