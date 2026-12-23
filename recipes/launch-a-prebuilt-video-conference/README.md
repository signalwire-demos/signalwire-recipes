# Launch a prebuilt video conference

> One POST creates a themed video conference from a `display_name` and the options the spec documents. One GET lists the tokens the spec documents for it, each with a name, a token and scopes.

**Scenario:** a workshop that wants a video room in its own colours without building a room UI

## What this demonstrates

You `POST /api/video/conferences` to create a prebuilt conference, themed with
the colour fields the REST spec lists. Those are `light_primary`,
`dark_primary`, and the background, foreground, success and negative colours
for each theme. `display_name` is the one required field. `name`, `quality`,
`layout`, `record_on_start`, `join_from`, `join_until` and `enable_chat` are
among the options. The spec's `200` response schema carries the `id` you pass
to `GET /api/video/conferences/{id}/conference_tokens`, which lists its
tokens. The spec's token schema carries `name`, `token` and `scopes`. You
reach both as `client.video.conferences.create` and
`client.video.conferences.list_conference_tokens`. The SignalWire reference
describes these conferences as a prebuilt UI with no code required
(https://signalwire.com/docs/apis/rest/video/video-conferences/create-video-conference).

## How it works

```python
def launch(display_name, *, name=None, record_on_start=False, quality="720p",
           layout="grid-responsive", primary="#F72A72", join_from=None, join_until=None):
    body = {"display_name": display_name, "record_on_start": record_on_start,
            "quality": quality, "layout": layout,
            "light_primary": primary, "dark_primary": primary}
    for key, value in (("name", name), ("join_from", join_from), ("join_until", join_until)):
        if value:
            body[key] = value
    return client.video.conferences.create(**body)

def tokens(conference_id):
    return client.video.conferences.list_conference_tokens(conference_id)
```

What the platform receives:

```json
POST /api/video/conferences
{"display_name": "Workshop stand-up", "name": "workshop-standup",
 "record_on_start": true, "quality": "720p", "layout": "grid-responsive",
 "light_primary": "#F72A72", "dark_primary": "#F72A72",
 "join_from": "2026-09-03T09:00:00Z", "join_until": "2026-09-03T10:00:00Z"}

GET /api/video/conferences/<id>/conference_tokens
```

You pass the `id` from the create response to the token listing. Each token
carries `scopes`, which the spec describes as "a list of permissions". The spec also
documents `POST /api/video/conference_tokens/{id}/reset`, titled "Reset
conference token", for a token you need to invalidate.

## Run it

```bash
cd python
pip install -r requirements.txt
cp ../.env.example .env          # then edit .env: your project id, API token and space
python app.py "Workshop stand-up" workshop-standup
```

There is no server to expose; the script speaks to the REST API and exits. You
see the conference, then its tokens.

## Limitations

The tests behind this recipe cover the requests and the documented shapes.
Which tokens a real conference has, and what each one's `scopes` hold, appear
only in the live response.

The conference UI is the platform's, per the reference above. For a room UI you
build yourself, see `create-a-video-room-and-join-from-the-browser`.

## What to change first

Set the colours to your brand and give the conference your own `display_name`,
the one field it cannot do without.
