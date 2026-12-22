# Expose a voice AI agent as an MCP server

> A customer phones to ask about order 1042. A colleague asks Claude the same thing. Both get their answer from one function.

**Scenario:** one order line for callers and for Claude

## What this demonstrates

A phone agent and an MCP client can share one set of tools. `order_status` is
written once. A caller reaches it through the voice agent, and Claude reaches it
through `/mcp` on the same server.

Sharing is a choice you make per tool. `call_the_shop` connects the caller to a
person, and an MCP client has no caller to connect. It is not marked `shared`,
so `/mcp` neither lists it nor runs it.

## How it works

Each tool is one entry in a table:

```python
"order_status": {"run": order_status, "shared": True,  "description": "..."},
"call_the_shop": {"run": call_the_shop, "shared": False, "description": "..."},
```

The agent registers every entry as a SWAIG function. The `/mcp` route answers
JSON-RPC from the same table and skips what is not shared:

```json
{"jsonrpc": "2.0", "id": 7, "method": "tools/call",
 "params": {"name": "order_status", "arguments": {"order_number": "1042"}}}
```

```json
{"jsonrpc": "2.0", "id": 7, "result": {"isError": false, "content": [
  {"type": "text", "text": "Order 1042 is a touring bike. It is built and ready to collect."}]}}
```

`/mcp` has its own bearer token. It is not the login that protects the agent, so
someone holding the MCP token cannot fetch your SWML. The route also refuses any
request with an `Origin` header. Browsers add that header, and MCP clients that
run outside a browser do not.

Both SDKs have a built-in switch for this, and this recipe uses neither. In
Python 3.0.1, `enable_mcp_server()` lists no tools. In TypeScript 2.0.5,
`enableMcpServer()` lists all of them, and its route checks no credential.

## Run it

```bash
cd python
pip install -r requirements.txt
cp ../.env.example .env          # two passwords and the shop's number
python app.py                    # serves /orders/ and /mcp on port 3000
```

The TypeScript surface has the same routes, on Node 20.18.1 or newer:

```bash
cd typescript
npm ci
cp ../.env.example .env
npm start
```

For the phone, point a SignalWire number's SWML webhook at
`https://<user>:<password>@<your-host>/orders/`.

For Claude Code, add the server and ask about order 1042:

```bash
claude mcp add --transport http ridgeline http://localhost:3000/mcp \
  --header "Authorization: Bearer <your MCP_TOKEN>"
```

## Verify it

No network, no account.

```bash
python verify.py          # from the recipe folder, not python/
```

It sends both servers the same twenty-three requests and compares every reply. They
show the following.

- an order looked up over MCP and by phone gets the same text
- `tools/list` leaves out `call_the_shop`, and calling it by name is refused
- by phone, `call_the_shop` returns a `connect` to the shop's number
- a missing token, a wrong one, and the agent's own login each get a 401
- a request from a web page gets a 403, and an unsupported revision gets a 400

Both servers were also tested once with the official Python MCP client, version
2.3.0. It listed the tool and called it.

## Limitations

This server speaks the MCP revisions that open with an `initialize` handshake,
from 2025-03-26 to 2025-11-25. The 2026-07-28 revision removed the handshake. A
client that supports both falls back, as the official one did. A client that
speaks only the new revision cannot connect.

One token is shared by every client. It says a request is allowed and not who
sent it, so do not put one customer's private records behind it.

An MCP client chooses its own arguments, as the model does on a call. Check them
in the function, where both doors pass through.

## What to change first

Replace `ORDERS` with your order system. Before you mark another tool `shared`,
ask whether it means anything without a phone call. A transfer, a hold or a text
to the caller does not.
