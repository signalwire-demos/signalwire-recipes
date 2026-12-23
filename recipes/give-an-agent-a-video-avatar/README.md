# Give a voice AI agent a video avatar

> Three `ai.params`, `video_idle_file`, `video_listening_file` and `video_talking_file`, give an agent a face on a video call. The schema names the state each one plays for.

**Scenario:** a bike shop's video front desk that shows a face rather than a blank tile

## What this demonstrates

The bundled schema documents three parameters under `ai.params`.
`video_idle_file` is the "URL of a video file to play when AI is idle".
`video_listening_file` is the one "to play when AI is listening to the user
speak". `video_talking_file` is the one "to play when AI is talking". Each
carries the schema's note that it requires a call that supports video. You
supply three URLs, one per state, and the schema's descriptions say which state
each is for.

## How it works

```python
AVATAR = {
    "video_idle_file": f"{BASE}/idle.mp4",
    "video_listening_file": f"{BASE}/listening.mp4",
    "video_talking_file": f"{BASE}/talking.mp4",
}

class FaceAgent(AgentBase):
    def __init__(self):
        super().__init__(name="face", route="/face")
        self.prompt_add_section("Role", "You are the front desk at Ridgeline Cycles, on a video call. ...")
        self.set_params(AVATAR)
```

What the platform receives, inside the `ai` verb:

```json
"params": {"video_idle_file": "https://media.example.com/avatar/idle.mp4",
           "video_listening_file": "https://media.example.com/avatar/listening.mp4",
           "video_talking_file": "https://media.example.com/avatar/talking.mp4"}
```

`set_params` merges into the agent's params, so the three sit beside whatever
else you set. The `swml/` surface is the same verb written by hand. Make short
clips, loop them cleanly, and host them where the platform can fetch them.

## Run it

```bash
cd python
pip install -r requirements.txt
cp ../.env.example .env          # then edit .env: AVATAR_BASE_URL and the basic-auth pair
python app.py
```

The webhook needs a public HTTPS URL. For a local run, expose port 3000 with a
tunnel such as ngrok and use that hostname. A video call is what shows the
face. Give the agent a Fabric address by creating a SWML webhook resource whose
`primary_request_url` is `https://<user>:<password>@<your-host>/face/`.
`let-a-browser-dial-your-agent-with-no-dashboard-setup` shows the steps. Then
dial that address from a video-capable client.

## Limitations

The tests behind this recipe cover the document and the schema. Which clip
plays when, and how the switch looks, are the platform's side of a live video
call.

The clips are files you host. The schema says nothing about format or length;
short, loopable, and served with a correct content type is the safe reading.

The schema does not reject an unknown key under `params`, so a typo in one of
the three names validates and does not configure the documented parameter.
Copy the names from the schema.

## What to change first

Point `AVATAR_BASE_URL` in `.env` at your own three clips and run the agent to
see your face on a call.
