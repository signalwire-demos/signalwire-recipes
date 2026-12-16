"""Prove the claim without a network.

Claim: RCS is sent on the endpoint that sends SMS, POST /api/messaging/messages.
The ID of an RCS agent in `from` is what makes the message RCS. Plain text
rides in `body`; a card, a carousel and their suggestions ride in `content`;
a request carries one of the two.

Proof: with the HTTP layer recorded, the helpers send a text, a card with a
status callback, a carousel, and a body of exactly the maximum length. Each
body is compared to the one written here, then walked against the published
schema: the RCS variant of the request, the `content` variant its `type`
selects, and the action variant each suggestion's `type` selects. Every key
must be documented, every required key present, every enum value and length
within the schema's. The limits the helpers refuse at are read from the spec
and compared, values exactly at them are built, and thirteen requests past
them, or with a phone number or nothing as the agent ID, send nothing. The TypeScript surface is held to the same bodies and refusals.
Expected values live here, not in the code under test.

The spec is the REST spec as published on 2026-12-16, vendored as
tools/openapi/rest-2026-12.json; the older tools/openapi/rest.json predates RCS.
"""
import json
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
sys.path.insert(0, str(HERE / "python"))

AGENT = "6f1d2c3b-4a59-4e87-9b0a-2c3d4e5f6a7b"
os.environ.update({"SIGNALWIRE_PROJECT_ID": "proj-1234", "SIGNALWIRE_API_TOKEN": "PT-test",
                   "SIGNALWIRE_SPACE": "example.signalwire.com", "RCS_AGENT_ID": AGENT})

import verifylib as V  # noqa: E402

SPEC = "rest-2026-12"
PATH = "/api/messaging/messages"
TO = "+15551230100"
TEXT = "Your order has shipped."
CALLBACK = "https://example.com/rcs/status"
CARD = {"title": "Your order has shipped", "subtitle": "Arriving Thursday",
        "media": "https://example.com/box.png",
        "actions": [{"type": "reply", "title": "Track it"},
                    {"type": "url", "title": "View order",
                     "url": "https://example.com/orders/1042", "webview": "half"}]}
RETURNS = {"title": "Start a return",
           "actions": [{"type": "reply", "title": "Return an item"}]}
UNDER = [{"type": "reply", "title": "Talk to a person"}]
LIMITS = {"body": 3072, "title": 200, "subtitle": 2000, "cards": 10,
          "carouselActions": 3, "webviews": ["browser", "full", "half", "tall"]}
# 1536 emoji are 3072 UTF-16 units: the longest body the spec takes
FULL = "\U0001F600" * (LIMITS["body"] // 2)
EXPECTED = [
    {"to": TO, "from": AGENT, "body": TEXT},
    {"to": TO, "from": AGENT, "content": {"type": "card", **CARD},
     "status_callback": CALLBACK},
    {"to": TO, "from": AGENT,
     "content": {"type": "carousel", "cards": [CARD, RETURNS], "actions": UNDER}},
    {"to": TO, "from": AGENT, "body": FULL},
]
REFUSALS = ("both", "neither", "longBody", "longTitle", "longSubtitle", "rawLongTitle",
            "rawCarouselTitle", "noCards", "tooManyCards", "tooManyActions",
            "badWebview", "phoneAgent", "noAgent")
JSON_TYPES = {"string": str, "number": (int, float), "integer": int, "boolean": bool}


def units(text):
    return len(text.encode("utf-16-le")) // 2


def conforms(spec, node, value, where):
    """Walk a value against its schema: documented keys only, required keys
    present, the `oneOf` variant its `type` selects, enums and lengths."""
    node = V._deref(spec, node)
    if "oneOf" in node:
        for variant in node["oneOf"]:
            variant = V._deref(spec, variant)
            if value.get("type") in V._deref(spec, variant["properties"]["type"])["enum"]:
                return conforms(spec, variant, value, where)
        raise AssertionError(f"{where}: no variant has type {value.get('type')!r}")
    if "properties" in node:
        assert isinstance(value, dict), f"{where}: not an object"
        unknown = set(value) - set(node["properties"])
        assert not unknown, f"{where}: undocumented {sorted(unknown)}"
        missing = set(node.get("required", [])) - set(value)
        assert not missing, f"{where}: missing required {sorted(missing)}"
        for key, item in value.items():
            conforms(spec, node["properties"][key], item, f"{where}.{key}")
    elif node.get("type") == "array":
        assert isinstance(value, list), f"{where}: not an array"
        for i, item in enumerate(value):
            conforms(spec, node["items"], item, f"{where}[{i}]")
    else:
        kind = JSON_TYPES.get(node.get("type"))
        if kind:
            assert isinstance(value, kind) and not (
                kind is not bool and isinstance(value, bool)), f"{where}: not {node['type']}"
        if "enum" in node:
            assert value in node["enum"], f"{where}: {value!r} not in {node['enum']}"
        if "maxLength" in node:
            assert units(value) <= node["maxLength"], f"{where}: too long"


def main():
    V.sdk_banner()
    import app as recipe

    # each helper hands back the platform's answer, the message it created
    answers = [{"id": f"msg-{n}", "kind": "rcs", "status": "queued"} for n in (1, 2, 3)]
    rec = V.record_everything(recipe.client, V.Recorder(responses=list(answers)))
    shipped = recipe.card(CARD["title"], CARD["subtitle"], CARD["media"],
                          [recipe.reply("Track it"),
                           recipe.open_url("View order", "https://example.com/orders/1042",
                                           "half")])
    returns = recipe.card("Start a return", actions=[recipe.reply("Return an item")])
    got = [recipe.send_text(TO, TEXT),
           recipe.send_card(TO, shipped, CALLBACK),
           recipe.send_carousel(TO, [shipped, returns], [recipe.reply("Talk to a person")])]
    assert got == answers, got
    recipe.send_text(TO, FULL)
    assert [(c["method"], c["path"]) for c in rec.calls] == [("POST", PATH)] * 4, rec.calls
    for sent, expected in zip(rec.calls, EXPECTED):
        assert sent["body"] == expected, str(sent["body"])[:300]

    # the endpoint, and what its own description says picks the channel
    spec = V.spec(SPEC)
    op = V.assert_documented(SPEC, "POST", PATH)
    assert "**RCS** when `from` is the ID of an" in op["description"], op["description"]
    schemas = spec["components"]["schemas"]
    request = schemas["Message.SendMessageRequest"]
    assert {"$ref": "#/components/schemas/Message.RcsMessageRequest"} in request["oneOf"]
    rcs = schemas["Message.RcsMessageRequest"]
    assert set(rcs["required"]) == {"to", "from"}, rcs["required"]
    assert V._deref(spec, rcs["properties"]["from"])["format"] == "uuid"
    assert "not both" in rcs["description"], rcs["description"]
    assert "`media` and `message_type` are not supported" in rcs["description"]
    for body in EXPECTED:
        conforms(spec, rcs, body, "request")
        assert ("body" in body) != ("content" in body), body

    # the limits the helpers refuse at are the spec's
    content = {V._deref(spec, v["properties"]["type"])["enum"][0]: v
               for v in schemas["Message.RcsContent"]["oneOf"]}
    assert set(content) == {"media", "location", "suggestions", "card", "carousel"}
    limits = {"body": recipe.MAX_BODY, "title": recipe.MAX_TITLE,
              "subtitle": recipe.MAX_SUBTITLE, "cards": recipe.MAX_CARDS,
              "carouselActions": recipe.MAX_CAROUSEL_ACTIONS,
              "webviews": list(recipe.WEBVIEWS)}
    assert limits == LIMITS, limits
    assert rcs["properties"]["body"]["maxLength"] == LIMITS["body"]
    assert "counts as two" in rcs["properties"]["body"]["description"]
    for where in (content["card"], schemas["Message.RcsCard"]):
        assert where["properties"]["title"]["maxLength"] == LIMITS["title"]
        assert where["properties"]["subtitle"]["maxLength"] == LIMITS["subtitle"]
        assert "title" in where["required"], where["required"]
    cards = content["carousel"]["properties"]
    assert "At least 1 and at most 10 cards" in cards["cards"]["description"]
    assert "Maximum 3" in cards["actions"]["description"]
    assert schemas["MessageRcsUrlActionWebview"]["enum"] == LIMITS["webviews"]
    # the reply to a send says which channel carried it, and RCS can be read
    created = V._deref(spec, op["responses"]["201"]["content"]["application/json"]["schema"])
    assert "rcs" in V._deref(spec, created["properties"]["kind"])["enum"]
    assert "read" in schemas["Message.MessageStatus"]["enum"]

    # values exactly at a limit are built; one past it is refused below
    full = recipe.card("t" * LIMITS["title"], "s" * LIMITS["subtitle"])
    recipe.carousel([full] * LIMITS["cards"],
                    [recipe.reply("x")] * LIMITS["carouselActions"])
    for view in LIMITS["webviews"]:
        assert recipe.open_url("Open", "https://example.com", view)["webview"] == view

    # past a limit, or with no agent, nothing is sent
    one = recipe.card("One")
    long_title = {"title": "t" * (LIMITS["title"] + 1)}
    attempts = {
        "both": lambda: recipe.send(TO, body="hi", content={"type": "card", **one}),
        "neither": lambda: recipe.send(TO),
        "longBody": lambda: recipe.send_text(TO, FULL + "\U0001F600"),
        "longTitle": lambda: recipe.card("t" * (LIMITS["title"] + 1)),
        "longSubtitle": lambda: recipe.card("One", "s" * (LIMITS["subtitle"] + 1)),
        # a card built by hand is held to the same limits as one from card()
        "rawLongTitle": lambda: recipe.send_card(TO, long_title),
        "rawCarouselTitle": lambda: recipe.send_carousel(TO, [long_title]),
        "noCards": lambda: recipe.send_carousel(TO, []),
        "tooManyCards": lambda: recipe.send_carousel(TO, [one] * (LIMITS["cards"] + 1)),
        "tooManyActions": lambda: recipe.send_carousel(
            TO, [one], [recipe.reply("x")] * (LIMITS["carouselActions"] + 1)),
        "badWebview": lambda: recipe.open_url("Open", "https://example.com", "quarter"),
    }
    assert set(attempts) | {"phoneAgent", "noAgent"} == set(REFUSALS)
    rec2 = V.record_everything(recipe.client, V.Recorder())
    for name, attempt in attempts.items():
        try:
            attempt()
        except ValueError:
            continue
        raise AssertionError(f"{name} was not refused")
    # a phone number in from would send SMS, so it is refused; so is no ID
    for bad in ("+15551230199", None):
        os.environ.pop("RCS_AGENT_ID")
        if bad:
            os.environ["RCS_AGENT_ID"] = bad
        try:
            recipe.send_text(TO, TEXT)
        except ValueError as exc:
            assert "RCS_AGENT_ID" in str(exc), exc
        else:
            raise AssertionError(f"sent with RCS_AGENT_ID={bad!r}")
        finally:
            os.environ["RCS_AGENT_ID"] = AGENT
    assert rec2.calls == [], rec2.calls

    plan = {"to": TO, "text": TEXT, "callback": CALLBACK, "card": CARD,
            "cards": [CARD, RETURNS]}
    node = V.node_surface(HERE, json.dumps(plan), env={"RCS_AGENT_ID": AGENT})
    if node is None:
        ts_note = "typescript not run (npm ci in typescript/ first)"
    else:
        assert [(c["method"], c["path"]) for c in node["captured"]] == [("POST", PATH)] * 4
        for sent, expected in zip(node["captured"], EXPECTED):
            assert sent["body"] == expected, str(sent["body"])[:300]
        assert node["limits"] == LIMITS, node["limits"]
        assert node["refused"] == {name: True for name in REFUSALS}, node["refused"]
        assert node["afterRefusals"] == 0, node
        assert node["returned"] == ["msg-1", "msg-2", "msg-3"], node["returned"]
        assert node["atLimits"] is True, node
        ts_note = ("typescript sends the same four bodies, returns the platform's "
                   "answers, holds the same limits and refuses the same thirteen requests")

    print(f"ok: four POSTs to {PATH} with the agent's ID in from: a text in body, a "
          f"card with two suggestions and a status callback in content, a carousel of "
          f"two cards, and a body of exactly {LIMITS['body']} UTF-16 units; every key, "
          f"enum value and length matches the published RCS schema; the refused limits "
          f"are the spec's own, values at them are built, and thirteen requests past them "
          f"or without an agent UUID send nothing; {ts_note}")


if __name__ == "__main__":
    main()
