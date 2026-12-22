# AI call center: AI agents and people working the same calls

> An AI receptionist answers, code decides where the caller goes, and a person picks up in the browser with the context already on screen.

## What this demonstrates

AI agents and human agents can share one call. The AI answers and gathers the
reason, the backend routes it, and a person takes over in the browser without
asking the caller to start again.

The live demo starts a private workspace with no signup. You send it an AI test
caller with one click, or link your own phone and call the demo number. Then you
take the call at your desk.

## How it works

A phone number fetches its call document from the backend, which hands the
caller to the receptionist agent. The receptionist collects a name, a language
and a reason. Code picks the destination from the caller's own words, not from
the transfer tool the model chose.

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
