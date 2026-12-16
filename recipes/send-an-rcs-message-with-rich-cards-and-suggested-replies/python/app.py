"""Send an RCS message with rich cards and suggested replies.

RCS goes out on the endpoint that sends SMS: POST /api/messaging/messages.
The `from` field picks the channel. A phone number sends SMS; the ID of an RCS
agent sends RCS. Plain text rides in `body`. A card, a carousel or text with
suggestions rides in `content`, and a request carries one of the two, never
both.

The SDK's REST client has no wrapper for this path in 3.0.1, so the request
goes through the HTTP client the namespaces share.

Written against signalwire-sdk 3.0.1 (RestClient) and the REST spec as
published on 2026-12-16, vendored as tools/openapi/rest-2026-12.json.

    python app.py text +15551230100 "Your order has shipped."
    python app.py card +15551230100
    python app.py carousel +15551230100
"""
import json
import os
import re
import sys

from dotenv import load_dotenv
from signalwire.rest import RestClient

# the SDK does not read .env for you
load_dotenv()

# RestClient() reads SIGNALWIRE_PROJECT_ID / SIGNALWIRE_API_TOKEN /
# SIGNALWIRE_SPACE from the environment (signalwire/rest/client.py).
client = RestClient()

# The spec's limits. Past them the platform answers 422, so the helpers refuse
# the value before any request is made.
MAX_BODY = 3072
MAX_TITLE = 200
MAX_SUBTITLE = 2000
MAX_CARDS = 10
MAX_CAROUSEL_ACTIONS = 3
WEBVIEWS = ("browser", "full", "half", "tall")


def agent_id():
    """The agent's ID from its page in the Dashboard. It is a UUID, not a
    phone number, and it is what makes the message RCS."""
    agent = os.environ.get("RCS_AGENT_ID", "")
    if not agent:
        raise ValueError("RCS_AGENT_ID is not set")
    # a phone number here would send SMS, so anything but a UUID is refused
    if not re.fullmatch("[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}", agent.lower()):
        raise ValueError("RCS_AGENT_ID must be the agent's UUID, not a phone number")
    return agent


def units(text):
    """Length the way the spec counts it: a character outside the Basic
    Multilingual Plane, most emoji included, counts as two."""
    return len(text.encode("utf-16-le")) // 2


def reply(title):
    """A suggested reply. A tap comes back to the agent as an inbound message."""
    return {"type": "reply", "title": title}


def open_url(title, url, webview=None):
    """A button that opens a URL: in the browser, or in a webview inside the
    messaging app at full, half or tall height."""
    action = {"type": "url", "title": title, "url": url}
    if webview is not None:
        if webview not in WEBVIEWS:
            raise ValueError(f"webview must be one of {', '.join(WEBVIEWS)}")
        action["webview"] = webview
    return action


def checked(one_card):
    """The spec's limits on a card, held however the card was built."""
    if units(one_card["title"]) > MAX_TITLE:
        raise ValueError(f"a card title is at most {MAX_TITLE} characters")
    if units(one_card.get("subtitle") or "") > MAX_SUBTITLE:
        raise ValueError(f"a card subtitle is at most {MAX_SUBTITLE} characters")
    return one_card


def card(title, subtitle=None, media=None, actions=None):
    """One rich card: a title, with an optional subtitle, image and buttons."""
    out = {"title": title}
    for key, value in (("subtitle", subtitle), ("media", media), ("actions", actions)):
        if value:
            out[key] = value
    return checked(out)


def carousel(cards, actions=None):
    """A row of cards the recipient scrolls sideways, with up to three
    suggestions under it."""
    if not 1 <= len(cards) <= MAX_CARDS:
        raise ValueError(f"a carousel holds 1 to {MAX_CARDS} cards")
    content = {"type": "carousel", "cards": [checked(c) for c in cards]}
    if actions:
        if len(actions) > MAX_CAROUSEL_ACTIONS:
            raise ValueError(
                f"a carousel takes at most {MAX_CAROUSEL_ACTIONS} suggestions")
        content["actions"] = list(actions)
    return content


def send(to, body=None, content=None, status_callback=None):
    """Send one RCS message from the agent: `body` or `content`, not both."""
    if (body is None) == (content is None):
        raise ValueError("send body for plain text or content for rich content, "
                         "one of the two")
    message = {"to": to, "from": agent_id()}
    if body is not None:
        if units(body) > MAX_BODY:
            raise ValueError(f"an RCS body is at most {MAX_BODY} characters")
        message["body"] = body
    else:
        message["content"] = content
    if status_callback:
        message["status_callback"] = status_callback
    # 3.0.1 wraps no method for this path, so the request goes through the
    # HTTP client every namespace shares
    return client._http.post("/api/messaging/messages", body=message)


def send_text(to, body, status_callback=None):
    return send(to, body=body, status_callback=status_callback)


def send_card(to, one_card, status_callback=None):
    """A single card is the card's own fields beside `type: card`."""
    return send(to, content={"type": "card", **checked(one_card)},
                status_callback=status_callback)


def send_carousel(to, cards, actions=None, status_callback=None):
    return send(to, content=carousel(cards, actions),
                status_callback=status_callback)


SHIPPED = card(
    "Your order has shipped", subtitle="Arriving Thursday",
    media="https://example.com/box.png",
    actions=[reply("Track it"),
             open_url("View order", "https://example.com/orders/1042", "half")])


def main(argv):
    if len(argv) < 2 or argv[0] not in ("text", "card", "carousel"):
        raise SystemExit("usage: python app.py text|card|carousel <to> [body]")
    kind, to = argv[0], argv[1]
    if kind == "text":
        out = send_text(to, argv[2] if len(argv) > 2 else "Your order has shipped.")
    elif kind == "card":
        out = send_card(to, SHIPPED)
    else:
        returns = card("Start a return", actions=[reply("Return an item")])
        out = send_carousel(to, [SHIPPED, returns], [reply("Talk to a person")])
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main(sys.argv[1:])
