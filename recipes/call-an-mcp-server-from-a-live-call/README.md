# Call an MCP server from a live call

> A caller asks the bike shop to move a repair. The agent has no booking tool of its own. It uses the ones on the shop's MCP server, which already knows who is calling.

**Scenario:** a bike shop's repair bookings by phone

## What this demonstrates

An agent can use tools it never defines. It names an MCP server in its SWML.
SignalWire connects when the call starts, lists the server's tools and offers
them to the model beside any of your own.

The server also learns who is calling, from a header your code sets for each
call. The model neither sees that header nor fills it in. A caller who asks for
someone else's booking by its number is told it does not exist.

## How it works

The agent's document carries one entry for the server:

```json
{"SWAIG": {"mcp_servers": [{
  "url": "https://your-mcp-server.example.com/mcp",
  "headers": {"Authorization": "Bearer ...",
              "X-Caller-Number": "+15555550142"}}]}}
```

Header values are sent exactly as written. A variable such as `${call.from}`
would reach your server as that text. So the agent fills the number in itself,
in a callback that runs when SignalWire asks for the document. That request
carries the caller's number.

The callback also starts a new server list each time. In Python SDK 3.0.1 and
TypeScript SDK 2.0.5, the per-call copy of the agent shares that list with every
other call. Adding to it would put the first caller's number in the second
caller's document.

On the server, both tools filter on the header before they look at an argument:

```python
mine = {k: b for k, b in BOOKINGS.items() if caller and b["phone"] == caller}
```

A withheld number arrives as an empty string and matches no booking.

## Run it

You run two processes: the agent, and an MCP server for it to use. SignalWire
calls both, so each needs a public HTTPS address.

```bash
cd python
pip install -r requirements.txt
cp ../.env.example .env          # MCP_URL, MCP_TOKEN, a password
python mcp_server.py             # the example server, port 3001
python app.py                    # the agent, port 3000, in a second terminal
```

The TypeScript agent uses the same example server, on Node 20.18.1 or newer:

```bash
cd typescript
npm ci
cp ../.env.example .env
npm start
```

Put your own phone number on booking `R-310` in `mcp_server.py`. Point a
SignalWire number's SWML webhook at
`https://<user>:<password>@<your-host>/service-desk/`, then call it and ask to
move your repair to Thursday.

If you already have an MCP server, set `MCP_URL` to it and skip
`mcp_server.py`.

## Verify it

No network, no account.

```bash
python verify.py          # from the recipe folder, not python/
```

Three call requests go to the agent in a row. The verifier then does SignalWire's
part: it uses the headers from each document on the example server.

It asserts the following.

- each document holds one server entry, with that call's number and no earlier caller's
- the agent declares no tool, and the prompt contains neither the token nor a number
- the first caller lists and moves their own booking
- the second caller, and one who withholds their number, cannot move it
- a wrong or missing token gets a 401, a web page a 403, an unsupported revision a 400

It does not test how SignalWire connects. That comes from the
[SWAIG reference](https://signalwire.com/docs/swml/reference/calling/ai/swaig).

## Limitations

The token is written into the SWML, so it is visible to anyone who can read your
call logs. Give this agent its own token, limited to these tools.

Caller ID can be forged. A header the model cannot change stops the model from
being talked into the wrong record. It does not prove who is on the phone, so
verify the caller before you expose anything private.

SDK 3.0.1's bundled schema predates `mcp_servers`. The verifier validates the
rest of the document against that schema and checks the entry against the
December 2026 REST specification.

The example server keeps its bookings in memory and answers the MCP revisions
that begin with an `initialize` handshake.

## What to change first

Point `MCP_URL` at your own server and make it read `X-Caller-Number`. Every
tool your server lists is offered to the model. If that is more than a phone
call needs, give this agent a token that sees fewer.
