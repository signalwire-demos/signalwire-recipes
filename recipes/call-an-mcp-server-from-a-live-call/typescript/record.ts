/**
 * The recorder verify.py drives. It posts each call request in argv[2] to the
 * agent's own route, one after another, and prints the documents it serves.
 * Expected values live in verify.py.
 */
import { agent } from "./index.js";

const user = process.env["SWML_BASIC_AUTH_USER"] ?? "";
const password = process.env["SWML_BASIC_AUTH_PASSWORD"] ?? "";
const auth = "Basic " + Buffer.from(`${user}:${password}`).toString("base64");
const app = agent.getApp();

const docs: unknown[] = [];
for (const body of JSON.parse(process.argv[2] ?? "[]") as unknown[]) {
  const res = await app.fetch(new Request("http://local/service-desk/", {
    method: "POST", headers: { Authorization: auth, "content-type": "application/json" },
    body: JSON.stringify(body) }));
  docs.push(await res.json());
}
console.log(JSON.stringify({ docs, deployed: agent.getMcpServers() }));
