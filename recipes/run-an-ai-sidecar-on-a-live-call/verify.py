"""Prove the claim without a network.

Claim: `ai_sidecar` placed before `connect` attaches a listening AI to a call
between two people, and its advice reaches your server as `insight` callbacks.
It can look up a fact through one tool, and no tool result can move the call.

Proof: the document from Python, TypeScript and the hosted YAML is compared to
one written out here. The verb is checked against `SWML.Calling.AISidecarObject`
in the December 2026 REST spec, and the rest against the SDK's schema. The two
servers then answer the same tool and event requests, shaped by the spec's
webhook schemas, with and without the login.
"""
import contextlib
import io
import json
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
sys.path.insert(0, str(HERE / "python"))

import verifylib as V  # noqa: E402

SPEC = "rest-2026-12"
USER, PASSWORD = "signalwire", "choose-something-long"
ENV = {"SWML_BASIC_AUTH_USER": USER, "SWML_BASIC_AUTH_PASSWORD": PASSWORD,
       "PUBLIC_URL": "https://your-app.example.com",
       "FROM_NUMBER": "+15555550100", "AGENT_NUMBER": "+15555550199"}
os.environ.update(ENV)

HOST = "https://signalwire:choose-something-long@your-app.example.com"
VERB = {
    "prompt": "You coach a support agent at Harborline, an internet provider. After "
              "each customer turn, give the agent one short sentence they can act on. "
              "When the customer says their ZIP code, call check_outage before you "
              "advise. If you have nothing useful to add, call sidecar_skip.",
    "lang": "en-US",
    "url": f"{HOST}/events",
    "hints": ["Harborline", "ZIP code", "router"],
    "params": {"act_on_channel": False},
    "SWAIG": {
        "defaults": {"web_hook_url": f"{HOST}/swaig"},
        "functions": [{
            "function": "check_outage",
            "description": "Check for a network outage in a ZIP code.",
            "parameters": {"type": "object", "required": ["zip"], "properties": {
                "zip": {"type": "string",
                        "description": "Five digits, such as 98101."}}},
        }],
    },
}
DOCUMENT = {"version": "1.0.0", "sections": {"main": [
    {"answer": {}}, {"ai_sidecar": VERB},
    {"connect": {"from": "+15555550100", "to": "+15555550199"}}, {"hangup": {}}]}}

CALL_ID = "3a1f6b2e-8c4d-4e7a-9b1f-5d2c7e8a9f10"
CHANNEL = {"call_id": CALL_ID, "caller_id_number": "+15555550142"}
BAD_ZIP = "That is not a five digit ZIP code. Advise the agent to ask for it again."


def tool(name, args):
    return {"function": name, "call_id": CALL_ID, "channel_data": CHANNEL,
            "argument": {"parsed": [args], "raw": json.dumps(args)}}


def event(kind, **fields):
    return {"call_info": {"call_id": CALL_ID, "content_type": "text/json",
                          "content_disposition": "post_data",
                          "conversation_type": "voice"},
            "sidecar_event": {"type": kind, "ts": 1745870400123456, "tick_id": 7,
                              "channel_data": CHANNEL, **fields}}


TOOLS = [
    (tool("check_outage", {"zip": "98101"}),
     "Fiber cut in 98101. Crew on site, repair expected by 6 PM."),
    (tool("check_outage", {"zip": "10001"}), "No outage reported in 10001."),
    (tool("check_outage", {"zip": "9810"}), BAD_ZIP),
    (tool("check_outage", {"zip": "98101-4"}), BAD_ZIP),
    (tool("check_outage", {"zip": ["98101"]}), BAD_ZIP),
    (tool("check_outage", {}), BAD_ZIP),
    (tool("hangup_call", {}), "There is no tool with that name."),
]
TIP = "Tell them a crew is fixing a fiber cut and service returns by 6 PM."
EVENTS = [
    (event("insight", raw=TIP, iter=1, total_iters=2),
     f"[{CALL_ID}] {TIP}"),
    (event("error", error_reason="webhook_http_failure"),
     f"[{CALL_ID}] Coaching problem: webhook_http_failure"),
    (event("final", stop_reason="transcribe_close"),
     f"[{CALL_ID}] Coaching ended: transcribe_close"),
    (event("skip", reason="small talk"), None),
    (event("tool_call", name="check_outage"), None),
    ({"utterance": {"content": "hello"}}, None),   # transcription: no sidecar_event
]
LOGIN = f"{USER}:{PASSWORD}"
PROBES = (
    [{"path": "/call", "body": {}, "login": LOGIN}]
    + [{"path": "/swaig", "body": body, "login": LOGIN} for body, _ in TOOLS]
    + [{"path": "/events", "body": body, "login": LOGIN} for body, _ in EVENTS]
    + [{"path": path, "body": {}, "login": login}
       for path in ("/call", "/swaig", "/events") for login in (None, "signalwire:wrong")]
)
REPLIES = (
    [{"status": 200, "json": DOCUMENT}]
    + [{"status": 200, "json": {"response": text}} for _, text in TOOLS]
    + [{"status": 204, "json": None}] * len(EVENTS)
    + [401] * 6
)


def check(replies, screen, label):
    assert len(replies) == len(REPLIES), (label, len(replies))
    for probe, got, want in zip(PROBES, replies, REPLIES):
        if want == 401:
            assert got["status"] == 401, (label, probe["path"], got)
        else:
            assert got == want, (label, probe["path"], got)
    assert screen == [line for _, line in EVENTS if line], (label, screen)


def main():
    # the requests above are the ones the spec says SignalWire sends
    schemas = V.spec(SPEC)["components"]["schemas"]
    for body, _ in TOOLS:
        V.conforms(SPEC, "Webhooks.AI.AISidecarSwaigToolWebhookPayload", body)
    kinds = schemas["Webhooks.AI.AISidecarCallbackType"]["enum"]
    for body, _ in EVENTS[:-1]:
        assert body["sidecar_event"]["type"] in kinds, body

    # the verb is the documented one, key for key; the bundled schema predates it
    V.conforms(SPEC, "SWML.Calling.AISidecarObject", VERB)
    # and the same object attaches to a call in progress, over REST
    V.assert_documented(SPEC, "POST", "/api/calling/calls")
    attach = {"command": "calling.ai_sidecar", "id": CALL_ID, "params": VERB}
    variant = next(v for v in schemas["Calling.CallRequest"]["oneOf"]
                   if v["properties"]["command"].get("enum") == ["calling.ai_sidecar"])
    V.conforms(SPEC, variant, attach)
    sidecar = schemas["SWML.Calling.AISidecarParams"]["properties"]["act_on_channel"]
    assert sidecar["default"] is True, "false is a choice, not the default"
    V.validate_swml({"version": "1.0.0", "sections": {"main": [
        step for step in DOCUMENT["sections"]["main"] if "ai_sidecar" not in step]}})
    order = V.verb_names(DOCUMENT)
    assert order.index("ai_sidecar") < order.index("connect"), order

    hosted = V.load_yaml(HERE / "swml" / "agent.yaml")
    assert hosted == DOCUMENT, "swml/agent.yaml differs from the expected document"

    import app as recipe
    client = recipe.app.test_client()
    replies = []
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        for probe in PROBES:
            auth = tuple(probe["login"].split(":", 1)) if probe["login"] else None
            res = client.post(probe["path"], json=probe["body"], auth=auth)
            replies.append({"status": res.status_code, "json": res.get_json(silent=True)})
    check(replies, out.getvalue().splitlines(), "python")

    node = V.node_surface(HERE, json.dumps(PROBES), env=ENV)
    if node is None:
        note = "typescript not run (npm ci in typescript/ first)"
    else:
        check(node["replies"], node["screen"], "typescript")
        note = "typescript serves the same document and gives the same replies"
    print("ok: ai_sidecar sits before connect with act_on_channel false and conforms to "
          "the published spec; seven tool requests, six callbacks and six refused logins "
          f"answer as expected; the hosted YAML is the same document; {note}")


if __name__ == "__main__":
    main()
