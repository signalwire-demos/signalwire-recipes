/**
 * Take a payment without the model seeing the card.
 *
 * The model decides when to start a payment. `take_payment` then ends the AI
 * session and hands the call to a document that runs `pay`, which collects the
 * card on the keypad and posts it to /connector on this server. By the time the
 * caller types a digit there is no model on the call.
 *
 * The tool takes no arguments. The amount comes from the billing record for the
 * caller's number, so nothing the model says can change it.
 *
 * Written against @signalwire/sdk 2.0.5.
 */
import "dotenv/config";
import { createHmac, randomUUID, timingSafeEqual } from "node:crypto";
import { pathToFileURL } from "node:url";
import { AgentBase, FunctionResult } from "@signalwire/sdk";

type Json = Record<string, any>;
type Bill = { account: string; due: string };

const PUBLIC_URL = (process.env["PUBLIC_URL"] ?? "").replace(/\/+$/, "");
const SIGNING_KEY = process.env["SIGNALWIRE_SIGNING_KEY"] ?? "";
if (!PUBLIC_URL || !SIGNING_KEY) {
  throw new Error("PUBLIC_URL and SIGNALWIRE_SIGNING_KEY are required; "
                  + "see .env.example");
}
// SignalWire drops credentials from the URL before it signs, so they would
// make every signature here look wrong
if (!PUBLIC_URL.startsWith("https://") || PUBLIC_URL.includes("@")) {
  throw new Error("PUBLIC_URL must start with https:// and hold no credentials");
}
const CONNECTOR_URL = `${PUBLIC_URL}/connector`;

// Stands in for your billing system, keyed by the caller's number.
const BILLS = new Map<string, Bill>([
  ["+15555550142", { account: "4471", due: "84.20" }],
]);
// transaction_id -> the reply already given for it
const CHARGES = new Map<string, { status: 200 | 402; reply: Json }>();

/** The SWML the call runs after the AI session has ended. */
export function paymentDocument(bill: Bill) {
  return { version: "1.0.0", sections: { main: [
    { pay: {
      payment_connector_url: CONNECTOR_URL,
      charge_amount: bill.due,
      currency: "usd",
      token_type: "one-time",
      max_attempts: 3,
      description: `Harborline bill, account ${bill.account}`,
      parameters: [{ name: "account", value: bill.account }],
    } },
    { switch: {
      variable: "pay_result",
      case: { success: [{ play: {
        url: "say:Your payment went through. Thank you. Goodbye." } }] },
      // a lost reply looks like a failure here even if the card was charged
      default: [{ play: {
        url: "say:We could not confirm that payment. Check your account "
           + "before you try again. Goodbye." } }],
    } },
    { hangup: {} },
  ] } };
}

const NO_BILL = "NO_BILL: nothing is due for this phone number.";
const billFor = (raw: Json) => BILLS.get(String(raw["caller_id_num"] ?? ""));

export class BillingLine extends AgentBase {
  constructor() {
    super({ name: "billing-line", route: "/billing" });
    this.promptAddSection("Role", { body:
      "You take bill payments for Harborline, an internet provider. Call "
      + "look_up_bill, tell the caller what they owe, and ask if they want to "
      + "pay it now by card. If they say yes, call take_payment. Never ask for "
      + "a card number. If the caller starts to read one out, stop them and say "
      + "they will type it on the keypad." });
    this.defineTool({
      name: "look_up_bill",
      description: "Get the balance due for the number that is calling.",
      parameters: { type: "object", properties: {} },
      handler: (_args, raw) => {
        const bill = billFor(raw as Json);
        return new FunctionResult(
          bill ? `The balance due is ${bill.due} dollars.` : NO_BILL);
      },
    });
    this.defineTool({
      name: "take_payment",
      description: "Start the card payment, once the caller has agreed.",
      parameters: { type: "object", properties: {} },
      handler: (_args, raw) => {
        const bill = billFor(raw as Json);
        if (!bill) return new FunctionResult(NO_BILL);
        const result = new FunctionResult("The caller will type the card on the keypad.");
        // transfer sits beside SWML: it ends the AI session before pay starts
        result.action.push({ SWML: paymentDocument(bill), transfer: "true" });
        return result;
      },
    });
  }
}

/** hex(HMAC(signing key, connector URL + raw body)), SHA-256 when sent. */
function signedBySignalWire(headers: Headers, rawBody: string) {
  const digests = [["x-signalwire-sha256-signature", "sha256"],
                   ["x-signalwire-signature", "sha1"]] as const;
  for (const [name, digest] of digests) {
    const header = headers.get(name);
    if (header === null) continue;
    const want = Buffer.from(createHmac(digest, SIGNING_KEY)
      .update(CONNECTOR_URL + rawBody).digest("hex"));
    const sent = Buffer.from(header);
    return sent.length === want.length && timingSafeEqual(sent, want);
  }
  return false;
}

/**
 * Stands in for your payment processor. Send your processor transaction_id as
 * its idempotency key.
 */
function charge(payment: Json): { id: string | null; code: string | null } {
  if (payment["cardnumber"] === "4000000000000002") {
    return { id: null, code: "card_declined" };
  }
  return { id: `ch_${randomUUID().replaceAll("-", "").slice(0, 16)}`, code: null };
}

export const agent = new BillingLine();
export const app = agent.getApp();

app.post("/connector", async (c) => {
  const rawBody = await c.req.text();
  if (!signedBySignalWire(c.req.raw.headers, rawBody)) {
    return c.json({ error: "bad signature" }, 403);
  }
  const payment = JSON.parse(rawBody) as Json;
  const transaction = String(payment["transaction_id"]);
  let done = CHARGES.get(transaction);
  if (!done) {
    const { id, code } = charge(payment);
    done = { status: code ? 402 : 200, reply: {
      charge_id: id, error_code: code,
      error_message: code ? "The card was declined." : null } };
    CHARGES.set(transaction, done);
    // the last four digits are the most this server ever writes down
    console.log(`${transaction}: ${payment["chargeAmount"]} on card ending `
                + `${String(payment["cardnumber"]).slice(-4)}: ${code ?? id}`);
  }
  return c.json(done.reply, done.status);
});

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  for (const name of ["SWML_BASIC_AUTH_USER", "SWML_BASIC_AUTH_PASSWORD"]) {
    if (!process.env[name]) throw new Error(`${name} is required; see .env.example`);
  }
  await agent.serve({ port: Number(process.env["PORT"] ?? 3000) });
}
