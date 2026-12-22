"""Prove the claim without a network.

Claim: one table of tools serves a phone agent and an MCP client. The same
function answers both, the tool that acts on a live call is not offered over
MCP, and /mcp has a token of its own.

Proof: the two servers get the same list of requests, and every status and body
is compared to one written out here. The list covers the handshake, both doors
to `order_status`, a call to the tool that is not shared, and each request the
MCP transport says to refuse.
"""
import base64
import json
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
sys.path.insert(0, str(HERE / "python"))

import verifylib as V  # noqa: E402

USER, PASSWORD = "signalwire", "verify-only"
ENV = {"SWML_BASIC_AUTH_USER": USER, "SWML_BASIC_AUTH_PASSWORD": PASSWORD,
       "MCP_TOKEN": "verify-token", "SHOP_NUMBER": "+15555550199"}
os.environ.update(ENV)

BASIC = "Basic " + base64.b64encode(f"{USER}:{PASSWORD}".encode()).decode()
TOKEN = {"Authorization": "Bearer verify-token"}
READY = "Order 1042 is a touring bike. It is built and ready to collect."
MISSING = "NOT_FOUND: no order has that number."
SCHEMA = {"type": "object", "required": ["order_number"], "properties": {
    "order_number": {"type": "string", "description": "Such as 1042."}}}


def mcp(method, params=None, headers=TOKEN, **over):
    message = {"jsonrpc": "2.0", "id": 7, "method": method, "params": params or {}, **over}
    return {"path": "/mcp", "headers": headers,
            "body": json.dumps({k: v for k, v in message.items() if v is not None})}


def swaig(name, args):
    return {"path": "/orders/swaig", "headers": {"Authorization": BASIC},
            "body": json.dumps({"function": name, "call_id": "c1", "argument": {
                "parsed": [args], "raw": json.dumps(args)}})}


def result(value):
    return 200, {"jsonrpc": "2.0", "id": 7, "result": value}


def error(code, text, status=200, id_=7):
    return status, {"jsonrpc": "2.0", "id": id_, "error": {"code": code, "message": text}}


def said(text, failed=False):
    return result({"content": [{"type": "text", "text": text}], "isError": failed})


def hello(version):
    return result({"protocolVersion": version, "capabilities": {"tools": {}},
                   "serverInfo": {"name": "ridgeline-orders", "version": "1.0.0"}})


VERSIONS = "Supported versions: 2025-03-26, 2025-06-18, 2025-11-25"
CASES = [
    # the handshake
    ("a version it speaks", mcp("initialize", {"protocolVersion": "2025-06-18"}),
     hello("2025-06-18")),
    ("a version it does not", mcp("initialize", {"protocolVersion": "2099-01-01"}),
     hello("2025-11-25")),
    ("a notification", mcp("notifications/initialized", id=None), (202, None)),
    ("ping", mcp("ping"), result({})),
    # one function, two doors
    ("the list leaves out call_the_shop", mcp("tools/list"), result({"tools": [
        {"name": "order_status", "inputSchema": SCHEMA,
         "description": "Look up a Ridgeline Cycles order by its number."}]})),
    ("an order over MCP",
     mcp("tools/call", {"name": "order_status", "arguments": {"order_number": "1042"}}),
     said(READY)),
    ("the same order by phone", swaig("order_status", {"order_number": "1042"}),
     (200, {"response": READY})),
    ("no such order over MCP",
     mcp("tools/call", {"name": "order_status", "arguments": {"order_number": "9"}}),
     said(MISSING, failed=True)),
    ("no such order by phone", swaig("order_status", {"order_number": "9"}),
     (200, {"response": MISSING})),
    # the tool that needs a call
    ("call_the_shop over MCP", mcp("tools/call", {"name": "call_the_shop"}),
     error(-32602, "Unknown tool or arguments")),
    ("a name that is a list", mcp("tools/call", {"name": []}),
     error(-32602, "Unknown tool or arguments")),
    ("arguments that are a list",
     mcp("tools/call", {"name": "order_status", "arguments": ["1042"]}),
     error(-32602, "Unknown tool or arguments")),
    ("call_the_shop by phone", swaig("call_the_shop", {}), "connects"),
    # what the transport says to refuse
    ("no token", mcp("tools/list", headers={}), (401, None)),
    ("the wrong token", mcp("tools/list", headers={"Authorization": "Bearer no"}),
     (401, None)),
    ("the agent's own login", mcp("tools/list", headers={"Authorization": BASIC}),
     (401, None)),
    ("a web page", mcp("tools/list", headers={**TOKEN, "Origin": "https://evil.example"}),
     (403, None)),
    ("an empty Origin", mcp("tools/list", headers={**TOKEN, "Origin": ""}), (403, None)),
    ("a revision with no handshake",
     mcp("tools/list", headers={**TOKEN, "MCP-Protocol-Version": "2026-07-28"}),
     error(-32600, VERSIONS, 400, None)),
    ("not JSON", {"path": "/mcp", "headers": TOKEN, "body": "{"},
     error(-32700, "Parse error", 400, None)),
    ("a batch", {"path": "/mcp", "headers": TOKEN, "body": "[]"},
     error(-32600, "Send one JSON-RPC 2.0 message", 400, None)),
    ("an unknown method", mcp("resources/list"), error(-32601, "Method not found")),
    # the token opens /mcp and nothing else
    ("the MCP token on the agent", {"path": "/orders/", "headers": TOKEN, "body": "{}"},
     401),
]


def check(doc, replies, label):
    V.validate_swml(doc)
    tools = {f["function"]: f for f in V.first(doc, "ai")["SWAIG"]["functions"]}
    assert set(tools) == {"order_status", "call_the_shop"}, (label, set(tools))
    assert tools["order_status"]["parameters"]["properties"] == SCHEMA["properties"]
    assert len(replies) == len(CASES), (label, len(replies))
    for (what, _probe, want), got in zip(CASES, replies):
        if want == "connects":
            assert got["json"]["response"] == "Putting you through to the shop."
            action = got["json"]["action"][0]
            assert action["transfer"] == "true", (label, what, action)
            assert V.first(action["SWML"], "connect")["to"] == "+15555550199", (label, what)
        elif isinstance(want, int):
            assert got["status"] == want, (label, what, got)
        else:
            assert (got["status"], got["json"]) == want, (label, what, got)


def main():
    V.sdk_banner()
    from fastapi.testclient import TestClient
    import app as recipe
    V.assert_basic_auth_from_env(recipe.agent)
    client = TestClient(recipe.app)
    replies = []
    for _, p, _ in CASES:
        res = client.post(p["path"], content=p["body"],
                          headers={"content-type": "application/json", **p["headers"]})
        try:
            body = res.json()
        except ValueError:
            body = None
        replies.append({"status": res.status_code, "json": body})
    assert client.get("/mcp", headers=TOKEN).status_code == 405, "GET opens a stream"
    check(json.loads(recipe.agent._render_swml()), replies, "python")

    probes = [p for _, p, _ in CASES]
    probes.append({"path": "/mcp", "headers": TOKEN, "body": "", "method": "GET"})
    node = V.node_surface(HERE, json.dumps(probes), env=ENV)
    if node is None:
        note = "typescript not run (npm ci in typescript/ first)"
    else:
        *posted, get = node["replies"]
        assert get["status"] == 405, ("typescript", "GET", get)
        check(node["doc"], posted, "typescript")
        note = "typescript gives the same twenty-three replies"
    print("ok: order_status answers the same over MCP and by phone; call_the_shop connects "
          "a caller and is unknown over MCP; a missing token, a wrong one, the agent's own "
          f"login, a web page and an unsupported revision are refused; {note}")


if __name__ == "__main__":
    main()
