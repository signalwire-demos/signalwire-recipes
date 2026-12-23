# Record a video room

> `record_on_start: true` on a room makes the platform record each of its sessions. A session's recordings list over REST, each with a `uri`, a `status` and a `duration`, and a DELETE by recording id asks the platform to delete one and answers `204`.

**Scenario:** a workshop stand-up on video that the people who missed it watch later

## What this demonstrates

Recording is a property of the room, not a button in the call. The REST spec's
`POST /api/video/rooms` takes `record_on_start`, a boolean. The spec describes
it as "Specifies whether to start recording a Room Session when one is started
for this Room". From then on the recordings are REST objects. `GET
/api/video/room_sessions/{id}/recordings` lists a session's, and each carries
`status`, `duration`, `format`, `size_in_bytes` and a `uri`. `GET
/api/video/room_recordings/{id}` reads one, and `DELETE
/api/video/room_recordings/{id}` asks for its deletion and answers `204`. You
reach them as `client.video.rooms.create`,
`client.video.room_sessions.list_recordings`, and
`client.video.room_recordings` `get` and `delete`.

## How it works

```python
def create_room(name=ROOM):
    return client.video.rooms.create(name=name, display_name="Workshop stand-up",
                                     record_on_start=True)

def recordings_of(session_id):
    return client.video.room_sessions.list_recordings(session_id)

def delete_recording(recording_id):
    return client.video.room_recordings.delete(recording_id)
```

What the platform receives:

```json
POST /api/video/rooms
{"name": "workshop-standup", "display_name": "Workshop stand-up", "record_on_start": true}

GET /api/video/room_sessions/<session_id>/recordings
GET /api/video/room_recordings/<recording_id>
DELETE /api/video/room_recordings/<recording_id>
```

Read the session id from `GET /api/video/room_sessions`, which the SDK exposes
as `client.video.room_sessions.list`. The recordings list and the get both
document a `media_ttl` query parameter; the recipe leaves it at the platform's
default.

## Run it

```bash
cd python
pip install -r requirements.txt
cp ../.env.example .env          # then edit .env: your project id, API token and space
python app.py room               # once
python app.py sessions           # after a session: the ids to ask about
python app.py recordings <session_id>
python app.py get <recording_id>
python app.py delete <recording_id>
```

There is no server to expose; the script speaks to the REST API and exits. To
hold a session, join the room from a browser the way
`create-a-video-room-and-join-from-the-browser` does, then leave. Then list the
session's recordings and read each one's `status`.

## Limitations

The tests behind this recipe cover the requests and the documented shapes.
When a recording reaches `completed`, and what the `uri` serves, are the
platform's side of a live session.

Do not look here for starting a recording from inside the call. The Browser
SDK v4 reference labels `startRecording` unimplemented, so the room property is
the documented switch.

## What to change first

Name the room after your own meeting. Keep `record_on_start=True`: a room
without it asks for no automatic recording. The spec documents no default for
the field.
