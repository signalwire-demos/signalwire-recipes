# Stream a video room to RTMP

> One POST to a room's streams path with a `url` asks the platform to stream the room's session to an RTMP or RTMPS server of yours. The stream id in the response is the handle: a PUT to the stream's path carries a new `url`, and a DELETE by id answers `204`.

**Scenario:** a workshop stand-up on video that a wider audience watches on a streaming platform

## What this demonstrates

SignalWire's REST spec documents `POST /api/video/rooms/{id}/streams` with one
required field, `url`. Its description reads "RTMP or RTMPS URL. This must be
the address of a server accepting incoming RTMP/RTMPS streams." The `201`
response carries the stream's `id`, `url` and `stream_type`. You then address
the stream by that id. The spec titles `PUT /api/video/streams/{id}` "Update
stream" and requires the same `url`, and titles `DELETE
/api/video/streams/{id}` "Delete stream", answering `204`. `GET
/api/video/rooms/{id}/streams` lists a room's streams. You reach the four as
`rooms.create_stream`, `streams.update`, `streams.delete` and
`rooms.list_streams` under `client.video`.

## How it works

```python
def start_stream(room_id, url=None):
    url = url or RTMP_URL
    return client.video.rooms.create_stream(room_id, url=url)

def move_stream(stream_id, url):
    return client.video.streams.update(stream_id, url=url)

def stop_stream(stream_id):
    return client.video.streams.delete(stream_id)
```

What the platform receives:

```http
POST /api/video/rooms/<room_id>/streams
{"url": "rtmps://live.example.com/app/stream-key"}

PUT /api/video/streams/<stream_id>
{"url": "rtmp://backup.example.com/app/stream-key"}

DELETE /api/video/streams/<stream_id>
```

Keep the URL in `RTMP_URL` and out of the code, because it may contain a
stream key. The room is one you already have; the spec documents the
same `url` field on `POST /api/video/conferences/{id}/streams` for a prebuilt
conference.

## Run it

```bash
cd python
pip install -r requirements.txt
cp ../.env.example .env          # then edit .env: credentials and RTMP_URL
ROOM_ID="your-room-id"           # from create-a-video-room-and-join-from-the-browser
python app.py start "$ROOM_ID"   # prints the stream, including its id
STREAM_ID="id-returned-by-start"
python app.py move "$STREAM_ID" rtmp://other.example.com/app/key
python app.py stop "$STREAM_ID"
python app.py list "$ROOM_ID"
```

You expose no server; the script speaks to the REST API and exits.

## Limitations

The tests behind this recipe cover the requests and the documented shapes.
Whether frames reach your RTMP server, when they start, and at what resolution
are the platform's side of a live session.

Creating the room is a different recipe,
`create-a-video-room-and-join-from-the-browser`. This one starts from a room
id.

## What to change first

Point the stream at your own RTMP or RTMPS server. To move it later,
`move_stream` sends a new `url`, the one property the spec's update body has.
