# AI clinic front desk: one conversation moving between chat and a call

> One agent answers in web chat and by voice, and each switch carries the conversation so far.

## What this demonstrates

A conversation with an AI agent can move from web chat to a call and back to
chat. The agent keeps the transcript, the patient record and the booking across
each switch.

The live page puts the agent's source beside the chat. Each step and tool lights
up as it runs. All the patient data is made up, and any name and date of birth
works.

## How it works

The chat service and the browser call fetch the same document from `/riverside`,
so there is one prompt to maintain. When you press Call, the app ends the chat
leg and keeps its transcript. The call then fetches the document again.

A per-request callback recognises the session and adds the earlier transcript to
the prompt. It also sets the first step. A visitor who has already booked starts
the call at `wrap_up`, not at the first question. One who has only given a name
starts at `verify`, so the agent may confirm the insurance again.

The agent follows five steps: `intake`, `verify`, `reason`, `schedule` and
`wrap_up`. The two booking tools are offered only in `schedule`. If a switch
makes the model ask for the same slot again, `book_appointment` answers that it
is already booked.

Where each mechanism lives in the repository:

- the prompt, the steps and the three tools: `agent.py`
- `ChatGateway` and `HandoffRouter`, which move the conversation: `app.py`
- the per-request callback that restores the session: `per_request` in `app.py`
- the browser's dial address and guest token: `app.py`
- the page: `web/index.html`

## Limitations

This is an application in another repository, not a snippet. It pins
`signalwire-sdk` 3.7.6, ahead of the 3.0.1 the recipes here are verified against.
`ChatGateway` and `HandoffRouter` do not exist in 3.0.1. The repository carries
no licence file at the time of writing, which is its owner's to add.

Conversations, handoffs and rate limits are kept in memory, so it runs as one
process and a restart forgets them. A new leg gets the last 40 transcript lines,
not the whole conversation. Calls stop at five minutes. The page patches
several behaviours of the address widget it vendors, so check those patches
before you upgrade the widget.

The clinic is a demo. It does not verify who a patient is, and nothing in it is a
healthcare compliance claim.

## What to change first

Replace `lookup_patient` and `check_availability` in `agent.py` with calls to your
own records and calendar. Add a real identity check before the record is read.
Then move the session state in `app.py` to a shared store before you run more
than one process.
