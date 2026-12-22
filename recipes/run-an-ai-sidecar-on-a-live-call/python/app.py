"""Run an AI sidecar on a live call.

A caller reaches a support agent, and `ai_sidecar` listens to both of them. It
has no voice. After each customer turn it either posts one line of advice to
/events or calls its built-in `sidecar_skip` tool and stays quiet. When the
advice needs a fact, the model calls `check_outage` on /swaig.

In SWML the verb attaches and returns, so it goes before `connect`: anything after
`connect` waits until the bridged call is over.

Written against Flask. SDK 3.0.1's bundled schema has no `ai_sidecar`, so
`add_verb` would refuse it, and the document is built as a dict.
"""
import hmac
import os
import re
from urllib.parse import quote, urlsplit

from dotenv import load_dotenv
from flask import Flask, abort, jsonify, request

load_dotenv()  # Flask reads no .env on its own under `python app.py`

REQUIRED = ("SWML_BASIC_AUTH_USER", "SWML_BASIC_AUTH_PASSWORD", "PUBLIC_URL",
            "FROM_NUMBER", "AGENT_NUMBER")
for name in REQUIRED:
    if not os.getenv(name):
        raise SystemExit(f"{name} is required; see .env.example")
USER, PASSWORD, PUBLIC_URL, FROM_NUMBER, AGENT_NUMBER = map(os.environ.get, REQUIRED)

PROMPT = (
    "You coach a support agent at Harborline, an internet provider. After each "
    "customer turn, give the agent one short sentence they can act on. When the "
    "customer says their ZIP code, call check_outage before you advise. If you "
    "have nothing useful to add, call sidecar_skip."
)

# Stands in for your network status system.
OUTAGES = {"98101": "Fiber cut in 98101. Crew on site, repair expected by 6 PM."}


def public_url(path):
    """This server's URL with the credentials SignalWire needs to call it."""
    base = urlsplit(PUBLIC_URL)
    login = f"{quote(USER, safe='')}:{quote(PASSWORD, safe='')}"
    return f"{base.scheme}://{login}@{base.netloc}{path}"


def sidecar():
    return {
        "prompt": PROMPT,
        "lang": "en-US",
        "url": public_url("/events"),
        "hints": ["Harborline", "ZIP code", "router"],
        # a tool's result can inform the advice but cannot move the call
        "params": {"act_on_channel": False},
        "SWAIG": {
            "defaults": {"web_hook_url": public_url("/swaig")},
            "functions": [{
                "function": "check_outage",
                "description": "Check for a network outage in a ZIP code.",
                "parameters": {
                    "type": "object",
                    "properties": {"zip": {"type": "string",
                                           "description": "Five digits, such as 98101."}},
                    "required": ["zip"],
                },
            }],
        },
    }


def document():
    return {"version": "1.0.0", "sections": {"main": [
        {"answer": {}},
        {"ai_sidecar": sidecar()},
        {"connect": {"from": FROM_NUMBER, "to": AGENT_NUMBER}},
        {"hangup": {}},
    ]}}


def check_outage(args):
    """The sidecar does not check arguments against the schema, so this does."""
    zip_code = args.get("zip")
    if not isinstance(zip_code, str) or not re.fullmatch(r"[0-9]{5}", zip_code):
        return "That is not a five digit ZIP code. Advise the agent to ask for it again."
    return OUTAGES.get(zip_code, f"No outage reported in {zip_code}.")


def for_screen(payload):
    """What the agent's screen shows for one callback, or None for the rest."""
    event = payload.get("sidecar_event") or {}  # transcription events have none
    kind = event.get("type")
    if kind == "insight":
        text = event.get("raw", "")
    elif kind == "error":
        text = "Coaching problem: " + event.get("error_reason", "unknown")
    elif kind == "final":
        text = "Coaching ended: " + event.get("stop_reason", "unknown")
    else:
        return None
    call_id = event.get("channel_data", {}).get("call_id")
    return {"call_id": call_id, "type": kind, "text": text}


app = Flask(__name__)


@app.before_request
def require_login():
    sent = request.authorization
    given = f"{sent.username}:{sent.password}" if sent else ""
    if not hmac.compare_digest(given.encode(), f"{USER}:{PASSWORD}".encode()):
        abort(401)


@app.post("/call")
def call():
    return jsonify(document())


@app.post("/swaig")
def swaig():
    body = request.get_json()
    if body.get("function") != "check_outage":
        return jsonify(response="There is no tool with that name.")
    parsed = body.get("argument", {}).get("parsed") or [{}]
    return jsonify(response=check_outage(parsed[0]))


@app.post("/events")
def events():
    line = for_screen(request.get_json())
    if line:
        print(f"[{line['call_id']}] {line['text']}", flush=True)  # push to your UI here
    return "", 204


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8080")))
