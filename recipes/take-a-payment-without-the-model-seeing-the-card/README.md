# Take a card payment by phone without the AI seeing the card

> The agent tells the caller what they owe and asks if they want to pay. If they do, the AI session ends, and the caller types the card on the keypad.

**Scenario:** bill payment by phone

## What this demonstrates

No model is on the call while the card is typed. The agent's `take_payment` tool
ends the AI session and hands the call to a document that runs `pay`. That verb
collects the card and posts it to your payment connector.

The tool takes no arguments. The amount comes from the billing record for the
caller's number, so a caller cannot talk the agent into charging a dollar.

## How it works

`take_payment` returns one action with two keys, side by side:

```json
{"SWML": {"version": "1.0.0", "sections": {"main": [
   {"pay": {"payment_connector_url": "https://your-app.example.com/connector",
            "charge_amount": "84.20", "token_type": "one-time", "max_attempts": 3}},
   {"switch": {"variable": "pay_result", "case": {"success": ["..."]}}},
   {"hangup": {}}]}},
 "transfer": "true"}
```

`transfer` is what ends the session. Without it the document runs while the AI
session is still open. The SDK's `FunctionResult.pay()` helper builds that
second form, and SignalWire's documentation covers it. This recipe takes the
stricter one.

`pay` asks for the card number, expiry, security code and postal code in turn.
Then it posts them to `/connector`:

```json
{"transaction_id": "8c9d14d5-52ae-4e2e-b880-a14e6e1cda7d", "method": "credit-card",
 "cardnumber": "4242424242424242", "cvv": "123", "chargeAmount": "84.20",
 "parameters": [{"account": "4471"}]}
```

SignalWire signs that request with your project's signing key, over the
connector URL followed by the raw body. The connector checks the signature
before it reads anything. It answers `200` with a `charge_id`, or `402` with an
`error_code`.

A repeat of a `transaction_id` gets the first answer back, so a retry cannot
charge twice.

The caller hears one of two endings. The failure message does not say the card
was not charged, because the call cannot know that. If your connector charged
the card and its reply was lost, `pay_result` still reports an error.

## Run it

```bash
cd python
pip install -r requirements.txt
cp ../.env.example .env          # public URL, signing key, a password
python app.py                    # serves /billing/ and /connector
```

The TypeScript surface has the same routes, on Node 20.18.1 or newer:

```bash
cd typescript
npm ci
cp ../.env.example .env
npm start
```

Put your own phone number in `BILLS`. Point a SignalWire number's SWML webhook
at `https://<user>:<password>@<your-host>/billing/` and call it.

`charge` is a stand-in that approves every card except `4000000000000002`, so
use test card numbers only.

## Verify it

No network, no account.

```bash
python verify.py          # from the recipe folder, not python/
```

It asserts the following on both surfaces.

- `take_payment` declares no parameters, and an amount sent anyway changes nothing
- its result is the `pay` document with `transfer` beside it, for the billed amount
- a caller with no bill gets `NO_BILL` and no payment
- the connector accepts a request signed with either documented digest
- it refuses a missing signature, another key, another URL, a changed amount, and a bad SHA-256 beside a good SHA-1
- the same transaction sent twice is charged once
- nothing either server prints or answers contains a full card number or security code

It does not place a call, so the keypad prompts are SignalWire's to prove.

## Limitations

This does not make you PCI compliant. Your connector receives the full card
number and security code, which puts it in scope. SignalWire's
[payments guide](https://signalwire.com/docs/platform/voice/take-payments) lists
what the platform masks and what stays yours.

The model never receives the keypad digits. It does hear anything the caller
says, so a caller who reads the card aloud before the handoff has told the
model. The prompt asks the agent to stop them, and a prompt is a request.

SignalWire pauses a recording on this call during card entry. It does not pause
taps, streams or live transcription, so stop those before `pay`.

The caller's number picks the bill, and caller ID can be forged. Here that lets
a stranger hear a balance and pay it. Verify the caller first if your balances
are private.

`CHARGES` lives in memory. Keep it in your database before you run two copies.

## What to change first

Replace `charge` with a call to your payment processor, and pass
`transaction_id` as its idempotency key. To return the caller to an agent
afterwards, swap the last `hangup` for a `transfer` to that agent's URL.
