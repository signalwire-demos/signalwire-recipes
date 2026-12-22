# Run an AI sidecar on a live call

> A customer talks to your support agent. An AI listens to both of them, and after each customer turn it sends the agent's screen one line of advice.

**Scenario:** an internet provider coaching its support agents

## What this demonstrates

`ai_sidecar` attaches an AI to a call between two people. It has no voice, so
the customer hears only your agent. Its advice goes to your server.

The AI can look things up. When a customer reads out their ZIP code, it calls
your `check_outage` tool and works the answer into its advice. It cannot act on
the call: `act_on_channel` is `false`, so a transfer or a hangup returned by a
tool is reported to you and not carried out.

## How it works

The number's webhook returns this document. The prompt and the tool are cut
short here.

```yaml
- answer: {}
- ai_sidecar:
    prompt: You coach a support agent at Harborline...
    lang: en-US
    url: https://user:password@your-app.example.com/events
    params: {act_on_channel: false}
    SWAIG: {defaults: {web_hook_url: ...}, functions: [...]}
- connect: {from: "+15555550100", to: "+15555550199"}
- hangup: {}
```

In this document, order matters. `ai_sidecar` attaches and the document moves on. `connect` holds
the document until the bridged call ends, so a sidecar placed after it would
have nobody left to listen to.

You can also attach one to a call that is already running. Send the same object
to `POST /api/calling/calls`, with the call's ID:

```json
{"command": "calling.ai_sidecar", "id": "3a1f6b2e-8c4d-4e7a-9b1f-5d2c7e8a9f10",
 "params": {"prompt": "...", "lang": "en-US", "url": "...", "SWAIG": {}}}
```

The customer finishes speaking, and the sidecar evaluates the conversation. The
model writes one line, or calls `sidecar_skip` and says nothing. That tool is
built in, and the prompt tells the model to use it. SignalWire's reference warns
that a sidecar without that instruction tends to fill the silence.

Each step arrives at `/events` wrapped in `sidecar_event`:

```json
{"sidecar_event": {"type": "insight", "tick_id": 7,
  "raw": "Tell them a crew is fixing a fiber cut and service returns by 6 PM.",
  "channel_data": {"call_id": "3a1f6b2e-8c4d-4e7a-9b1f-5d2c7e8a9f10"}}}
```

`insight` is the advice. The server also keeps `error` and `final`, so the
agent's screen can show that coaching has stopped. It ignores the other types,
and the transcription events that share the URL.

The sidecar sends the model your tool's parameter schema and does not check the
arguments that come back. The handler checks the ZIP code itself.

## Run it

You need two phones: one to call in as the customer, one to answer as the agent.

```bash
cd python
pip install -r requirements.txt
cp ../.env.example .env          # your public URL, a password, both numbers
python app.py                    # serves /call, /swaig and /events
```

The TypeScript server has the same routes, on Node 20.18.1 or newer:

```bash
cd typescript
npm ci
cp ../.env.example .env
npm start
```

Point a number's SWML webhook at `https://<user>:<password>@<your-host>/call`.
Call it, answer on the second phone, and say "My internet is down, I'm in
98101." The advice prints in the server's terminal.

To host the document at SignalWire instead, paste `swml/agent.yaml` into a SWML
script. Your server still has to answer `/swaig` and `/events`.

## Verify it

No network, no account.

```bash
python verify.py          # from the recipe folder, not python/
```

It asserts the following.

- Python, TypeScript and the hosted YAML produce the same document, with `ai_sidecar` before `connect`
- the verb matches the published `ai_sidecar` schema, with no field the schema does not name
- the same object is a valid `calling.ai_sidecar` request for a call in progress
- a known ZIP code returns the outage, an unknown one returns "No outage reported", and malformed ones ask for it again
- a request for a tool that was never declared is refused
- `insight`, `error` and `final` reach the agent's screen; `skip`, `tool_call` and transcription events do not
- all three routes answer 401 without the right login

What the model says on a real call is outside what this proves.

## Limitations

A call holds one sidecar. The
[reference](https://signalwire.com/docs/swml/reference/calling/ai-sidecar) says
a second one is rejected while the first is attached.

A sidecar that fails to attach does not fail the call. The two people are
connected as usual and no events arrive, so alert on a call with no `start`
event.

SDK 3.0.1's bundled schema predates `ai_sidecar`, and its `add_verb` checks
against that schema. Both servers build the document as plain data for that
reason. The verifier checks it against the December 2026 REST specification.

The app prints advice to a terminal. Delivering it to the right agent's browser
is yours to build, keyed on `call_id`.

## What to change first

Add your product names to `hints`, which bias the speech recognition towards
them. Then replace `check_outage` with the lookup your agents make most often,
and rewrite the prompt sentence that says when to call it.
