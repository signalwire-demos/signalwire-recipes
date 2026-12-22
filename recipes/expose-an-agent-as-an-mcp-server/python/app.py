"""Expose a voice AI agent as an MCP server.

One table of tools has two doors. A phone call reaches all of them through the
agent. An MCP client, such as Claude, reaches the ones marked `shared` through
/mcp, and the same function runs either way.

SDK 3.0.1 has an enable_mcp_server() that answers tools/list with an empty list,
because it looks for the tools where the agent no longer keeps them. The
endpoint here is written out instead, which is also where the `shared` rule and
the token go.

Written against signalwire-sdk 3.0.1.
"""
import hmac
import json
import os

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from signalwire import AgentBase, FunctionResult

load_dotenv()  # the SDK does not read .env for you

MCP_TOKEN = os.getenv("MCP_TOKEN")
SHOP_NUMBER = os.getenv("SHOP_NUMBER")
if not MCP_TOKEN or not SHOP_NUMBER:
    raise SystemExit("MCP_TOKEN and SHOP_NUMBER are required; see .env.example")

# the MCP revisions that open with an initialize handshake, newest last
VERSIONS = ("2025-03-26", "2025-06-18", "2025-11-25")

ORDERS = {"1042": "Order 1042 is a touring bike. It is built and ready to collect.",
          "1043": "Order 1043 is a rear wheel. It is waiting for spokes until Friday."}


def order_status(args):
    number = str(args.get("order_number", "")).strip()
    return ORDERS.get(number, "NOT_FOUND: no order has that number.")


def call_the_shop(args):
    return FunctionResult("Putting you through to the shop.").connect(SHOP_NUMBER)


TOOLS = {
    "order_status": {
        "run": order_status, "shared": True,
        "description": "Look up a Ridgeline Cycles order by its number.",
        "parameters": {"type": "object", "required": ["order_number"], "properties": {
            "order_number": {"type": "string", "description": "Such as 1042."}}},
    },
    # acts on a live call, and an MCP client does not have one
    "call_the_shop": {
        "run": call_the_shop, "shared": False,
        "description": "Connect the caller to a person at the shop.",
        "parameters": {"type": "object", "properties": {}},
    },
}


class OrderLine(AgentBase):
    def __init__(self):
        super().__init__(name="order-line", route="/orders")
        self.prompt_add_section(
            "Role",
            "You answer the order line for Ridgeline Cycles, a bike shop. Ask for the "
            "order number and call order_status. If the caller wants a person, call "
            "call_the_shop.",
        )
        for name, tool in TOOLS.items():
            self.define_tool(name=name, description=tool["description"],
                             parameters=tool["parameters"], handler=self.handler(tool))

    @staticmethod
    def handler(tool):
        def run(args, raw_data):
            result = tool["run"](args)
            return FunctionResult(result) if isinstance(result, str) else result
        return run


def answer(message):
    """One JSON-RPC request in, its result or error out."""
    method, params = message.get("method"), message.get("params")
    params = params if isinstance(params, dict) else {}
    if method == "initialize":
        asked = params.get("protocolVersion")
        return {"result": {
            "protocolVersion": asked if asked in VERSIONS else VERSIONS[-1],
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "ridgeline-orders", "version": "1.0.0"}}}
    if method == "ping":
        return {"result": {}}
    shared = {name: tool for name, tool in TOOLS.items() if tool["shared"]}
    if method == "tools/list":
        return {"result": {"tools": [
            {"name": name, "description": tool["description"],
             "inputSchema": tool["parameters"]} for name, tool in shared.items()]}}
    if method == "tools/call":
        name, args = params.get("name"), params.get("arguments") or {}
        tool = shared.get(name) if isinstance(name, str) else None
        if not tool or not isinstance(args, dict):
            return {"error": {"code": -32602, "message": "Unknown tool or arguments"}}
        text = tool["run"](args)
        return {"result": {"content": [{"type": "text", "text": text}],
                           "isError": text.startswith("NOT_FOUND")}}
    return {"error": {"code": -32601, "message": "Method not found"}}


app = FastAPI()
agent = OrderLine()


@app.post("/mcp")
async def mcp(request: Request):
    if "origin" in request.headers:
        return Response(status_code=403)  # a web page sent this, not an MCP client
    sent = request.headers.get("authorization", "")
    if not hmac.compare_digest(sent.encode(), f"Bearer {MCP_TOKEN}".encode()):
        return Response(status_code=401, headers={"WWW-Authenticate": "Bearer"})

    def refuse(code, text):
        return JSONResponse({"jsonrpc": "2.0", "id": None,
                             "error": {"code": code, "message": text}}, status_code=400)
    if request.headers.get("mcp-protocol-version", VERSIONS[0]) not in VERSIONS:
        return refuse(-32600, "Supported versions: " + ", ".join(VERSIONS))
    try:
        message = json.loads(await request.body())
    except ValueError:
        return refuse(-32700, "Parse error")
    if not isinstance(message, dict) or message.get("jsonrpc") != "2.0":
        return refuse(-32600, "Send one JSON-RPC 2.0 message")
    if "id" not in message:
        return Response(status_code=202)  # a notification has no reply
    return JSONResponse({"jsonrpc": "2.0", "id": message["id"], **answer(message)})


app.include_router(agent.as_router(), prefix=agent.route)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "3000")))
