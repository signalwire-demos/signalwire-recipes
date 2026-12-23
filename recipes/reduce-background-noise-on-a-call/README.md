# Reduce background noise on a call

> `denoise` switches noise reduction on for a leg and `stop_denoise` switches it off, in SWML or mid-call over REST as `calling.denoise` and `calling.denoise.stop`.

**Scenario:** a caller leaving a message from a busy workshop floor

## What this demonstrates

Noise reduction is a switch, not a setting. In SWML, the `denoise` verb starts
it and `stop_denoise` stops it; the bundled schema gives both an empty object
and describes `denoise` as "Start noise reduction. You can stop it at any time
using `stop_denoise`". Over REST, the REST spec has the same pair as call
commands, `calling.denoise` and `calling.denoise.stop`, addressed to a live
call by `id` with empty `params`. The SDK wraps those as
`client.calling.denoise` and `client.calling.denoise_stop`.

## How it works

```yaml
- answer: {}
- denoise: {}
- play: { url: "say:Leave your message after the tone." }
- record: { beep: true, max_length: 60, terminators: "#" }
- stop_denoise: {}
- play: { url: "say:Thanks. Goodbye." }
- hangup: {}
```

Noise reduction is on while the caller records and off for the goodbye. The
Python surface builds the same document with `SWMLService`, and adds two
helpers for the REST side:

```python
def quiet(call_id):
    return client.calling.denoise(call_id)

def loud(call_id):
    return client.calling.denoise_stop(call_id)
```

What the platform receives from `quiet`:

```json
{"command": "calling.denoise", "id": "6d3f4a0e-2b1c-4e7a-9f0d-1c2b3a4d5e6f", "params": {}}
```

`params` is empty because the spec's variant has no properties; `id` is the
call's id.

## Run it

```bash
cd python
pip install -r requirements.txt
cp ../.env.example .env          # then edit .env: credentials, and the basic-auth pair
python app.py
```

The webhook needs a public HTTPS URL. For a local run, expose port 8080 with a
tunnel such as ngrok and use that hostname. Point a number's SWML webhook at
`https://<user>:<password>@<your-host>/denoise/`. To toggle mid-call from your
backend instead, call `quiet(call_id)` and `loud(call_id)` from a Python shell
with a live call's id.

## Limitations

The tests behind this recipe cover the documents and the requests. What noise
reduction does to the audio is the platform's processing on a live call.

## What to change first

Decide which part of the call needs it, and place the two verbs around that
part. Noise reduction is on exactly between them.
