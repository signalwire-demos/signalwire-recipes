# Recipes

Every folder here is self-contained. Clone the repository, open one, and run it.

128 recipes, by product line.

Each recipe shows one idea and is tested before it is published.

## Contents

- [AI Agents](#ai-agents) (47)
- [Voice](#voice) (58)
- [Messaging](#messaging) (13)
- [MFA](#mfa) (1)
- [Video](#video) (7)
- [Fax](#fax) (2)
- [Builds](#builds)

## AI Agents

Agents that answer, reason, and act on a live call.

### Call control

| Recipe | What it shows | Runs as |
|---|---|---|
| [Control when a caller can interrupt a voice AI agent](control-when-a-caller-can-interrupt-a-voice-agent/) | Set which speech events may cut a voice AI agent off, how many words it takes, and how much silence ends the caller's turn, as bounded ai.params. | Python, TypeScript |
| [Pause a voice AI agent mid-call and bring it back](pause-a-voice-ai-agent-mid-call/) | Put the caller on hold with a spoken line, take them off it, or end the AI on a call that keeps running, each with one REST command. | Python, TypeScript |
| [Place an outbound AI call](place-an-outbound-ai-call/) | Place a REST call with the voice AI agent definition and wait for the callee to speak before the agent responds. | Python, Markup |

### Governance

| Recipe | What it shows | Runs as |
|---|---|---|
| [Collect required details in any order with a voice AI agent](collect-required-details-in-any-order/) | Let a caller give the required details of a report in any order, keep the checklist in the tool handlers, and refuse to file until every required detail is in. | Python, TypeScript |
| [Control which tools an AI agent can call at each step](scope-tools-per-step/) | At each point in the conversation the model can only see the tools you allowed there. | Python |
| [Enforce an AI agent's next step in code](enforce-state-transitions-in-a-tool-handler/) | Return the next allowed conversation state from code instead of letting the AI agent choose it. | Python |
| [Get recording consent before recording](get-recording-consent-before-recording/) | Speak the disclosure and capture the answer before any audio is written to disk. | Python |
| [Keep per-call state server-side, keyed by call id](keep-heavy-state-out-of-global-data/) | Store full per-call state on your server, keyed by call ID, and expose only the fields the voice AI agent needs. | Python |
| [Protect AI agent tool webhooks with per-call tokens](protect-tool-webhooks-with-per-call-tokens/) | Mint a token for each call and AI agent tool, then reject missing, expired, edited, or mismatched tokens. | Python |
| [Require verification before unlocking AI agent tools](require-verification-before-unlocking-tools/) | The account tools do not exist in the model's world until a handler says the caller passed. | Python |
| [Run isolated personas behind one number](split-one-number-into-isolated-personas/) | Route one phone number among isolated sales, support, and billing AI personas, each with access only to its own tools. | Python |
| [Show the AI model only the fields it needs](hide-fields-from-the-model/) | Load the whole record, expose a curated slice, and keep the rest out of the prompt entirely. | Python |
| [Walk a caller through steps they cannot skip](walk-a-caller-through-ordered-steps/) | Expose only the next allowed AI agent tool at each step so callers cannot move backward or skip ahead. | Python |
| [Write call dispositions from data your handlers recorded](write-a-disposition-from-handler-owned-data/) | Build call dispositions only from qualification fields recorded by tool handlers, not from transcripts or model summaries. | Python |

### Handoff

| Recipe | What it shows | Runs as |
|---|---|---|
| [Change a voice AI agent's instructions mid-call](change-the-agents-instructions-mid-call/) | A tool result replaces the system prompt on the call in progress, summarising or dropping the earlier turns, with no transfer. | Python |
| [Transfer a call without losing context](transfer-a-call-without-losing-context/) | Pass caller identity and state with the transfer so the next call leg receives the context. | Python |

### Knowledge

| Recipe | What it shows | Runs as |
|---|---|---|
| [Ground a voice AI agent in your documents](ground-an-agent-in-your-docs/) | Connect a voice AI agent to your documents so it retrieves relevant content before answering. | Python |
| [Remember a returning caller across calls](remember-a-returning-caller-across-calls/) | Have the platform save a summary when a call ends and hand it back when the same number calls again, so the agent picks up where it left off. | Python, TypeScript |

### Monitoring

| Recipe | What it shows | Runs as |
|---|---|---|
| [Inject a message into a live AI call](inject-a-message-into-a-live-ai-call/) | Send a REST command to update a live AI call with a system message, shared data, or a replacement prompt. | Python |
| [Run an AI sidecar on a live call](run-an-ai-sidecar-on-a-live-call/) | Attach a silent AI to a call between a customer and a support agent, and send the agent one line of advice after each customer turn. | Python, TypeScript, Markup |
| [Stream voice AI agent debug events](stream-agent-debug-events/) | Select a voice AI debug level, stream matching events to your webhook, and handle them as they arrive. | Python, Markup |
| [Test a voice AI agent offline with swaig-test](test-an-agent-offline-with-swaig-test/) | The SDK's swaig-test command loads an agent file with no number, tunnel or account. It prints the SWML the platform would fetch, lists the tools, and runs any tool with the arguments you give it. | Python |

### Routing & queueing

| Recipe | What it shows | Runs as |
|---|---|---|
| [Give an AI agent a SIP address](give-an-ai-agent-a-sip-address/) | Create a SIP address that rings a hosted AI agent, so a SIP phone or PBX can reach it without a phone number in between. | Python, TypeScript |
| [Route a call to an AI agent](route-a-call-to-an-ai-agent/) | Point a phone number at an agent and let it answer. | Python, TypeScript |

### Tools & integrations

| Recipe | What it shows | Runs as |
|---|---|---|
| [Call an MCP server from a live call](call-an-mcp-server-from-a-live-call/) | Give a voice AI agent the tools on your MCP server, and tell the server who is calling through a header the model cannot see or change. | Python, TypeScript |
| [Commit a transaction from a call](commit-a-transaction-from-a-call/) | Use an allow-list to validate the caller's confirmation before one transaction tool commits the request. | Python |
| [Cover AI agent tool latency with fillers](cover-tool-latency-with-fillers/) | Play localized filler phrases or a hosted wait file while a slow AI agent tool finishes. | Python |
| [Create a hosted voice AI agent with one REST call](create-a-hosted-voice-ai-agent-with-one-rest-call/) | Turn the agent definition you would serve yourself into a resource SignalWire hosts, with one POST, then put a phone number on it with one more. | Python, TypeScript |
| [Expose a voice AI agent as an MCP server](expose-an-agent-as-an-mcp-server/) | Let Claude or another MCP client use the same tools as your phone agent, and keep the tools that act on a live call out of its reach. | Python, TypeScript |
| [Extract structured data after a call](extract-structured-data-after-a-call/) | Get typed fields out of a finished conversation instead of parsing a transcript. | Python |
| [Give a voice AI agent a tool](give-an-agent-a-tool/) | Let the model call your function, and decide what it gets back. | Python, TypeScript |
| [Let a browser dial your agent with no dashboard setup](let-a-browser-dial-your-agent-with-no-dashboard-setup/) | Create a dialable voice AI endpoint and a restricted guest token over REST, without configuring either in the dashboard. | Python |
| [Let a voice AI agent call an API without your server](call-an-api-without-a-backend/) | SignalWire makes the API call, so no service of yours is in the tool path. | Python, Markup |
| [Let a voice AI agent see the caller's camera](let-an-agent-see-the-callers-camera/) | Enable visual input, choose a vision model, and play a filler while the voice AI agent analyzes the caller's camera. | Python |
| [Normalize spoken dates and phone numbers in a voice AI tool handler](normalize-spoken-dates-and-phone-numbers-in-a-tool-handler/) | Take a date and a phone number in the caller's words, turn them into an ISO date and an E.164 number in the tool handler, and read both back for the caller to check. | Python, TypeScript |
| [Push events from a voice AI agent to the browser](push-events-from-an-agent-to-the-browser/) | Return a JSON event from a voice AI agent tool and deliver it to the browser connected to the call. | Python, Markup |
| [Put an AI agent in a web chat widget](put-an-agent-in-a-web-chat-widget/) | A small gateway on your server holds the API token, mints a signed handle per visitor and forwards the page's messages to the AI Chat API. The page learns a publishable key and nothing else. | Python, TypeScript |
| [Run the same voice AI agent over text chat](run-the-same-agent-over-text/) | Point the AI Chat API at the URL your voice agent already serves. Create a conversation, send turns, read the log, summarise and end it, with one agent definition for both channels. | Python, TypeScript |
| [Write a reusable AI agent skill](write-a-reusable-agent-skill/) | Package a capability once and load it into any agent with one line. | Python |

### Other

| Recipe | What it shows | Runs as |
|---|---|---|
| [Configure a voice AI agent per request for many tenants](configure-an-agent-per-request/) | Configure a temporary voice AI agent for each request from tenant data in a query string or header, without changing the deployed agent. | Python |
| [Give a voice AI agent a video avatar](give-an-agent-a-video-avatar/) | Assign idle, listening, and talking video files so a voice AI agent shows the matching avatar state during video calls. | Python, Markup |
| [Run LiveKit Agents code on SignalWire](run-livekit-agents-code-on-signalwire/) | Run LiveKit Agents-style instructions, sessions, and Python tools through SignalWire while keeping the same agent structure and tool functions. | Python |
| [Run a Bedrock voice agent](run-a-bedrock-voice-agent/) | Run the same voice AI agent and tool handler through Amazon Bedrock by changing the agent class and Bedrock settings. | Python |
| [Run a voice AI agent as an AWS Lambda function](run-an-agent-as-a-cloud-function/) | Deploy one voice AI agent file as an AWS Lambda handler for both call-flow and tool requests behind basic authentication. | Python |
| [Run a voice AI agent from one YAML file](run-an-agent-from-one-yaml-file/) | Define and run a voice AI agent from one YAML file without installing an SDK or hosting a server. | Markup |
| [Start from a prefab AI agent](start-from-a-prefab-agent/) | A complete receptionist or survey agent runs from a prefab class and a short configuration block. | Python, TypeScript |
| [Switch language mid-call](switch-language-mid-call/) | Change the conversation language and matching voice during a live voice AI call. | Python, Markup |

## Voice

Call control, routing, recording, conferencing, SIP, and calling from the browser.

### Call control

| Recipe | What it shows | Runs as |
|---|---|---|
| [Answer an inbound call](answer-an-inbound-call/) | Accept an incoming call, greet the caller, and hang up cleanly. | Python, Markup |
| [Build a conference call](build-a-conference-call/) | Put several legs in one room and control each member independently. | Python, Markup |
| [Call from a browser](call-from-a-browser/) | Place a call from a web page into the same flow a phone reaches. | TypeScript, Python |
| [Connect a PBX with a Domain Application](connect-a-pbx-with-a-domain-application/) | An IP-authenticated Domain Application takes inbound SIP from your PBX and a SIP Gateway carries calls back to it. | Python, Markup |
| [Detect a machine, fax tone or digits on a call in progress](detect-a-machine-or-fax-on-a-call-in-progress/) | Start answering machine, fax tone or keypad detection on a call that is already up, and read the result at your webhook. | Python, TypeScript |
| [Detect an answering machine](detect-an-answering-machine/) | Use answering machine detection to classify a pickup as human or voicemail before playing the main message. | Python |
| [Embed a call widget with no backend](embed-a-call-widget-with-no-backend/) | A sw-click-to-call element with a Click to Call token from the Dashboard and a destination address puts a call button on a page. No server of yours is in the call path. | Python |
| [End or transfer a live call over REST](end-or-transfer-a-live-call-over-rest/) | Hang up a live call with a reason, send it to a new destination, or unbridge it from its peer, each with one REST command addressed to the call id. | Python, TypeScript |
| [Pause and resume a call recording over REST](pause-and-resume-a-call-recording-over-rest/) | Start recording a live call from your own backend, pause it while a card number is read out, resume it, and stop it, all by control id over REST. | Python, TypeScript |
| [Place an outbound call](place-an-outbound-call/) | Dial a number from your own code and follow the call through to completion. | Python |
| [Play a prompt and collect digits or speech over REST](play-a-prompt-and-collect-input-over-rest/) | Speak a prompt into a live call from your own backend, stop it early, and collect keypad digits or speech, with the result delivered to your webhook. | Python, TypeScript |
| [Receive calls in the browser](receive-calls-in-the-browser/) | Register a browser as a WebRTC endpoint with a subscriber token, then route calls to its address. | Python, TypeScript |
| [Record a call](record-a-call/) | Start a recording and pick it up from the completion webhook. | Python, Markup |
| [Reduce background noise on a call](reduce-background-noise-on-a-call/) | Turn call noise reduction on or off in the call flow or during a live call through REST. | Markup, Python |
| [Register a SIP endpoint and receive calls](register-a-sip-endpoint-and-receive-calls/) | Create SIP credentials for a softphone, register it as an endpoint, and route calls to its address. | Python |
| [Send DTMF to someone else's IVR](send-dtmf-to-an-external-ivr/) | Send programmed keypad tones during an outbound call to navigate an external IVR. | Python |
| [Start, steer and stop live translation on a call in progress](control-live-translation-on-a-call-in-progress/) | Switch translation on partway through a call, speak a translated line into it, ask for a summary, and switch it off, each with one REST command. | Python, TypeScript |
| [Stream call audio to a WebSocket that checks a bearer token](stream-call-audio-to-an-authenticated-websocket/) | Send one side of a call, or both, to your own WebSocket over TLS, with a bearer token on the connection and your own metadata attached. | Python, TypeScript |
| [Stream call audio to your own server](stream-call-audio-to-your-own-server/) | Copy live call audio to your WebSocket or RTP server, then stop the stream by its control ID. | Markup, Python |
| [Take a voicemail](take-a-voicemail/) | If a bridge fails, play a voicemail prompt, record the caller's message, and send its download URL to a status webhook. | Markup, Python |
| [Transcribe a voicemail and text it to the owner](transcribe-a-voicemail-and-text-it-to-the-owner/) | Turn transcription on in a cXML Record, then text the owner the words and the recording link when the transcription callback arrives. | Python, TypeScript |
| [Transfer a SIP call with REFER](transfer-a-sip-call-with-refer/) | Hand a SIP call to another endpoint with a REFER, sending the destination URI and, when the far end asks for them, credentials. | Python, TypeScript |

### Governance

| Recipe | What it shows | Runs as |
|---|---|---|
| [Check consent before an outbound call](check-consent-before-an-outbound-call/) | Check stored consent and the callee's local calling window before your code sends an outbound dial request. | Python |
| [Export recordings and enforce retention](export-recordings-and-enforce-retention/) | Copy recordings older than your retention window to your storage, then delete each SignalWire original after a successful copy. | Python |
| [Isolate tenants with subprojects and scoped tokens](isolate-tenants-with-subprojects-and-scoped-tokens/) | Create a subproject for each tenant and issue API tokens limited to that subproject and an explicit permission list. | Python |
| [Issue a browser calling token restricted to chosen destinations](get-a-webrtc-token-with-restricted-dial-targets/) | Mint a short-lived browser token and restrict what it is allowed to call. | Python |
| [Let your users buy a phone number through your app](let-your-users-buy-a-phone-number-through-your-app/) | Give each customer their own project and API token, then search, buy, route and release phone numbers with their credentials rather than yours. | Python, TypeScript |
| [Register an E911 address for a number](register-an-e911-address-for-a-number/) | Create an emergency address through REST, look up the phone number, and attach that address to it. | Python |
| [Take a card payment by phone without the AI seeing the card](take-a-payment-without-the-model-seeing-the-card/) | Let a voice AI agent start a bill payment, then end its session before the caller types the card, so the digits go from the keypad to your payment connector. | Python, TypeScript |
| [Verify a caller id for outbound calls](verify-a-caller-id-for-outbound-calls/) | Three REST requests register a number you own elsewhere as a verified caller ID. You submit the code you heard, and redial the verification call if you missed it. | Python |
| [Verify a webhook signature](verify-a-webhook-signature/) | The gate refuses, with 403 and before any route runs, a request whose signature header does not match hex(HMAC(signing_key, url + raw_body)). X-Signalwire-SHA256-Signature decides when present; otherwise X-Signalwire-Signature, the SHA-1 one, does. | Python |

### Handoff

| Recipe | What it shows | Runs as |
|---|---|---|
| [Hand off from AI to a human agent](hand-off-from-ai-to-a-human-agent/) | Store the AI agent's notes by call ID, transfer the caller to a queue, and load those notes for the human agent. | Python |
| [Transfer a call](transfer-a-call/) | Move a live caller to another number or address. | Python, Markup |
| [Whisper a summary to the agent before connecting the caller](brief-the-human-before-the-bridge-completes/) | Compose a bounded summary, play it to the agent, then join the caller. | Python |

### Monitoring

| Recipe | What it shows | Runs as |
|---|---|---|
| [Barge into a live call](barge-into-a-live-call/) | Join an in-progress call with full audio, and leave without tearing it down. | Python |
| [Handle call status callbacks](handle-call-status-callbacks/) | Receive ordered webhooks for initiated, ringing, answered, and completed call states, keyed by call ID. | Python |
| [Listen to a live call](listen-to-a-live-call/) | Attach to a call in progress and hear both sides without joining it. | Python |
| [Reconcile webhooks against the Logs API](reconcile-webhooks-against-the-logs-api/) | Page through voice and message logs, find entries missing from your webhook store, and retrieve each missing call's event history. | Python |
| [Start live transcription and consume the webhook](start-live-transcription/) | Turn on transcription for a call and receive the text as it is spoken. | Python, Markup |
| [Transcribe a call in the background](transcribe-a-call-in-the-background/) | Start or stop background transcription on a live call through REST and receive available transcript text at your status webhook. | Python |
| [Whisper to an agent mid-call](whisper-to-an-agent-mid-call/) | One-way audio that only the agent's leg can hear. | Python |

### Routing & queueing

| Recipe | What it shows | Runs as |
|---|---|---|
| [Build an IVR menu](build-an-ivr-menu/) | Play a menu, collect keypad input, and route the caller to the right place. | Python, Markup |
| [Build an IVR without a server](build-an-ivr-without-a-server/) | Create and assign a serverless IVR call flow through REST, without hosting a webhook server. | Python |
| [Collect speech input and branch on it](collect-speech-input-and-branch/) | Ask an open question, recognise the answer, and take a different path for each. | Python, Markup |
| [Dial destinations in order or all at once, with a failure path](try-destinations-in-order/) | Dial destinations sequentially or simultaneously, then run a failure branch if no connection succeeds. | Markup, Python |
| [Forward calls to a phone and keep the caller's number](forward-calls-to-a-phone-and-keep-the-callers-number/) | Forward every call on a number to a phone, and show that phone the original caller's number instead of your own. | Python, TypeScript |
| [Host a TwiML bin without a server](host-a-twiml-bin-without-a-server/) | Store a cXML document on SignalWire with one REST call, get back the URL it is served from, and route a number to it, with no server of yours in the call. | Python, TypeScript |
| [Look up the caller and branch inside the call flow](look-up-the-caller-and-branch-inside-the-call-flow/) | Have the call itself fetch the caller's record from your API, branch on a field of the reply, and still reach a human when the lookup fails. | Python, TypeScript |
| [Offer a callback instead of a hold](offer-a-callback-instead-of-a-hold/) | Collect the caller's number and context, end the held call, then call them back with that context. | Python |
| [Queue a call until an agent is free](queue-a-call-until-an-agent-is-free/) | Callers wait in a named queue with hold audio and are bridged in order as agents connect to it. | Markup, Python |
| [Reject callers on a blocklist before answering](reject-callers-on-a-blocklist-before-answering/) | Read the caller's number when SignalWire fetches your call document, and decline a listed number before the call is answered while everyone else is connected. | Python, TypeScript |
| [Relay calls and texts through a proxy number](relay-calls-and-texts-through-a-proxy-number/) | Pair two people on one number of yours so calls and texts between them are relayed with your number showing, and neither ever sees the other's. | Python, TypeScript |
| [Route SIP calls to AI agents by username](route-sip-calls-to-agents-by-username/) | Map SIP usernames on one domain to different AI agents and return the selected agent's call flow. | Python |
| [Route calls by dialed number or time](route-calls-by-dialed-number-or-time/) | Read the dialed number and local time from each inbound webhook, then return the matching call flow. | Python |

### Other

| Recipe | What it shows | Runs as |
|---|---|---|
| [Buy a number and point it at your app](buy-a-number-and-point-it-at-your-app/) | Search by area code or pattern, purchase, and assign the number's call and message handlers, all over REST. | Python |
| [Look up a caller's carrier and name](look-up-a-callers-carrier-and-name/) | One GET returns a number's validity, formatting, country and type. include=carrier,cnam adds the carrier record and the caller-ID name. | Python |
| [Move a TwiML app by changing the endpoint](move-a-twiml-app-by-changing-the-endpoint/) | Point your TwiML app at SignalWire's compatible REST endpoint and credentials while keeping the same call request and XML response. | Python |
| [Translate a call in real time](translate-a-call-in-real-time/) | Translate both sides of one bridged call so each participant speaks and hears their chosen language. | Python, Markup |

## Messaging

SMS, MMS, and chat on the same agent.

### Call control

| Recipe | What it shows | Runs as |
|---|---|---|
| [Call the recipient when a text goes undelivered](call-when-a-text-goes-undelivered/) | Turn an undelivered or failed message status callback into one outbound call that speaks the same message, once per message and only when SignalWire signed the callback. | Python, TypeScript |

### Governance

| Recipe | What it shows | Runs as |
|---|---|---|
| [Handle SMS STOP and START in your own code](handle-opt-outs-yourself/) | Verify inbound webhook signatures, record STOP or START, send a confirmation, and check the consent record before every outbound SMS. | Python |
| [Redact a message body after sending](redact-a-message-body-after-sending/) | One PATCH with body "" clears a sent message's stored body in SignalWire's records. The empty string is the only value the spec accepts, and only a message in a terminal state is eligible. | Python |
| [Register a 10DLC brand and campaign](register-a-10dlc-brand-and-campaign/) | A brand and campaign are registered over REST, numbers are assigned to the campaign, and the status webhook reports carrier approval. | Python |
| [Send a batch within your rate limit](send-a-batch-within-your-rate-limit/) | Start one SMS request per documented interval for the number type while leaving carrier delivery timing to the platform. | Python |

### Routing & queueing

| Recipe | What it shows | Runs as |
|---|---|---|
| [Forward an inbound SMS to other numbers](forward-an-inbound-sms-to-other-numbers/) | Send every text that arrives on your number on to a list of other numbers with the Messaging reply method, prefixed with the sender, without replying to the sender. | Python, TypeScript |
| [Run an SMS survey over several messages](run-an-sms-survey-over-several-messages/) | Text a customer a question, keep track of where each number is in the survey, ask the next question when a reply arrives, re-ask when it does not fit, and stop the moment they say STOP. | Python, TypeScript |
| [Send from a number group with sticky sender](send-from-a-number-group-with-sticky-sender/) | When you create a number group with sticky_sender: true, the platform picks From numbers out of that pool and holds one per recipient. A compat send names the group as MessagingServiceSid and carries no From. | Python |

### Tools & integrations

| Recipe | What it shows | Runs as |
|---|---|---|
| [Publish events to browsers with PubSub](publish-events-to-browsers-with-pubsub/) | A PubSub token grants read or write on named channels for a number of minutes. Your server mints one per member, and decides who may write. The browser never holds the project API token. | Python |
| [Text the caller during the call](text-the-caller-during-the-call/) | Have an AI agent tool text the caller during a live voice call without exposing the phone number to the model. | Python, Markup |

### Other

| Recipe | What it shows | Runs as |
|---|---|---|
| [Reply to an inbound SMS](reply-to-an-inbound-sms/) | Receive a text and answer it in the same thread. | Python, Markup |
| [Send an RCS message with rich cards and suggested replies](send-an-rcs-message-with-rich-cards-and-suggested-replies/) | Send RCS messages with one REST call: plain text, a rich card with buttons and suggested replies, or a carousel of cards. | Python, TypeScript |
| [Send an SMS](send-an-sms/) | Send an SMS with one REST call, and handle a request that fails. | Python |

## MFA

One-time codes over SMS or voice, verified by the platform.

### Other

| Recipe | What it shows | Runs as |
|---|---|---|
| [Send an OTP by SMS, with voice fallback](send-an-otp-by-sms-with-voice-fallback/) | The MFA API sends a code by SMS, re-sends it by voice call if asked, and verifies it; you store no codes. | Python |

## Video

Rooms, recording, streaming, and PSTN into a room.

### Call control

| Recipe | What it shows | Runs as |
|---|---|---|
| [Add a phone caller to a video room](add-a-phone-caller-to-a-video-room/) | Create a video room through REST, then connect a phone call to that room. | Markup, Python |
| [Create a video room and join from the browser](create-a-video-room-and-join-from-the-browser/) | A room is created over REST, a token is minted per participant, and the browser joins with layouts and screen share. | Python, TypeScript |
| [Launch a prebuilt video conference](launch-a-prebuilt-video-conference/) | Create a themed hosted video conference over REST, then retrieve participant tokens with names and access scopes. | Python |
| [Manage video rooms over REST](manage-video-rooms-over-rest/) | Create a room for each meeting with a member cap and a join window. List and update your rooms over REST, and delete a room when the meeting is over. | Python, TypeScript |

### Monitoring

| Recipe | What it shows | Runs as |
|---|---|---|
| [Record a video room](record-a-video-room/) | Enable recording when you create a video room, then list or delete session recordings through the REST API. | Python |
| [Stream a video room to RTMP](stream-a-video-room-to-rtmp/) | Start, update, or stop a video room's RTMP stream through REST using your streaming server URL. | Python |

### Other

| Recipe | What it shows | Runs as |
|---|---|---|
| [Add a group chat to a video room](add-a-group-chat-to-a-video-room/) | Let everyone in a video room send text beside the video. The room owns one chat thread that outlives the call, and the browser reads and writes it with a token your server mints. | Python, TypeScript |

## Fax

Send and receive fax with status webhooks.

### Call control

| Recipe | What it shows | Runs as |
|---|---|---|
| [Receive an inbound fax](receive-an-inbound-fax/) | Receive an inbound fax at a webhook URL and get a status callback when delivery completes. | Markup, Python |
| [Send a fax](send-a-fax/) | A fax is sent from a document URL and its status webhook reports pages and result. | Python |

## Builds

A build is an application you deploy and operate, assembled from the recipes above.

### [AI Call Center: an open-source contact center you can run yourself](https://github.com/signalwire-demos/ai-call-center)

A complete call center you can open in one click. AI agents answer and handle calls, queues route callers to your staff in the browser, and supervisors watch the floor and step in.

Composes: [Hand off from AI to a human agent](hand-off-from-ai-to-a-human-agent/), [Transfer a call without losing context](transfer-a-call-without-losing-context/), [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Enforce an AI agent's next step in code](enforce-state-transitions-in-a-tool-handler/), [Configure a voice AI agent per request for many tenants](configure-an-agent-per-request/), [Ground a voice AI agent in your documents](ground-an-agent-in-your-docs/), [Queue a call until an agent is free](queue-a-call-until-an-agent-is-free/), [Receive calls in the browser](receive-calls-in-the-browser/), [Listen to a live call](listen-to-a-live-call/), [Whisper to an agent mid-call](whisper-to-an-agent-mid-call/), [Barge into a live call](barge-into-a-live-call/), [Run an AI sidecar on a live call](run-an-ai-sidecar-on-a-live-call/), [Start, steer and stop live translation on a call in progress](control-live-translation-on-a-call-in-progress/), [Inject a message into a live AI call](inject-a-message-into-a-live-ai-call/), [Detect an answering machine](detect-an-answering-machine/), [Verify a webhook signature](verify-a-webhook-signature/)

### [AI SMS concierge: one agent definition answering texts and calls with the same rules](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/27-sms-concierge)

An SMS concierge demo built to show one agent file serving voice and text. Inbound texts run the same SWML through the AI Chat API, so verification, step-scoped tools and the service enum hold on both channels.

Composes: [Walk a caller through steps they cannot skip](walk-a-caller-through-ordered-steps/), [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Enforce an AI agent's next step in code](enforce-state-transitions-in-a-tool-handler/), [Run the same voice AI agent over text chat](run-the-same-agent-over-text/), [Reply to an inbound SMS](reply-to-an-inbound-sms/), [Verify a webhook signature](verify-a-webhook-signature/)

### [AI appointment reminder caller: consent, do-not-call and calling hours enforced before the dial](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/14-appointment-reminder-caller)

An appointment reminder demo built to show outbound voice AI with consent handling in code. The dialer skips anyone without consent, on the do-not-call list or outside hours. The model learns the appointment only after identity is confirmed.

Composes: [Walk a caller through steps they cannot skip](walk-a-caller-through-ordered-steps/), [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Enforce an AI agent's next step in code](enforce-state-transitions-in-a-tool-handler/), [Configure a voice AI agent per request for many tenants](configure-an-agent-per-request/), [Place an outbound AI call](place-an-outbound-ai-call/), [Check consent before an outbound call](check-consent-before-an-outbound-call/)

### [AI bank balance line: account tools that do not exist until a handler verifies the caller](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/08-bank-balance-line)

A bank balance demo built to show a voice AI agent whose account tools appear only after a handler verifies the caller. Failures are counted on the server across calls, so a redial does not reset them.

Composes: [Walk a caller through steps they cannot skip](walk-a-caller-through-ordered-steps/), [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Enforce an AI agent's next step in code](enforce-state-transitions-in-a-tool-handler/), [Hand off from AI to a human agent](hand-off-from-ai-to-a-human-agent/), [Require verification before unlocking AI agent tools](require-verification-before-unlocking-tools/)

### [AI calendar assistant over MCP: tools from an MCP server on a live call, scoped by the token](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/30-calendar-assistant-over-mcp)

A calendar assistant demo built to show MCP tools reaching a live call through one add_mcp_server call. The bearer token sets the tool list, the server holds the rules, and a caller ID signature keeps meetings to their owner.

Composes: [Call an MCP server from a live call](call-an-mcp-server-from-a-live-call/)

### [AI clinic front desk: one conversation moving between chat and a call](https://github.com/signalwire-demos/healthcare-front-desk)

A clinic front desk demo you can open in the browser. You start in web chat, press Call to carry on by voice, and switch back to text. The transcript, the patient record and the booking go with you.

Composes: [Put an AI agent in a web chat widget](put-an-agent-in-a-web-chat-widget/), [Run the same voice AI agent over text chat](run-the-same-agent-over-text/), [Let a browser dial your agent with no dashboard setup](let-a-browser-dial-your-agent-with-no-dashboard-setup/), [Configure a voice AI agent per request for many tenants](configure-an-agent-per-request/), [Walk a caller through steps they cannot skip](walk-a-caller-through-ordered-steps/), [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Inject a message into a live AI call](inject-a-message-into-a-live-ai-call/), [End or transfer a live call over REST](end-or-transfer-a-live-call-over-rest/), [Extract structured data after a call](extract-structured-data-after-a-call/)

### [AI collections agent: a payment policy the model cannot reveal or bargain over](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/11-collections-agent)

A collections demo built to show a voice AI agent negotiating against a policy it has never seen. Minimum payment, maximum term and refusal limit live in code, and the handler moves the call when they are exhausted.

Composes: [Walk a caller through steps they cannot skip](walk-a-caller-through-ordered-steps/), [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Enforce an AI agent's next step in code](enforce-state-transitions-in-a-tool-handler/), [Hand off from AI to a human agent](hand-off-from-ai-to-a-human-agent/), [Require verification before unlocking AI agent tools](require-verification-before-unlocking-tools/)

### [AI customer survey caller: a prefab agent with validation the handler owns](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/17-customer-survey-caller)

A customer survey demo built to show a prefab SurveyAgent configured rather than written. The two tools are overridden with one strict schema, so the handler decides what counts as an answer and what is recorded.

Composes: [Start from a prefab AI agent](start-from-a-prefab-agent/), [Configure a voice AI agent per request for many tenants](configure-an-agent-per-request/), [Place an outbound AI call](place-an-outbound-ai-call/)

### [AI drive-thru ordering: a voice agent whose flow your code controls](https://github.com/signalwire-demos/holyguacamole)

A fast-food drive-thru demo built to show a voice AI agent run by a state machine in your code. Steps scope the tools, handlers move the flow, upsell rules run as code, and a live order board updates from events.

Composes: [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Enforce an AI agent's next step in code](enforce-state-transitions-in-a-tool-handler/), [Push events from a voice AI agent to the browser](push-events-from-an-agent-to-the-browser/), [Give a voice AI agent a video avatar](give-an-agent-a-video-avatar/), [Let a browser dial your agent with no dashboard setup](let-a-browser-dial-your-agent-with-no-dashboard-setup/), [Call from a browser](call-from-a-browser/), [Configure a voice AI agent per request for many tenants](configure-an-agent-per-request/), [Control when a caller can interrupt a voice AI agent](control-when-a-caller-can-interrupt-a-voice-agent/)

### [AI front desk receptionist: departments as isolated personas that cannot use each other's tools](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/03-front-desk-receptionist)

A front desk demo built to show one voice AI agent with four personas that cannot reach each other's tools. Each department is an isolated context, the routing graph is code, and a refund needs a verified invoice.

Composes: [Walk a caller through steps they cannot skip](walk-a-caller-through-ordered-steps/), [Run isolated personas behind one number](split-one-number-into-isolated-personas/), [Control which tools an AI agent can call at each step](scope-tools-per-step/)

### [AI hiring phone screen: a voice form the candidate cannot reorder or skip](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/04-hiring-phone-screen)

A hiring phone screen demo built to show a gather step asking questions in a fixed order with confirmed read-backs. The platform injects one question at a time, and the handler writes the answers, not the model.

Composes: [Walk a caller through steps they cannot skip](walk-a-caller-through-ordered-steps/), [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Enforce an AI agent's next step in code](enforce-state-transitions-in-a-tool-handler/), [Configure a voice AI agent per request for many tenants](configure-an-agent-per-request/), [Place an outbound AI call](place-an-outbound-ai-call/)

### [AI insurance claim intake: the adjuster is briefed and accepts before the bridge completes](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/09-insurance-claim-intake)

An insurance claim intake demo built to show a screened handoff where the human is briefed before the bridge. Every gathered answer is checked in code, and the platform, not the model, decides where the caller lands.

Composes: [Walk a caller through steps they cannot skip](walk-a-caller-through-ordered-steps/), [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Pause a voice AI agent mid-call and bring it back](pause-a-voice-ai-agent-mid-call/), [Whisper a summary to the agent before connecting the caller](brief-the-human-before-the-bridge-completes/), [Build a conference call](build-a-conference-call/), [Enforce an AI agent's next step in code](enforce-state-transitions-in-a-tool-handler/)

### [AI lead qualification line: a lead scored from typed handler data, not the transcript](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/13-lead-qualification-line)

A lead qualification demo built to show post-call extraction from data the handlers wrote. Four tools record typed values, and the disposition reads only those, so a caller saying "mark me hot" changes nothing.

Composes: [Walk a caller through steps they cannot skip](walk-a-caller-through-ordered-steps/), [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Enforce an AI agent's next step in code](enforce-state-transitions-in-a-tool-handler/), [Extract structured data after a call](extract-structured-data-after-a-call/)

### [AI medical appointment line: recording that starts only in the handler that records consent](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/12-medical-appointment-line)

A medical appointment demo built to show compliance as a state machine rather than a prompt. The consent step has one tool, recording starts in its handler on yes, and the audit record is built from handler data.

Composes: [Walk a caller through steps they cannot skip](walk-a-caller-through-ordered-steps/), [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Enforce an AI agent's next step in code](enforce-state-transitions-in-a-tool-handler/), [Record a call](record-a-call/), [Extract structured data after a call](extract-structured-data-after-a-call/), [Get recording consent before recording](get-recording-consent-before-recording/)

### [AI movie showtimes hotline: a governed voice agent in one SWML file and no server](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/06-movie-showtimes-hotline)

A movie showtimes demo built to show a voice AI agent as one SWML file pasted into the Dashboard. Its only tool is a DataMap that fetches a feed, so the model never sees a URL it was not given.

Composes: [Run a voice AI agent from one YAML file](run-an-agent-from-one-yaml-file/), [Let a voice AI agent call an API without your server](call-an-api-without-a-backend/)

### [AI order status line: the handler holds the full record and the model sees a curated slice](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/32-order-status-line)

An order status demo built to show verify-then-expand projection. The full record enters global_data, the step text exposes three fields, and the refund thresholds are read only inside the handler.

Composes: [Walk a caller through steps they cannot skip](walk-a-caller-through-ordered-steps/), [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Enforce an AI agent's next step in code](enforce-state-transitions-in-a-tool-handler/), [Hand off from AI to a human agent](hand-off-from-ai-to-a-human-agent/), [Show the AI model only the fields it needs](hide-fields-from-the-model/)

### [AI package tracking line: an external API called from the SWML with no server in the call path](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/05-package-tracking-line)

A package tracking demo built to show a voice AI agent calling a carrier API without a backend. The HTTP request and the sentence template ship inside the SWML, and SignalWire runs them during the call.

Composes: [Let a voice AI agent call an API without your server](call-an-api-without-a-backend/)

### [AI phone ordering: a voice agent working with a live backend in real time](https://github.com/signalwire-demos/coffee-shop)

A coffee shop ordering demo built to show a voice AI agent working with a real backend in real time. Every item is a tool call into the order system, nothing exists until a handler has recorded it, and the page shows each call as it happens.

Composes: [Give a voice AI agent a tool](give-an-agent-a-tool/), [Push events from a voice AI agent to the browser](push-events-from-an-agent-to-the-browser/), [Let a browser dial your agent with no dashboard setup](let-a-browser-dial-your-agent-with-no-dashboard-setup/), [Call from a browser](call-from-a-browser/), [Route a call to an AI agent](route-a-call-to-an-ai-agent/), [Keep per-call state server-side, keyed by call id](keep-heavy-state-out-of-global-data/), [Commit a transaction from a call](commit-a-transaction-from-a-call/), [Verify a webhook signature](verify-a-webhook-signature/)

### [AI product docs hotline: answers taken from your documentation or a refusal, never a guess](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/02-product-docs-hotline)

A product docs hotline demo built to show a voice AI agent grounded by its tool rather than its prompt. A similarity gate drops weak search results before the model sees them, so an off-topic question gets a refusal.

Composes: [Ground a voice AI agent in your documents](ground-an-agent-in-your-docs/)

### [AI restaurant reservation line: a booking the model cannot confirm until code has made it](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/01-restaurant-reservation-line)

A restaurant reservation demo built to show a voice AI agent that cannot announce a booking the code has not made. One step exposes one tool, the handler checks hours and party size, writes the row, and only then moves the call on.

Composes: [Walk a caller through steps they cannot skip](walk-a-caller-through-ordered-steps/), [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Enforce an AI agent's next step in code](enforce-state-transitions-in-a-tool-handler/), [Configure a voice AI agent per request for many tenants](configure-an-agent-per-request/)

### [AI stock quote line: two agents sharing one reusable skill with different settings](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/34-stock-quote-line)

A stock quote demo built to show a skill written once and loaded by two agents with different parameters. The skill holds the provider, keeps the API key out of the SWML, and scopes each agent by a watchlist.

Composes: [Write a reusable AI agent skill](write-a-reusable-agent-skill/)

### [AI support line with callback: the issue survives the queue and the return call without the model carrying it](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/15-support-line-with-callback)

A support line demo built to show a callback whose context lives in a store, not the model. The handler files the triage and the caller's real number, a worker dials back, and the return call opens already informed.

Composes: [Walk a caller through steps they cannot skip](walk-a-caller-through-ordered-steps/), [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Enforce an AI agent's next step in code](enforce-state-transitions-in-a-tool-handler/), [Hand off from AI to a human agent](hand-off-from-ai-to-a-human-agent/), [Configure a voice AI agent per request for many tenants](configure-an-agent-per-request/), [Place an outbound AI call](place-an-outbound-ai-call/)

### [AI travel concierge: two agents handing a caller back and forth with context and no transcript](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/16-travel-concierge)

A travel concierge demo built to show two voice AI agents trading a caller with context in both directions. A one-time token in the transfer URL keys a short-lived record, and each agent rebuilds its state from that.

Composes: [Transfer a call without losing context](transfer-a-call-without-losing-context/), [Configure a voice AI agent per request for many tenants](configure-an-agent-per-request/), [Walk a caller through steps they cannot skip](walk-a-caller-through-ordered-steps/), [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Enforce an AI agent's next step in code](enforce-state-transitions-in-a-tool-handler/)

### [AI trivia hotline: a game graded in code with an answer key the model never sees](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/07-trivia-hotline)

A trivia hotline demo built to show a voice AI agent that keeps no game state and never sees the answers. The handler grades each answer, writes the score and the next question, and ends the game itself.

Composes: [Walk a caller through steps they cannot skip](walk-a-caller-through-ordered-steps/), [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Enforce an AI agent's next step in code](enforce-state-transitions-in-a-tool-handler/), [Configure a voice AI agent per request for many tenants](configure-an-agent-per-request/)

### [AI utility bill payment line: card digits that never reach the model, the recording or the logs](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/10-utility-bill-payment-line)

A utility bill payment demo built to show a voice AI agent handing the card entry to the SWML pay verb. Recording stops before the first digit, the amount comes from the billing record, and the model never hears the result.

Composes: [Walk a caller through steps they cannot skip](walk-a-caller-through-ordered-steps/), [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Enforce an AI agent's next step in code](enforce-state-transitions-in-a-tool-handler/), [Take a card payment by phone without the AI seeing the card](take-a-payment-without-the-model-seeing-the-card/), [Record a call](record-a-call/)

### [AI website chat agent: the phone agent in a chat bubble, with the API token kept off the page](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/28-website-chat-agent)

A website chat demo built to show channel parity from the browser. A ChatGateway holds the API token, pins the agent URL and caps conversations, so the page carries only a publishable key.

Composes: [Walk a caller through steps they cannot skip](walk-a-caller-through-ordered-steps/), [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Enforce an AI agent's next step in code](enforce-state-transitions-in-a-tool-handler/), [Put an AI agent in a web chat widget](put-an-agent-in-a-web-chat-widget/)

### [Absence reporting line: the caller gives details in any order and code decides when the form is complete](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/20-absence-reporting)

An absence reporting demo built to show slot filling where the model collects and code decides completeness. One tool with six optional parameters merges each turn, validates dates from spoken words, and opens confirmation only when nothing is missing.

Composes: [Walk a caller through steps they cannot skip](walk-a-caller-through-ordered-steps/), [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Enforce an AI agent's next step in code](enforce-state-transitions-in-a-tool-handler/), [Collect required details in any order with a voice AI agent](collect-required-details-in-any-order/)

### [After-hours AI answering service: code decides whether the AI is on the call at all](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/19-answering-service)

An answering service demo built to show a per-call check deciding whether an AI answers at all. In hours the SWML is a plain connect, after hours one tool classifies urgency and the handler picks the route.

Composes: [Configure a voice AI agent per request for many tenants](configure-an-agent-per-request/), [Walk a caller through steps they cannot skip](walk-a-caller-through-ordered-steps/), [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Enforce an AI agent's next step in code](enforce-state-transitions-in-a-tool-handler/), [Hand off from AI to a human agent](hand-off-from-ai-to-a-human-agent/), [Text the caller during the call](text-the-caller-during-the-call/)

### [Appointment confirmation by SMS: a text built by the handler and a reply that calls the customer back](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/29-appointment-confirmation-sms)

An appointment confirmation demo built to show one booking presented across voice and SMS with its memory in code. The handler writes the text from the stored record, and the dial-back loads that record before the model speaks.

Composes: [Walk a caller through steps they cannot skip](walk-a-caller-through-ordered-steps/), [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Enforce an AI agent's next step in code](enforce-state-transitions-in-a-tool-handler/), [Text the caller during the call](text-the-caller-during-the-call/), [Configure a voice AI agent per request for many tenants](configure-an-agent-per-request/), [Place an outbound AI call](place-an-outbound-ai-call/), [Reply to an inbound SMS](reply-to-an-inbound-sms/), [Verify a webhook signature](verify-a-webhook-signature/)

### [Bilingual AI support line: English and Spanish from one code path, switching mid-sentence](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/35-bilingual-support-line)

A bilingual support demo built to show multilingual as configuration rather than a second code path. Each language is one add_language call, and the handlers return language-neutral JSON the model voices in whichever language is live.

Composes: [Switch language mid-call](switch-language-mid-call/), [Cover AI agent tool latency with fillers](cover-tool-latency-with-fillers/), [Walk a caller through steps they cannot skip](walk-a-caller-through-ordered-steps/), [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Enforce an AI agent's next step in code](enforce-state-transitions-in-a-tool-handler/)

### [Competitor alerts on live calls: real-time agent assist from an AI listener](https://github.com/signalwire-demos/sidecar-competitor-alerts)

A sales-call demo built to show real-time agent assist: an AI listener rides along on a live call, notices when the customer names a competitor, and posts the alert to your server while the sentence is still being spoken. It never speaks into the call.

Composes: [Run an AI sidecar on a live call](run-an-ai-sidecar-on-a-live-call/), [Give a voice AI agent a tool](give-an-agent-a-tool/)

### [Compliance call monitor: required disclosures checked as they are spoken, with one alert per miss](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/26-compliance-call-monitor)

A compliance monitor demo built to show rules enforced by code on a live transcript, not judged by a model. Each phrase counts by the time it was spoken, each rule settles once, and the alert goes by SMS or webhook.

Composes: [Transcribe a call in the background](transcribe-a-call-in-the-background/)

### [Embed a state-aware voice agent in your web page](https://github.com/signalwire-demos/harbor-docs)

Embed a voice and video assistant that searches your documentation, knows the current page, and navigates visitors to relevant sections.

Composes: [Ground a voice AI agent in your documents](ground-an-agent-in-your-docs/), [Push events from a voice AI agent to the browser](push-events-from-an-agent-to-the-browser/), [Give a voice AI agent a video avatar](give-an-agent-a-video-avatar/), [Cover AI agent tool latency with fillers](cover-tool-latency-with-fillers/), [Let a browser dial your agent with no dashboard setup](let-a-browser-dial-your-agent-with-no-dashboard-setup/), [Call from a browser](call-from-a-browser/), [Inject a message into a live AI call](inject-a-message-into-a-live-ai-call/), [Configure a voice AI agent per request for many tenants](configure-an-agent-per-request/), [Keep per-call state server-side, keyed by call id](keep-heavy-state-out-of-global-data/), [Run a voice AI agent as an AWS Lambda function](run-an-agent-as-a-cloud-function/)

### [Give Claude a phone number: an AI phone line whose tools are also an MCP server](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/31-give-claude-a-phone-number)

A phone line demo built to show an AI agent's tools served as an MCP endpoint with its own credential. An allowlist keeps call-control tools off MCP, and the handlers carry the booking rules on both channels.

Composes: [Expose a voice AI agent as an MCP server](expose-an-agent-as-an-mcp-server/), [Walk a caller through steps they cannot skip](walk-a-caller-through-ordered-steps/), [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Enforce an AI agent's next step in code](enforce-state-transitions-in-a-tool-handler/), [Hand off from AI to a human agent](hand-off-from-ai-to-a-human-agent/)

### [IVR navigator: an AI agent that works through phone menus to reach a human](https://github.com/signalwire-demos/pathfinder)

An IVR navigation demo built to show an AI agent dialing into an unknown phone tree, listening, and pressing the digits that serve a goal, without speaking. When it reaches a human it hands off with the full path it took.

Composes: [Send DTMF to someone else's IVR](send-dtmf-to-an-external-ivr/), [Place an outbound AI call](place-an-outbound-ai-call/), [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Enforce an AI agent's next step in code](enforce-state-transitions-in-a-tool-handler/), [Record a call](record-a-call/), [Transfer a call without losing context](transfer-a-call-without-losing-context/), [Transfer a call](transfer-a-call/)

### [Live call transcription line: every word posted to a server you own, with no model in the call path](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/21-meeting-transcription-line)

A transcription line demo built to show live_transcribe sending every utterance to your own authenticated webhook. The SWML has no ai verb, viewers get a read-only login, and the payload adapter is the one place that knows the event shape.

Composes: [Transcribe a call in the background](transcribe-a-call-in-the-background/), [Verify a webhook signature](verify-a-webhook-signature/)

### [Live captions from a phone call: a web page that shows each line with its real delay](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/22-live-caption-display)

A live captions demo built to show a transcript stream rendered in a browser with its latency measured. The delay is computed on the server from the platform's timestamp, and the page can read one call but change nothing.

Composes: [Transcribe a call in the background](transcribe-a-call-in-the-background/), [Verify a webhook signature](verify-a-webhook-signature/)

### [Multi-tenant AI answering service: one deployment answering as many businesses, configured per request](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/33-agency-answering-service)

An agency answering service demo built to show per-request configuration instead of a deployment per customer. The callback resolves the tenant and registers only its tools, so another tenant's tool does not exist in the SWML.

Composes: [Configure a voice AI agent per request for many tenants](configure-an-agent-per-request/), [Give a voice AI agent a tool](give-an-agent-a-tool/), [Hand off from AI to a human agent](hand-off-from-ai-to-a-human-agent/)

### [Order status desk: one omnichannel AI agent for web chat and phone](https://github.com/signalwire-demos/chat-order-status)

An order status demo built to show one AI agent serving web chat and phone calls, with the conversation moving between the two without starting over. It answers questions about order status and declines everything else, on purpose.

Composes: [Put an AI agent in a web chat widget](put-an-agent-in-a-web-chat-widget/), [Run the same voice AI agent over text chat](run-the-same-agent-over-text/), [Route a call to an AI agent](route-a-call-to-an-ai-agent/), [Give a voice AI agent a tool](give-an-agent-a-tool/), [Configure a voice AI agent per request for many tenants](configure-an-agent-per-request/), [Place an outbound call](place-an-outbound-call/), [Inject a message into a live AI call](inject-a-message-into-a-live-ai-call/), [End or transfer a live call over REST](end-or-transfer-a-live-call-over-rest/)

### [Real-time sales copilot: a sidecar that rides a human call and surfaces objection playbooks on the rep's screen](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/23-sales-call-copilot)

A sales copilot demo built to show an ai_sidecar listening to both legs of a human call without speaking. A code classifier decides the objection category, and the talk tracks go only to the rep's page, never into the prompt.

Composes: [Run an AI sidecar on a live call](run-an-ai-sidecar-on-a-live-call/), [Give a voice AI agent a tool](give-an-agent-a-tool/), [Transfer a call](transfer-a-call/)

### [Support copilot that acts: a sidecar issues the credit the rep offers, under a cap enforced in code](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/24-support-copilot-that-acts)

A support copilot demo built to show an ai_sidecar executing scoped tools on a call it does not own. The cap, the caller binding and the one-credit-per-order rule live in the handler, and every refusal reads the same to the model.

Composes: [Run an AI sidecar on a live call](run-an-ai-sidecar-on-a-live-call/), [Give a voice AI agent a tool](give-an-agent-a-tool/), [Transfer a call](transfer-a-call/)

### [Video blackjack dealer: a voice AI agent that controls the browser](https://github.com/signalwire-demos/blackjack)

A blackjack game built to show a video AI agent controlling a web page in real time over WebRTC. Stepped conversation contexts run the hand, every card and chip change reaches the page as an event, and the dealer's voice is chosen on the page.

Composes: [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Enforce an AI agent's next step in code](enforce-state-transitions-in-a-tool-handler/), [Push events from a voice AI agent to the browser](push-events-from-an-agent-to-the-browser/), [Give a voice AI agent a video avatar](give-an-agent-a-video-avatar/), [Let a browser dial your agent with no dashboard setup](let-a-browser-dial-your-agent-with-no-dashboard-setup/), [Call from a browser](call-from-a-browser/), [Configure a voice AI agent per request for many tenants](configure-an-agent-per-request/)

### [Voice AI latency lab: the same agent under several models and voices, timed from the platform's own stamps](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/36-voice-latency-lab)

A latency lab demo built to show model choice as a configuration change, measured from the platform's per-turn timings. A test diffs every configuration's SWML against the baseline so a comparison cannot quietly become unfair.

Composes: [Configure a voice AI agent per request for many tenants](configure-an-agent-per-request/), [Extract structured data after a call](extract-structured-data-after-a-call/), [Walk a caller through steps they cannot skip](walk-a-caller-through-ordered-steps/), [Control which tools an AI agent can call at each step](scope-tools-per-step/)

### [Win/loss interview line: post-call extraction validated against a schema you own](https://github.com/signalwire-demos/ai-recipes/tree/main/recipes/25-win-loss-analyzer)

A win/loss interview demo built to show post-call analysis on structured extraction rather than a summary. The post prompt and the validator are generated from one JSON Schema, and a record that fails it is flagged, never repaired.

Composes: [Walk a caller through steps they cannot skip](walk-a-caller-through-ordered-steps/), [Control which tools an AI agent can call at each step](scope-tools-per-step/), [Extract structured data after a call](extract-structured-data-after-a-call/)
