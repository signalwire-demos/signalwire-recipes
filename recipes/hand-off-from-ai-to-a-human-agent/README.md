# Hand off from AI to a human agent

> The agent's tool writes its notes under the call's id and hands the call to a named queue with `enter_queue`. The human's side reads the next queue member over REST, whose documented fields include that same `call_id`, and finds the notes by it.

**Scenario:** a bike shop front desk that takes the name and the problem, then puts the caller through to a person who already knows both

## What this demonstrates

Three documented pieces, joined by one id. The SWAIG tool webhook, documented
in the REST spec as `ai-swaig-tool-webhook`, carries the call's `call_id`, so
the handler can key its notes by it. `enter_queue` puts the caller in a named
queue. The bundled schema requires `queue_name` and `transfer_after_bridge` on
it. It describes the verb as placing the call where "it will wait to be
connected to an available agent or resource". The REST spec's `GET
/api/relay/rest/queues/{queue_id}/members/next` "Retrieves the next member in
the queue without dequeuing", and the member carries `call_id`, `position` and
`wait_time`. The human takes the call with a `connect` whose `to` is
`queue:support`, one of the forms the schema lists for `connect.to`.

## How it works

```python
def hand_off(self, args, raw_data):
    call_id = raw_data["call_id"]
    save_note(call_id, {"caller_name": args["caller_name"], "issue": args["issue"],
                        "from": raw_data.get("caller_id_num")})
    result = FunctionResult("Thanks. I am putting you through to a person now.")
    result.action.append({"SWML": ENQUEUE, "transfer": "true"})   # the documented shape
    return result

def brief(queue_id):
    member = client.queues.get_next_member(queue_id)
    return {"call_id": member["call_id"], ..., "notes": load_notes().get(member["call_id"])}
```

What the platform receives from the tool, then what the human's phone runs:

```json
{"response": "Thanks. I am putting you through to a person now.",
 "action": [{"SWML": {"version": "1.0.0", "sections": {"main": [
               {"enter_queue": {"queue_name": "support", "transfer_after_bridge": "false"}}]}},
             "transfer": "true"}]}

{"version": "1.0.0", "sections": {"main": [{"answer": {}}, {"connect": {"to": "queue:support"}}]}}
```

`transfer_after_bridge` is a string the schema requires; `"false"` means carry
on in this document after the bridge, and there is nothing after it. The
`transfer: "true"` beside the SWML is what the tool webhook documents for a
call that leaves the agent. `FunctionResult.execute_swml(transfer=True)` would
put that flag inside the document, so the action is built by hand. The notes
go to a JSON file at `NOTES_PATH`. The agent and the screen are two processes,
so a dictionary in the agent would be empty in the shell that runs `brief`.
Swap the two functions for your database. The screen asks for the next member,
takes its `call_id`, and shows the notes filed under it.

## Run it

```bash
cd python
pip install -r requirements.txt
cp ../.env.example .env          # then edit .env: credentials, the basic-auth pair, QUEUE_NAME, QUEUE_ID
python app.py                    # the agent, on port 3000
python app.py take               # in another shell: the human's document, on port 3001
python app.py brief              # in a third: who is next, and what the agent learned
```

`QUEUE_ID` is the id of the queue named in `QUEUE_NAME`. `enter_queue` creates
the queue by name on first use, and `GET /api/relay/rest/queues` lists it with
its id. Point the human's number at the `take` document, behind the same
basic-auth pair.

The webhook needs a public HTTPS URL. For a local run, expose port 3000 with a
tunnel such as ngrok and use that hostname. Point the shop's number at
`https://<user>:<password>@<your-host>/triage/`. The schema says a queue that
does not exist is created on first use, so the first hand-off creates
`support`. The `take` command serves the human's document on port 3001, behind
the same basic-auth pair. Expose it the same way and point the human's number
at it. When the human dials in, the platform bridges the front of the queue.

## Limitations

The tests behind this recipe cover the documents, the tool result and the
requests. Who the platform bridges to whom, and how long the caller waits, are
the platform's side of a live call. The next-member read does not dequeue; the
bridge does. The two are not one step. Between the read and the bridge the
front of the queue can change, and the screen would then describe a different
caller than the one bridged. Correlate by `call_id` on the bridged call before
you act on the notes.

The notes are a local JSON file the two processes share, written whole and
swapped in. It is not a store for concurrent hand-offs or for production; put
them in a database keyed by `call_id` before anything depends on it.

## What to change first

Add the fields your team needs to the note the agent stores. Keep keying it by
`call_id`. The queue member carries a call id and no name, so the id is the
only field both sides hold.
