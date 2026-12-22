"""Prove the claim without a network.

Claim: an agent with no tools of its own names an MCP server in its SWML, with a
bearer token and the caller's number as headers. The headers are set per call by
code, so the server limits every tool to that caller's records.

Proof: three call requests go to the agent one after another, and each document
must carry one server entry with that call's number and no other. The entry's
fields are compared to the published `mcp_servers` ones. This verifier then does
SignalWire's part: it takes the headers out of each document and uses them to
list and call the tools on the example MCP server.
"""
import copy
import json
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
sys.path.insert(0, str(HERE / "python"))

import verifylib as V  # noqa: E402

ENV = {"SWML_BASIC_AUTH_USER": "signalwire", "SWML_BASIC_AUTH_PASSWORD": "verify-only",
       "MCP_URL": "https://bookings.example.com/mcp", "MCP_TOKEN": "verify-token"}
os.environ.update(ENV)

CALLERS = ["+15555550142", "+15555550177", None]     # the last withholds its number
CALLS = [{"call": {"call_id": f"c{i}", **({"from": n} if n else {})}}
         for i, n in enumerate(CALLERS)]


def entry(number):
    return {"url": "https://bookings.example.com/mcp",
            "headers": {"Authorization": "Bearer verify-token",
                        "X-Caller-Number": number or ""}}


def check(docs, deployed, label):
    """One entry per document, this caller's, and nothing kept between calls."""
    for number, doc in zip(CALLERS, docs, strict=True):
        ai = V.first(doc, "ai")
        assert ai["SWAIG"]["mcp_servers"] == [entry(number)], (label, number, ai["SWAIG"])
        assert not ai["SWAIG"].get("functions"), (label, "the agent declares no tool")
        # the token and the number are for the server, so the prompt has neither
        prompt = json.dumps(ai["prompt"])
        assert "verify-token" not in prompt and "+1555" not in prompt, (label, prompt)
        # The bundled schema predates mcp_servers. The rest of the document has
        # to validate, and the entry is held to the published fields below.
        rest = copy.deepcopy(doc)
        V.first(rest, "ai")["SWAIG"].pop("mcp_servers")
        V.validate_swml(rest)
    assert deployed == [], (label, "a caller's headers outlived the call", deployed)


def speak_mcp(client, headers, name=None, args=None):
    """What an MCP client sends: the handshake, then a list or a call."""
    def send(method, params=None, **extra):
        return client.post("/mcp", headers=headers, json={
            "jsonrpc": "2.0", "method": method, "params": params or {}, **extra})
    hello = send("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                "clientInfo": {"name": "verify", "version": "1"}}, id=1)
    if hello.status_code != 200:
        return hello.status_code
    assert hello.get_json()["result"]["protocolVersion"] == "2025-06-18"
    ready = send("notifications/initialized")
    assert (ready.status_code, ready.data) == (202, b""), ready.data
    if name is None:
        return [t["name"] for t in send("tools/list", id=2).get_json()["result"]["tools"]]
    reply = send("tools/call", {"name": name, "arguments": args or {}}, id=2).get_json()
    return reply["result"]["content"][0]["text"]


def main():
    V.sdk_banner()
    fields = V.spec("rest-2026-12")["components"]["schemas"][
        "SWML.Calling.AISidecarMCPServer"]
    assert "sent exactly as written" in fields["properties"]["headers"]["description"]
    V.conforms("rest-2026-12", "SWML.Calling.AISidecarMCPServer", entry(CALLERS[0]))

    from fastapi.testclient import TestClient
    import app as recipe
    V.assert_basic_auth_from_env(recipe.agent)
    client = TestClient(recipe.agent.get_app())
    login = (ENV["SWML_BASIC_AUTH_USER"], ENV["SWML_BASIC_AUTH_PASSWORD"])
    docs = [client.post("/service-desk/", json=c, auth=login).json() for c in CALLS]
    check(docs, recipe.agent._mcp_servers, "python")

    # play SignalWire: the headers each document carries, against the real server
    import mcp_server
    server = mcp_server.app.test_client()
    first, second, withheld = [
        V.first(d, "ai")["SWAIG"]["mcp_servers"][0]["headers"] for d in docs]
    assert speak_mcp(server, first) == ["list_bookings", "move_booking"]
    assert speak_mcp(server, first, "list_bookings") == "R-310: brake service on Tuesday"
    assert speak_mcp(server, second, "list_bookings") == "R-311: wheel rebuild on Friday"
    nothing = "This caller has no booking with that id."
    move = {"booking_id": "R-310", "day": "Thursday"}
    assert speak_mcp(server, second, "move_booking", move) == nothing
    assert speak_mcp(server, withheld, "move_booking", move) == nothing
    assert speak_mcp(server, withheld, "list_bookings") == "This caller has no bookings."
    assert "Monday to Friday" in speak_mcp(
        server, first, "move_booking", {**move, "day": "Sunday"})
    assert speak_mcp(server, first, "list_bookings") == "R-310: brake service on Tuesday"
    assert speak_mcp(server, first, "move_booking", move) == (
        "Moved the brake service to Thursday.")
    assert speak_mcp(server, {**first, "Authorization": "Bearer wrong"}) == 401
    assert speak_mcp(server, {"X-Caller-Number": CALLERS[0]}) == 401
    assert speak_mcp(server, {**first, "Origin": "https://evil.example"}) == 403
    assert speak_mcp(server, {**first, "MCP-Protocol-Version": "2026-07-28"}) == 400

    node = V.node_surface(HERE, json.dumps(CALLS), env=ENV)
    if node is None:
        note = "typescript not run (npm ci in typescript/ first)"
    else:
        check(node["docs"], node["deployed"], "typescript")
        note = "typescript serves the same three entries"
    print("ok: three calls in a row each get one mcp_servers entry with their own number; "
          "those headers list two tools, reach only the caller's own booking, and a wrong "
          f"or missing token gets 401; {note}")


if __name__ == "__main__":
    main()
