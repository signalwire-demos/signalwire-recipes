# Build an IVR without a server

> A call flow is a SWML document you hand to the platform, so no server of yours serves it. The spec calls `relayml` the document the flow should execute. One POST creates the flow from a `title`, a `relayml` document and the `flow_data` the spec pairs with it. One POST points a number at it by `phone_route_id` with the `calling` handler.

**Scenario:** a bike shop that wants "press 1 for sales, 2 for the workshop" on its main number and nothing to keep running

## What this demonstrates

The REST spec's `POST /api/fabric/resources/call_flows` requires one field,
`title`, and takes `relayml`, "The calling SWML document this Call Flow should
execute". That sentence is the serverless part: the flow executes the
document, and nothing of yours serves it. `POST
/api/fabric/resources/{id}/phone_routes` requires `phone_route_id` and
`handler`, an enum of `calling` and `messaging`. Its prose says "incoming
`calls` or `messages`"; the enum is what the API accepts. The document has
four top-level verbs. They are `answer`, a `prompt` whose schema requires
`play` and collects one digit, a `switch` whose schema requires `variable` and
`case`, and `hangup`. You reach the REST calls as
`client.fabric.call_flows.create` and
`client.fabric.resources.assign_phone_route`.

## How it works

```python
service.add_verb("prompt", {"play": f"say:{MENU}", "max_digits": 1, "initial_timeout": 8})
service.add_verb("switch", {
    "variable": "prompt_value",
    "case": {digit: [{"connect": {"to": number, "timeout": 25}}]
             for digit, number in DESKS.items()},
    "default": [{"play": {"url": f"say:{FALLBACK}"}}],
})

FLOW_DATA = {"generated_by": "signalwire-recipes",
             "recipe": "build-an-ivr-without-a-server"}

def deploy(title="Ridgeline Cycles IVR"):
    return client.fabric.call_flows.create(
        title=title, relayml=build().get_document(), flow_data=FLOW_DATA)

def point_number(resource_id, e164):
    return client.fabric.resources.assign_phone_route(
        resource_id, phone_route_id=number_id(e164), handler="calling")
```

What the platform receives:

```http
POST /api/fabric/resources/call_flows
{"title": "Ridgeline Cycles IVR",
 "relayml": {"version": "1.0.0", "sections": {"main": [
   {"answer": {}},
   {"prompt": {"play": "say:Thanks for calling ...", "max_digits": 1, "initial_timeout": 8}},
   {"switch": {"variable": "prompt_value",
               "case": {"1": [{"connect": {"to": "+1555...", "timeout": 25}}],
                        "2": [{"connect": {"to": "+1555...", "timeout": 25}}]},
               "default": [{"play": {"url": "say:Sorry, that was not an option. Goodbye."}}]}},
   {"hangup": {}}]},
 "flow_data": {"generated_by": "signalwire-recipes", "recipe": "build-an-ivr-without-a-server"}}

POST /api/fabric/resources/<resource_id>/phone_routes
{"phone_route_id": "<id of your number>", "handler": "calling"}
```

The SWML `prompt` reference documents `prompt_value` as the variable that holds
what the prompt collected, so `switch` reads it by name. `SWMLService.add_verb` raises `SchemaValidationError` for a verb the
bundled schema rejects, so a wrong field fails on your machine, not after
deployment. `number_id` looks the number up with the spec's `filter_number`
and compares exactly.

## Run it

```bash
cd python
pip install -r requirements.txt
cp ../.env.example .env          # then edit .env: credentials and the two desk numbers
python app.py document           # the SWML, to read
python app.py deploy             # prints the resource, including its id
python app.py point <resource_id> +1XXXXXXXXXX
```

There is no server to expose or keep running; the script speaks to the REST API
and exits, and the platform runs the document. Call the number and press 1.

## Limitations

The tests behind this recipe cover the document and the requests. What the
caller hears, and whether a desk answers, are the platform's side of a live
call.

The spec describes `flow_data` as "Call Flow Builder state, stored as an opaque
JSON object", and says to send it with `relayml` or send neither. The script
sends a small descriptor beside the document; the document is the source.

## What to change first

Add a third desk to `DESKS` under `"3"` and deploy again. The `switch` gets
one case per desk, so the menu then answers three digits.
