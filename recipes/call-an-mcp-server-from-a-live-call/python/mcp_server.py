"""A small MCP server to point the agent at. Yours replaces it.

Two tools over a bike shop's repair bookings. The bearer token says the request
comes from the voice agent, and X-Caller-Number says whose call it is. Both are
headers the model never sees, so asking for another customer's booking by its id
finds nothing.
"""
import hmac
import os

from dotenv import load_dotenv
from flask import Flask, jsonify, request

load_dotenv()

TOKEN = os.getenv("MCP_TOKEN")
if not TOKEN:
    raise SystemExit("MCP_TOKEN is required; see .env.example")

VERSIONS = ("2025-03-26", "2025-06-18", "2025-11-25")
DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday")
BOOKINGS = {
    "R-310": {"phone": "+15555550142", "job": "brake service", "day": "Tuesday"},
    "R-311": {"phone": "+15555550177", "job": "wheel rebuild", "day": "Friday"},
}
TOOLS = [
    {"name": "list_bookings",
     "description": "List the caller's repair bookings.",
     "inputSchema": {"type": "object", "properties": {}}},
    {"name": "move_booking",
     "description": "Move one of the caller's bookings to another weekday.",
     "inputSchema": {"type": "object", "required": ["booking_id", "day"], "properties": {
         "booking_id": {"type": "string", "description": "Such as R-310."},
         "day": {"type": "string", "enum": list(DAYS)}}}},
]


def run_tool(name, args, caller):
    mine = {k: b for k, b in BOOKINGS.items() if caller and b["phone"] == caller}
    if name == "list_bookings":
        lines = [f"{k}: {b['job']} on {b['day']}" for k, b in mine.items()]
        return "; ".join(lines) or "This caller has no bookings."
    booking = mine.get(args.get("booking_id"))
    if not booking:
        return "This caller has no booking with that id."
    if args.get("day") not in DAYS:
        return "The shop is open Monday to Friday. Ask for one of those days."
    booking["day"] = args["day"]
    return f"Moved the {booking['job']} to {booking['day']}."


app = Flask(__name__)


@app.post("/mcp")
def mcp():
    if "Origin" in request.headers:
        return "", 403  # a web page sent this, not an MCP client
    sent = request.headers.get("Authorization", "")
    if not hmac.compare_digest(sent.encode(), f"Bearer {TOKEN}".encode()):
        return "", 401, {"WWW-Authenticate": "Bearer"}
    if request.headers.get("MCP-Protocol-Version", VERSIONS[0]) not in VERSIONS:
        return jsonify(jsonrpc="2.0", id=None, error={
            "code": -32600, "message": "Supported versions: " + ", ".join(VERSIONS)}), 400
    message = request.get_json()
    if "id" not in message:
        return "", 202  # a notification has no reply
    method, params = message.get("method"), message.get("params") or {}
    if method == "initialize":
        asked = params.get("protocolVersion")
        result = {"protocolVersion": asked if asked in VERSIONS else VERSIONS[-1],
                  "capabilities": {"tools": {}},
                  "serverInfo": {"name": "ridgeline-bookings", "version": "1.0.0"}}
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call" and params.get("name") in {t["name"] for t in TOOLS}:
        text = run_tool(params["name"], params.get("arguments") or {},
                        request.headers.get("X-Caller-Number"))
        result = {"content": [{"type": "text", "text": text}], "isError": False}
    else:
        return jsonify(jsonrpc="2.0", id=message["id"],
                       error={"code": -32601, "message": "Unknown method or tool"})
    return jsonify(jsonrpc="2.0", id=message["id"], result=result)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("MCP_PORT", "3001")))
