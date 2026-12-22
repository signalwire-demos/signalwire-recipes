"""Take a payment without the model seeing the card.

The model decides when to start a payment. `take_payment` then ends the AI
session and hands the call to a document that runs `pay`, which collects the
card on the keypad and posts it to /connector on this server. By the time the
caller types a digit there is no model on the call.

The tool takes no arguments. The amount comes from the billing record for the
caller's number, so nothing the model says can change it.

Written against signalwire-sdk 3.0.1.
"""
import hashlib
import hmac
import json
import os
import uuid

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from signalwire import AgentBase, FunctionResult

load_dotenv()  # the SDK does not read .env for you

PUBLIC_URL = os.getenv("PUBLIC_URL", "").rstrip("/")
SIGNING_KEY = os.getenv("SIGNALWIRE_SIGNING_KEY", "")
if not PUBLIC_URL or not SIGNING_KEY:
    raise SystemExit("PUBLIC_URL and SIGNALWIRE_SIGNING_KEY are required; "
                     "see .env.example")
# SignalWire drops credentials from the URL before it signs, so they would
# make every signature here look wrong
if not PUBLIC_URL.startswith("https://") or "@" in PUBLIC_URL:
    raise SystemExit("PUBLIC_URL must start with https:// and hold no credentials")
CONNECTOR_URL = f"{PUBLIC_URL}/connector"

# Stands in for your billing system, keyed by the caller's number.
BILLS = {"+15555550142": {"account": "4471", "due": "84.20"}}
CHARGES = {}  # transaction_id -> the reply already given for it


def payment_document(bill):
    """The SWML the call runs after the AI session has ended."""
    return {"version": "1.0.0", "sections": {"main": [
        {"pay": {
            "payment_connector_url": CONNECTOR_URL,
            "charge_amount": bill["due"],
            "currency": "usd",
            "token_type": "one-time",
            "max_attempts": 3,
            "description": f"Harborline bill, account {bill['account']}",
            "parameters": [{"name": "account", "value": bill["account"]}],
        }},
        {"switch": {
            "variable": "pay_result",
            "case": {"success": [{"play": {
                "url": "say:Your payment went through. Thank you. Goodbye."}}]},
            # a lost reply looks like a failure here even if the card was charged
            "default": [{"play": {
                "url": "say:We could not confirm that payment. Check your account "
                       "before you try again. Goodbye."}}],
        }},
        {"hangup": {}},
    ]}}


class BillingLine(AgentBase):
    def __init__(self):
        super().__init__(name="billing-line", route="/billing")
        self.prompt_add_section(
            "Role",
            "You take bill payments for Harborline, an internet provider. Call "
            "look_up_bill, tell the caller what they owe, and ask if they want to "
            "pay it now by card. If they say yes, call take_payment. Never ask for "
            "a card number. If the caller starts to read one out, stop them and say "
            "they will type it on the keypad.",
        )

    def bill_for(self, raw_data):
        return BILLS.get((raw_data or {}).get("caller_id_num") or "")

    @AgentBase.tool(name="look_up_bill",
                    description="Get the balance due for the number that is calling.",
                    parameters={"type": "object", "properties": {}})
    def look_up_bill(self, args, raw_data):
        bill = self.bill_for(raw_data)
        if not bill:
            return FunctionResult("NO_BILL: nothing is due for this phone number.")
        return FunctionResult(f"The balance due is {bill['due']} dollars.")

    @AgentBase.tool(name="take_payment",
                    description="Start the card payment, once the caller has agreed.",
                    parameters={"type": "object", "properties": {}})
    def take_payment(self, args, raw_data):
        bill = self.bill_for(raw_data)
        if not bill:
            return FunctionResult("NO_BILL: nothing is due for this phone number.")
        result = FunctionResult("The caller will type the card on the keypad.")
        # transfer sits beside SWML: it ends the AI session before pay starts
        result.action.append({"SWML": payment_document(bill), "transfer": "true"})
        return result


def signed_by_signalwire(headers, raw_body):
    """hex(HMAC(signing key, connector URL + raw body)), SHA-256 when sent."""
    for name, digest in (("x-signalwire-sha256-signature", hashlib.sha256),
                         ("x-signalwire-signature", hashlib.sha1)):
        if name in headers:
            want = hmac.new(SIGNING_KEY.encode(), CONNECTOR_URL.encode() + raw_body,
                            digest).hexdigest()
            return hmac.compare_digest(headers[name].encode(), want.encode())
    return False


def charge(payment):
    """Stands in for your payment processor. Returns (charge_id, decline code).

    Send your processor transaction_id as its idempotency key."""
    if payment["cardnumber"] == "4000000000000002":
        return None, "card_declined"
    return f"ch_{uuid.uuid4().hex[:16]}", None


app = FastAPI()
agent = BillingLine()


@app.post("/connector")
async def connector(request: Request):
    raw_body = await request.body()
    if not signed_by_signalwire(request.headers, raw_body):
        return JSONResponse({"error": "bad signature"}, status_code=403)
    payment = json.loads(raw_body)
    transaction = payment["transaction_id"]
    if transaction not in CHARGES:
        charge_id, code = charge(payment)
        CHARGES[transaction] = (402 if code else 200, {
            "charge_id": charge_id, "error_code": code,
            "error_message": "The card was declined." if code else None})
        # the last four digits are the most this server ever writes down
        print(f"{transaction}: {payment['chargeAmount']} on card ending "
              f"{payment['cardnumber'][-4:]}: {code or charge_id}", flush=True)
    status, reply = CHARGES[transaction]
    return JSONResponse(reply, status_code=status)


app.include_router(agent.as_router(), prefix=agent.route)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "3000")))
