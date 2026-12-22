# AI Call Center: an open-source contact center you can run yourself

> AI agents answer the phone, queues route callers to your staff, and supervisors run the floor from the same app.

## What this demonstrates

This is a complete call center in one application. AI agents answer the phone
and handle what they can. Queues route the rest to staff at a browser desk, and
supervisors watch live calls and step in.

What you get when you run it:

- an AI receptionist, with specialists for sales, support and any queue you add
- four routing strategies, with wait limits and automatic callback enrollment
- a browser desk with a softphone, contacts and call history
- supervisor views, with listen, whisper, barge and takeover
- outbound calls placed by your staff or by an AI agent
- a knowledge base you upload documents to, which the AI agents answer from
- recording, live transcription and summaries after each call
- an admin area for phone numbers, queues, users and AI agents

The live demo starts a private workspace with no signup. You send it an AI test
caller with one click, or link your own phone and call the demo number.

## How it works

A phone number fetches its call document from the backend, which hands the
caller to the receptionist agent. The receptionist collects a name, a language
and a reason. The model proposes a department, and code accepts it only if it is
one of the live queues. Whether the caller gets a person or an AI specialist is
read in code from their own words, not from the transfer tool the model chose.

A caller who wants a person enters a queue. Routing narrows to agents who speak
the caller's language, then applies the queue's strategy: first in first out,
round robin, priority or skill. Every call with a person runs in a conference.
That is what lets a supervisor join, or an agent drop, without moving the caller.

Where each mechanism lives in the repository:

- the receptionist, the specialists and their steps: `ai-agents/main_agent.py`
- document search for the specialists: `ai-agents/knowledge.py`
- the hold segment in SignalWire's queue: `backend/app/services/queue_dispatch.py`
- listen, whisper and barge: `backend/app/api/call_control.py` and
  `backend/app/api/conferences.py`
- agent assist through `calling.ai_sidecar`: `backend/app/services/coach.py`
- live translation started over REST: `backend/app/services/signalwire_api.py`
- the signature check on phone number routes:
  `backend/app/utils/signalwire_signature.py`
- the browser phone: `frontend/src/contexts/CallFabricContext.tsx`

## Limitations

This is an application you deploy, not a snippet. It runs as Docker services: a
Flask backend, a React desktop, the Python agents, Postgres, Redis and nginx. It
is MIT licensed.

It pins `signalwire-sdk` 3.18.2, ahead of the 3.0.1 the recipes here are verified
against. Its claims rest on its own tests, not on a verifier in this repository.

The live demo gives each visitor a workspace through an add-on that is not in the
public repository. A deployment of your own serves one organization.

A caller who waits past the queue's cap is enrolled for a callback. A menu that
lets the caller ask for one is planned and not built. The platform does not
detect the caller's language by itself, so a first-time caller who opens in
Spanish may be misheard until the agent switches.

## What to change first

Create a queue in Settings. A specialist configures itself for that team on the
next call, with no code and no restart. Then replace the sample documents in the
knowledge base with your own, and set `SIGNALWIRE_SIGNING_KEY` before anything
is public.
