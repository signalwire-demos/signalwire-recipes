"""Prove the claim without a network.

Claim: `take_payment` ends the AI session before `pay` starts, so no model is on
the call while the card is typed. The amount comes from the billing record, and
the card reaches one place, a connector that answers only signed requests.

Proof: the tool's result is compared to one written out here, with `transfer`
beside the `SWML` document, and sent again with an amount in the arguments. The
document validates against the SDK's schema. The connector then gets the request
body from the `pay` reference, signed here with both documented digests, and
tampered with. Everything each server prints is searched for the card.
"""
import base64
import contextlib
import hmac
import io
import json
import os
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
sys.path.insert(0, str(HERE / "python"))

import verifylib as V  # noqa: E402

USER, PASSWORD, KEY = "signalwire", "verify-only-password", "PSK_verify_only"
ENV = {"SWML_BASIC_AUTH_USER": USER, "SWML_BASIC_AUTH_PASSWORD": PASSWORD,
       "SIGNALWIRE_SIGNING_KEY": KEY, "PUBLIC_URL": "https://your-app.example.com/"}
os.environ.update(ENV)
CONNECTOR = "https://your-app.example.com/connector"
BASIC = base64.b64encode(f"{USER}:{PASSWORD}".encode()).decode()
LOGIN = {"Authorization": f"Basic {BASIC}"}

PAY_DOCUMENT = {"version": "1.0.0", "sections": {"main": [
    {"pay": {"payment_connector_url": CONNECTOR, "charge_amount": "84.20",
             "currency": "usd", "token_type": "one-time", "max_attempts": 3,
             "description": "Harborline bill, account 4471",
             "parameters": [{"name": "account", "value": "4471"}]}},
    {"switch": {"variable": "pay_result", "case": {"success": [{"play": {
        "url": "say:Your payment went through. Thank you. Goodbye."}}]},
        "default": [{"play": {"url": "say:We could not confirm that payment. Check "
                                     "your account before you try again. Goodbye."}}]}},
    {"hangup": {}}]}}
STARTED = {"response": "The caller will type the card on the keypad.",
           "action": [{"SWML": PAY_DOCUMENT, "transfer": "true"}]}
NO_BILL = {"response": "NO_BILL: nothing is due for this phone number."}
CALLER, STRANGER = "+15555550142", "+15555550177"

CARD, DECLINED, CVV = "4242424242424242", "4000000000000002", "731"


def tool(name, caller, args=None):
    body = json.dumps({"function": name, "call_id": "c1", "caller_id_num": caller,
                       "argument": {"parsed": [args or {}], "raw": "{}"}})
    return {"path": "/billing/swaig", "body": body, "headers": LOGIN}


def card_request(transaction, number=CARD, digest="sha256", key=KEY, url=CONNECTOR,
                 sent=None):
    """The connector request body in signalwire.com/docs/swml/reference/calling/pay."""
    body = json.dumps({
        "transaction_id": transaction, "method": "credit-card", "cardnumber": number,
        "cvv": CVV, "postal_code": "98101", "expiry_month": "12", "expiry_year": "29",
        "description": "Harborline bill, account 4471", "chargeAmount": "84.20",
        "token_type": "one-time", "currency_code": "usd",
        "parameters": [{"account": "4471"}]})
    header = {"sha256": "X-SignalWire-SHA256-Signature",
              "sha1": "X-SignalWire-Signature"}.get(digest)
    headers = {}
    if header:
        headers[header] = hmac.new(key.encode(), (url + body).encode(), digest).hexdigest()
    return {"path": "/connector", "body": sent(body) if sent else body, "headers": headers}


both = card_request("t-both")
both["headers"]["X-SignalWire-SHA256-Signature"] = "0" * 64
both["headers"]["X-SignalWire-Signature"] = hmac.new(
    KEY.encode(), (CONNECTOR + both["body"]).encode(), "sha1").hexdigest()

CHARGED, REFUSED = "charged", {"status": 403, "json": {"error": "bad signature"}}
DECLINE = {"status": 402, "json": {"charge_id": None, "error_code": "card_declined",
                                   "error_message": "The card was declined."}}
CASES = [
    ("a caller with a bill hears the balance", tool("look_up_bill", CALLER),
     {"status": 200, "json": {"response": "The balance due is 84.20 dollars."}}),
    ("payment leaves the AI session", tool("take_payment", CALLER),
     {"status": 200, "json": STARTED}),
    ("an amount from the model changes nothing",
     tool("take_payment", CALLER, {"amount": "1.00", "charge_amount": "1.00"}),
     {"status": 200, "json": STARTED}),
    ("no bill, no payment", tool("take_payment", STRANGER), {"status": 200, "json": NO_BILL}),
    ("signed with SHA-256", card_request("t-1"), CHARGED),
    ("the same transaction again", card_request("t-1"), CHARGED),
    ("signed with SHA-1", card_request("t-2", digest="sha1"), CHARGED),
    ("a declined card", card_request("t-3", DECLINED), DECLINE),
    ("no signature", card_request("t-4", digest=None), REFUSED),
    ("another key", card_request("t-5", key="other"), REFUSED),
    ("signed for another URL", card_request("t-6", url=CONNECTOR + "/x"), REFUSED),
    ("the amount changed after signing",
     card_request("t-7", sent=lambda b: b.replace("84.20", "0.01")), REFUSED),
    ("a bad SHA-256 beside a good SHA-1", both, REFUSED),
]


def check(doc, replies, logged, label):
    ai = V.first(doc, "ai")
    tools = {f["function"]: f for f in ai["SWAIG"]["functions"]}
    assert set(tools) == {"look_up_bill", "take_payment"}, (label, set(tools))
    for name, fn in tools.items():
        assert not fn.get("parameters", {}).get("properties"), (label, name, fn)

    assert len(replies) == len(CASES), (label, len(replies))
    charges = []
    for (what, _probe, want), got in zip(CASES, replies):
        if want == CHARGED:
            assert got["status"] == 200, (label, what, got)
            charge_id = got["json"]["charge_id"]
            assert re.fullmatch(r"ch_[0-9a-f]{16}", charge_id), (label, what, charge_id)
            assert got["json"] == {"charge_id": charge_id, "error_code": None,
                                   "error_message": None}, (label, what, got)
            charges.append(charge_id)
        else:
            assert got == want, (label, what, got)
    first, again, other = charges
    assert first == again != other, (label, "one transaction is charged once", charges)

    # nothing either server prints or answers carries the card or its code
    # charge ids are random hex, so they are taken out before the search
    said = re.sub(r"ch_[0-9a-f]{16}", "", logged + json.dumps(replies))
    assert "card ending 4242" in logged, (label, logged)
    for secret in (CARD, DECLINED, CVV):
        assert secret not in said, (label, "a card value was written down")
    assert logged.count("t-1:") == 1, (label, logged)


def refuses(command, cwd):
    """The app will not start on a URL whose signature could never match."""
    for url in ("https://user:secret@your-app.example.com", "http://your-app.example.com"):
        run = subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=60,
                             env={**os.environ, "PUBLIC_URL": url})
        said = run.stdout + run.stderr
        assert run.returncode and "hold no credentials" in said, (command, url, said[-300:])


def main():
    V.sdk_banner()
    sdk = str(pathlib.Path(sys.modules["signalwire"].__file__).parent.parent)
    os.environ["PYTHONPATH"] = sdk
    refuses([sys.executable, "-c", "import app"], HERE / "python")
    V.validate_swml(PAY_DOCUMENT)
    probes = [probe for _, probe, _ in CASES]

    from fastapi.testclient import TestClient
    import app as recipe
    V.assert_basic_auth_from_env(recipe.agent)
    client = TestClient(recipe.app)
    out = io.StringIO()
    replies = []
    with contextlib.redirect_stdout(out):
        for p in probes:
            res = client.post(p["path"], content=p["body"],
                              headers={"content-type": "application/json", **p["headers"]})
            replies.append({"status": res.status_code, "json": res.json()})
        served = client.post("/billing/", json={}, headers=LOGIN)
    assert served.status_code == 200, served.status_code
    V.validate_swml(served.json())
    check(served.json(), replies, out.getvalue(), "python")

    node = V.node_surface(HERE, json.dumps(probes), env=ENV)
    if node is None:
        note = "typescript not run (npm ci in typescript/ first)"
    else:
        V.validate_swml(node["doc"])
        check(node["doc"], node["replies"], "\n".join(node["logged"]), "typescript")
        refuses(["node", "dist/record.js", "[]"], HERE / "typescript")
        note = "typescript gives the same thirteen replies"
    print("ok: take_payment has no arguments and hands the call to pay for 84.20 with "
          "transfer beside the document; the connector charges a signed request once, "
          f"refuses five bad ones and writes down four digits of the card; {note}")


if __name__ == "__main__":
    main()
