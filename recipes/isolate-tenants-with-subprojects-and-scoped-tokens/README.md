# Isolate tenants with subprojects and scoped tokens

> One POST creates a subproject, and a second creates an API token bound to it through `subproject_id` with exactly the permissions you list. The spec's permission enum is the whole vocabulary, and `management` is not in this token's list.

**Scenario:** a SaaS that gives each customer their own numbers, logs and credentials on one SignalWire account

## What this demonstrates

`POST /api/projects` creates a subproject. The REST spec requires one field,
`name`, and its `201` response schema carries `id`, `subproject` and
`parent_project_id`. `POST /api/project/tokens` creates an API token. The spec
requires `name` and `permissions`, and takes `subproject_id` to bind the token
to a subproject. `permissions` is a list drawn from the spec's
`Project.TokenPermission` enum: calling, chat, datasphere, fax, management,
messaging, numbers, pubsub, storage, tasking and video. The spec documents no
GET for tokens, so you read the token value from the create response and never
fetch it again.

The SDK wraps the token path as `client.project.tokens.create`. It has no
wrapper for `POST /api/projects` in 3.0.1, so that request goes through the
HTTP client every namespace shares.

## How it works

```python
PERMISSIONS = ["messaging", "calling"]

def create_tenant(name, permissions=PERMISSIONS):
    project = http.post("/api/projects", body={"name": name, "force_https_requests": True})
    token = client.project.tokens.create(name=f"{name} api", permissions=list(permissions),
                                         subproject_id=project["id"])
    return {"project_id": project["id"], "token_id": token["id"],
            "permissions": token["permissions"], "token": token["token"]}
```

What the platform receives:

```json
POST /api/projects
{"name": "Ridgeline Cycles", "force_https_requests": true}

POST /api/project/tokens
{"name": "Ridgeline Cycles api", "permissions": ["messaging", "calling"],
 "subproject_id": "<id from the first response>"}
```

`force_https_requests` is one of four booleans the project create takes; the
spec says webhooks and callbacks for the project must then use HTTPS. The
token's list leaves out `management`, the permission this script's own token
needs to create projects and tokens. What the platform refuses a token without
it is the platform's enforcement, not this recipe's proof.

## Run it

```bash
cd python
pip install -r requirements.txt
cp ../.env.example .env          # then edit .env: your parent project's credentials
python app.py "Ridgeline Cycles"
```

You expose no server; the script speaks to the REST API and exits. It prints
the token once. Store it in the tenant's secrets then, because the spec
documents no request that returns it again.

## Limitations

The tests behind this recipe cover the requests and the documented shapes.
What a token bound to one subproject can see of another is the platform's
enforcement, and this recipe does not exercise it. Treat the isolation as a
property to test against your account, not one this folder proves.

The spec's project response also carries `signing_key`, and it documents
`POST /api/projects/{id}/signing-key/rotate`, titled "Rotate a project's
signing key". You verify the path exists; you do not call it here.

## What to change first

Give each tenant's token only the permissions it uses. Leave `management` out:
a tenant's token should not carry the permission that creates tenants.
