# Send an RCS message with rich cards and suggested replies

> RCS goes out on the endpoint that sends SMS. The ID of an RCS agent in `from` makes the message RCS, and a `content` object carries the card, the carousel and the buttons.

**Scenario:** an order update the customer can answer with one tap

## What this demonstrates

RCS is sent with `POST /api/messaging/messages`, the endpoint that sends SMS.
The `from` field picks the channel: a phone number sends SMS, and the ID of an
RCS agent sends RCS.

- Plain text rides in `body`, up to 3072 characters.
- Rich content rides in `content`. Its `type` is `card`, `carousel`,
  `suggestions`, `media` or `location`.
- A request carries `body` or `content`, never both. `media` and
  `message_type` are not accepted on an RCS send.
- A card needs a `title` of up to 200 characters. It can add a `subtitle`, a
  `media` URL and `actions`.
- A carousel holds 1 to 10 cards, with up to 3 actions under the row.
- An action is a button. `reply` sends its title back to your agent as an
  inbound message. `url` opens a link, in the browser or in a `webview` of
  `full`, `half` or `tall` height.

The authority is the REST spec as published on 2026-12-16, vendored as
`tools/openapi/rest-2026-12.json`. Neither SDK wraps this path yet, so both
surfaces post through the client's own HTTP layer.

## How it works

```python
def send(to, body=None, content=None, status_callback=None):
    if (body is None) == (content is None):
        raise ValueError("send body or content, one of the two")
    message = {"to": to, "from": agent_id()}      # the agent's UUID, not a number
    if body is not None:
        message["body"] = body                    # length checked first, elided here
    else:
        message["content"] = content
    if status_callback:
        message["status_callback"] = status_callback
    return client._http.post("/api/messaging/messages", body=message)

def send_card(to, one_card, status_callback=None):
    return send(to, content={"type": "card", **checked(one_card)},
                status_callback=status_callback)
```

What the platform receives for the shipping card:

```json
POST /api/messaging/messages
{"to": "+15551230100", "from": "6f1d2c3b-4a59-4e87-9b0a-2c3d4e5f6a7b",
 "content": {"type": "card", "title": "Your order has shipped",
             "subtitle": "Arriving Thursday", "media": "https://example.com/box.png",
             "actions": [{"type": "reply", "title": "Track it"},
                         {"type": "url", "title": "View order",
                          "url": "https://example.com/orders/1042", "webview": "half"}]}}
```

The response is the message, and the helpers return it. The docs say a
successful send comes back with `kind: rcs` and `status: queued`, and that a
rejected one is a `422` with a `code`.

The helpers refuse a value past a spec limit before any request. The spec
counts a character outside the Basic Multilingual Plane as two, most emoji
included, so the helpers count the same way. They also refuse an
`RCS_AGENT_ID` that is not a UUID, because a phone number in `from` would
send SMS.

## Run it

You need an RCS agent first. Registration is a Dashboard form, and SignalWire
support turns the menu on for your space. The steps are in
[Register an RCS agent](https://signalwire.com/docs/platform/messaging/rcs/onboarding).
An agent that is in review can already send to its test devices.

```bash
cd python && pip install -r requirements.txt
cp ../.env.example .env          # add your credentials and RCS_AGENT_ID
python app.py text +15551230100 "Your order has shipped."
python app.py card +15551230100
python app.py carousel +15551230100
```

The TypeScript surface takes the same commands, on Node 20.18.1 or newer:

```bash
cd typescript && npm ci
cp ../.env.example .env          # add your credentials and RCS_AGENT_ID
npm start card +15551230100
```

## Verify it

```bash
python verify.py          # from the recipe folder, not python/
```

With the HTTP layer recorded, the verifier asserts:

- the helpers send four POSTs to `/api/messaging/messages`, each with the agent's ID in `from`
- the text travels in `body`, the card and the carousel in `content`, and no request has both
- every key sent is a documented property of the spec's RCS request, and `to` and `from` are its required fields
- the card, the carousel and each action match the schema variant their `type` selects
- the limits the helpers refuse at equal the spec's: 3072, 200, 2000, 10 cards, 3 actions and the four `webview` values
- a body of exactly 3072 UTF-16 units is sent, and one emoji more is refused
- a title, a subtitle, a carousel and its actions exactly at their limits are built
- thirteen requests send nothing: past a limit, with a card built by hand, or with a phone number or nothing as the agent ID
- each helper returns the platform's answer
- the spec lists `rcs` as a message `kind` and `read` as a message status
- the TypeScript surface sends the same four bodies and refuses the same thirteen requests

## Limitations

The verifier proves the requests, not the delivery. The platform documents
three limits. The first two are in
[Send RCS messages](https://signalwire.com/docs/platform/messaging/rcs/send-messages).
The third is in
[Receive RCS messages](https://signalwire.com/docs/platform/messaging/rcs/receive-messages).

- An agent sends to US numbers only. Canada and US territories are refused.
- Until the agent is launched, it reaches only its registered test devices. A send to any other number still answers `queued` and is not delivered.
- SignalWire does not fall back to SMS when an RCS message ends `failed` or `undelivered`. Send a new message from a phone number instead.

The spec defines three more action types that this recipe does not build:
`call`, `calendar` and `request_location`. Receiving a tapped reply is an
inbound message webhook, which `reply-to-an-inbound-sms` shows for SMS.

## What to change first

Pass `status_callback` to `send_card` and watch for `failed` or `undelivered`.
On either one, send the same news as an SMS from a phone number. That is the
fallback the platform leaves to you.
