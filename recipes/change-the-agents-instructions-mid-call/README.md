# Change a voice AI agent's instructions mid-call

> A tool result replaces the system prompt on the call in progress, summarising or dropping the earlier turns, with no transfer.

**Scenario:** a bicycle shop's front desk that becomes billing or the workshop once it knows why you called

## What this demonstrates

A tool result can carry a `context_switch` action. The platform replaces the
system prompt of the conversation that is already running, on the same call, with
no transfer and no second agent. You choose whether the turns so far are
summarised into the new context or dropped. The
[context switch guide](https://signalwire.com/docs/swml/guides/context-switch)
documents the action and its fields.

The SDK method is `switch_context`; the wire key is `context_switch`.

## How it works

One agent takes the call, finds out what it is about, then hands over to itself.

```python
@AgentBase.tool(name="become_billing", description="...", parameters={...})
def become_billing(self, args, raw_data):
    return FunctionResult("Switching you to billing.").switch_context(
        system_prompt=BILLING_PROMPT, consolidate=True
    )
```

The function result the platform receives:

```json
{"response": "Switching you to billing.",
 "action": [{"context_switch": {
   "system_prompt": "You are now the billing specialist ...",
   "consolidate": true}}]}
```

`consolidate` asks the platform to summarise the conversation so far into the new
context. `full_reset` drops the history instead. `start_over` uses it and hands
back the prompt the call opened with. Both are fields of the documented action
object.

With `system_prompt` alone the SDK emits the prompt as a bare string. The
bundled schema documents `context_switch` as an object, so every switch in
this recipe passes `consolidate` or `full_reset` and gets the object form.

## Run it

```bash
cd python
pip install -r requirements.txt
cp ../.env.example .env          # set SWML_BASIC_AUTH_PASSWORD
python app.py
```

The webhook needs a public HTTPS URL. For a local run, expose port 3000 with a
tunnel such as ngrok and use that hostname. Point a number's SWML webhook at
`https://<user>:<password>@<your-host>/front-desk/`, say you are calling about a
refund, then ask about a repair. The billing prompt tells the model not to
discuss repairs.

## Limitations

The switch replaces the prompt, not the toolset. Every tool on the agent stays
registered after the switch. To scope tools, use contexts and steps. Each step's
`functions` field names the tools it offers, per the
[steps reference](https://developer.signalwire.com/swml/methods/ai/prompt/contexts/steps/).

`consolidate` is a summary the platform writes, not a record. This recipe does
not carry state across the switch. For a fact that must survive verbatim, see
`enforce-state-transitions-in-a-tool-handler` under *Where this sits*, where a
handler writes `global_data`.

## What to change first

Choose what the specialist remembers. Change `consolidate=True` to
`full_reset=True` in `become_billing`, and the billing specialist starts with
no memory of what the caller said at the front desk.
