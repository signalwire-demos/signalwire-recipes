"""Shared helpers for recipes/*/verify.py.

Everything here runs offline. A verifier proves a recipe's claim in the artifact
the platform would receive: a SWML document (validated against the SDK's bundled
schema), a REST request (checked against the OpenAPI specs in tools/openapi/),
or a webhook reply.
"""
import json
import os
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
OPENAPI = ROOT / "tools" / "openapi"


def sdk_banner():
    import signalwire
    print(f"sdk {signalwire.__version__} at {signalwire.__file__}")
    return signalwire


# ---- SWML -----------------------------------------------------------------

def validate_swml(doc):
    """Raise AssertionError unless `doc` validates against the SDK's schema."""
    from signalwire.utils.schema_utils import SchemaUtils
    ok, errors = SchemaUtils().validate_document(doc)
    assert ok, "SWML does not validate:\n  " + "\n  ".join(errors)
    return doc


# The methods a Messaging SWML document may use, from
# signalwire.com/docs/swml/reference/messaging (fetched 2026-09-07). The
# bundled schema is the Calling one, so `validate_swml` is the wrong check for
# a messaging document: it refuses `reply` and accepts `send_sms`, which is a
# Calling method for texting from inside a call.
MESSAGING_METHODS = frozenset({"reply", "receive", "execute", "return",
                               "transfer", "goto", "label", "switch", "request"})


def assert_messaging_document(doc, section="main"):
    """Raise AssertionError unless every method in `doc` is a Messaging one."""
    assert doc.get("version") == "1.0.0", doc.get("version")
    steps = doc.get("sections", {}).get(section)
    assert isinstance(steps, list), doc
    for step in steps:
        assert isinstance(step, dict) and len(step) == 1, step
        (name,) = step
        assert name in MESSAGING_METHODS, (
            f"{name} is not a Messaging SWML method; the set is "
            + ", ".join(sorted(MESSAGING_METHODS)))
    return doc


def swml_schema():
    """The SDK's bundled SWML schema as a dict, for reading ranges and enums."""
    import json
    import pathlib
    import signalwire
    path = next(pathlib.Path(signalwire.__file__).parent.rglob("schema.json"))
    return json.loads(path.read_text(encoding="utf-8"))


def load_yaml(path):
    import yaml
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def verbs(doc, section="main"):
    """[(verb_name, params), ...] for a section."""
    out = []
    for item in doc["sections"][section]:
        if isinstance(item, dict):
            (k, v), = item.items()
            out.append((k, v))
        else:
            out.append((item, None))
    return out


def verb_names(doc, section="main"):
    return [k for k, _ in verbs(doc, section)]


def first(doc, verb, section="main"):
    for k, v in verbs(doc, section):
        if k == verb:
            return v
    raise AssertionError(f"no {verb} verb in section {section}: {verb_names(doc, section)}")


# ---- REST -----------------------------------------------------------------

class Recorder:
    """Stands in for RestClient's HttpClient and records every request."""

    def __init__(self, responses=None):
        self.calls = []
        self.responses = list(responses or [])

    def _record(self, method, path, body=None, params=None):
        self.calls.append({"method": method, "path": path, "body": body, "params": params})
        return self.responses.pop(0) if self.responses else {}

    def get(self, path, params=None):
        return self._record("GET", path, None, params)

    def post(self, path, body=None, params=None):
        return self._record("POST", path, body, params)

    def put(self, path, body=None):
        return self._record("PUT", path, body)

    def patch(self, path, body=None):
        return self._record("PATCH", path, body)

    def delete(self, path):
        return self._record("DELETE", path)


def record_everything(client, recorder):
    """Point every namespace/resource hanging off a RestClient at the recorder."""
    seen = set()

    def walk(obj, depth=0):
        if id(obj) in seen or depth > 3:
            return
        seen.add(id(obj))
        if hasattr(obj, "_http"):
            obj._http = recorder
        for name, val in vars(obj).items():
            if name.startswith("__") or isinstance(val, (str, int, float, list, dict, tuple, set)):
                continue
            if hasattr(val, "__dict__"):
                walk(val, depth + 1)

    walk(client)
    return recorder


_SPECS = {}


def spec(kind):
    """'rest' (native) or 'compat'."""
    if kind not in _SPECS:
        _SPECS[kind] = json.loads((OPENAPI / f"{kind}.json").read_text(encoding="utf-8"))
    return _SPECS[kind]


def _deref(s, node):
    while isinstance(node, dict) and "$ref" in node:
        target = s
        for part in node["$ref"].lstrip("#/").split("/"):
            target = target[part]
        node = target
    if isinstance(node, dict) and "allOf" in node:
        merged = {"required": [], "properties": {}}
        for part in node["allOf"]:
            part = _deref(s, part)
            merged["required"] += part.get("required", [])
            merged["properties"].update(part.get("properties", {}))
        node = merged
    return node


def jsonrpc_variants(kind, path, method="post"):
    """The request schema of a JSON-RPC endpoint, one entry per method.

    `/api/ai/chat` documents its six methods as a `oneOf` discriminated by the
    `method` enum. Each entry carries the envelope's required keys, the
    params' required keys and the params' documented properties (dereferenced),
    so a verifier can hold every body to the spec without knowing the method
    list in advance.
    """
    s = spec(kind)
    op = s["paths"][path][method]
    schema = _deref(s, op["requestBody"]["content"]["application/json"]["schema"])
    out = {}
    for variant in schema["oneOf"]:
        variant = _deref(s, variant)
        (name,) = _deref(s, variant["properties"]["method"])["enum"]
        params = _deref(s, variant["properties"]["params"])
        out[name] = {
            "envelope": set(variant["required"]),
            "required": set(params.get("required", [])),
            "documented": {k: _deref(s, v) for k, v in params["properties"].items()},
        }
    return out


_JSON_TYPES = {"object": dict, "array": list, "string": str, "boolean": bool,
               "integer": int, "number": (int, float)}


def conforms(kind, node, value, where="$"):
    """Raise AssertionError unless `value` matches a schema from a vendored spec.

    `node` is a component name or a schema. This is stricter than JSON Schema on
    purpose: a key the schema does not name is refused unless the schema allows
    additional ones, because a misspelt optional field is the mistake that
    validates and then does nothing. It is looser in one place: a `oneOf` passes
    on its first match, because the published spec has branches that overlap (an
    enum of model names beside a plain string). Use it for a SWML verb the SDK's
    bundled schema predates.
    """
    s = spec(kind)
    if isinstance(node, str):
        node = s["components"]["schemas"][node]
    node = _deref(s, node)
    variants = node.get("oneOf") or node.get("anyOf")
    if variants:
        problems = []
        for variant in variants:
            try:
                return conforms(kind, variant, value, where)
            except AssertionError as error:
                problems.append(str(error))
        raise AssertionError(f"{where}: no variant matches: " + " | ".join(problems))
    want = _JSON_TYPES.get(node.get("type"))
    if want:
        typed = isinstance(value, want) and (want is bool or not isinstance(value, bool))
        assert typed, f"{where}: {value!r} is not {node['type']}"
    if "enum" in node:
        assert value in node["enum"], f"{where}: {value!r} not in {node['enum']}"
    if isinstance(value, dict):
        props, extra = node.get("properties", {}), node.get("additionalProperties")
        missing = set(node.get("required", [])) - set(value)
        assert not missing, f"{where}: missing required {sorted(missing)}"
        unknown = set(value) - set(props)
        assert not (props and unknown and not extra), (
            f"{where}: undocumented {sorted(unknown)}")
        for key, item in value.items():
            child = props.get(key, extra if isinstance(extra, dict) else {})
            conforms(kind, child, item, f"{where}.{key}")
    elif isinstance(value, list):
        for i, item in enumerate(value):
            conforms(kind, node.get("items", {}), item, f"{where}[{i}]")
    elif isinstance(value, str):
        assert len(value) >= node.get("minLength", 0), f"{where}: too short"
        assert len(value) <= node.get("maxLength", len(value)), f"{where}: too long"
    elif isinstance(value, (int, float)) and not isinstance(value, bool):
        assert value >= node.get("minimum", value), f"{where}: below the minimum"
        assert value <= node.get("maximum", value), f"{where}: above the maximum"
    return value


def _match_path(template, path):
    pattern = "^" + re.sub(r"\{[^}]+\}", r"[^/]+", template) + "$"
    return re.match(pattern, path) is not None


def assert_documented(kind, method, path, body=None, params=None):
    """The request must exist in the OpenAPI spec; body keys must be documented
    properties and every documented required field must be present. Returns the
    operation object."""
    s = spec(kind)
    if kind == "compat":
        path = re.sub(r"^/api/laml/2010-04-01", "", path)
    hits = [(t, ops) for t, ops in s["paths"].items() if _match_path(t, path)]
    assert hits, f"{method} {path} is not a documented {kind} path"
    # A literal segment beats a placeholder: /documents/search must not be
    # swallowed by /documents/{id}.
    hits.sort(key=lambda h: h[0].count("{"))
    template, ops = hits[0]
    op = ops.get(method.lower())
    assert op, f"{method} not documented for {template} (has {list(ops)})"
    if body is not None:
        content = op.get("requestBody", {}).get("content", {})
        schema = {}
        for ct in ("application/json", "application/x-www-form-urlencoded"):
            if ct in content:
                schema = _deref(s, content[ct].get("schema", {}))
                break
        props = set(schema.get("properties", {}))
        if props:  # some spec entries carry no body schema; then only the path is checked
            unknown = set(body) - props
            assert not unknown, f"undocumented field(s) for {template}: {sorted(unknown)}"
            for req in schema.get("required", []):
                assert req in body, f"{template} requires {req}"
    if params:
        documented = {q["name"] for q in op.get("parameters", []) if q.get("in") == "query"}
        if documented:
            unknown = set(params) - documented
            assert not unknown, f"undocumented query param(s) for {template}: {sorted(unknown)}"
    return op


def node_surface(here, *args, env=None):
    """Type-check, compile and run a recipe's typescript/record.ts, offline.

    Returns the JSON object the recorder printed, or None when the surface's
    node_modules is absent. As with the type check, SIGNALWIRE_REQUIRE_TSC=1
    refuses that, so CI cannot pass on a surface it never ran.

    record.ts is the Node half of the proof: it swaps the client's fetch the way
    the Python verifier swaps client._http, calls the same helpers, and prints
    what it captured. The expected values stay in verify.py.
    """
    ts = pathlib.Path(here) / "typescript"
    tsc = ts / "node_modules" / ".bin" / ("tsc.cmd" if os.name == "nt" else "tsc")
    if not tsc.exists():
        if os.environ.get("SIGNALWIRE_REQUIRE_TSC"):
            raise AssertionError(
                f"SIGNALWIRE_REQUIRE_TSC is set and {tsc} is missing: "
                f"run npm ci in {ts} before verifying")
        return None
    subprocess.run([str(tsc)], cwd=ts, check=True)
    run_env = dict(os.environ)
    run_env.update({
        "SIGNALWIRE_PROJECT_ID": "proj-1234",
        "SIGNALWIRE_API_TOKEN": "PT-test",
        "SIGNALWIRE_SPACE": "example.signalwire.com",
    })
    run_env.update(env or {})
    out = subprocess.run(["node", str(ts / "dist" / "record.js"), *args],
                         cwd=ts, env=run_env, check=True,
                         capture_output=True, text=True).stdout
    # the SDK logs to stdout, so take the last line that is a JSON object
    for line in reversed(out.splitlines()):
        line = line.strip()
        if line.startswith("{"):
            return json.loads(line)
    raise AssertionError(f"typescript/record.ts printed no JSON:\n{out[-800:]}")


def type_check_typescript(here, what="the installed types"):
    """Run tsc --noEmit on a recipe's typescript/ directory.

    Returns the sentence a verifier prints. With no node_modules there is
    nothing to run, which is fine on a machine without npm and is not fine
    where the dependency is supposed to be: SIGNALWIRE_REQUIRE_TSC=1 turns that
    case into a failure, and CI sets it. A check that quietly does not run is
    how three wrong member names would have shipped.
    """
    ts = pathlib.Path(here) / "typescript"
    tsc = ts / "node_modules" / ".bin" / ("tsc.cmd" if os.name == "nt" else "tsc")
    if tsc.exists():
        subprocess.run([str(tsc), "--noEmit"], cwd=ts, check=True)
        return f"typescript type-checked against {what}"
    if os.environ.get("SIGNALWIRE_REQUIRE_TSC"):
        raise AssertionError(
            f"SIGNALWIRE_REQUIRE_TSC is set and {tsc} is missing: "
            f"run npm ci in {ts} before verifying")
    return "typescript not type-checked (run npm ci in typescript/ first)"


def assert_basic_auth_from_env(agent):
    """An AgentBase serves its SWML behind basic auth.

    With no credentials in the environment the SDK generates a password that
    exists only in the running process, so the number's webhook gets a 401 and
    the password changes on every restart. The SDK says so on startup. Every
    agent recipe asserts the credentials came from the environment instead.
    """
    user, password, source = agent.get_basic_auth_credentials(include_source=True)
    # The SDK reports "generated" only for usernames shaped user_*, and it
    # generates "signalwire", so an auto-generated password reports as
    # "provided". Require "environment" rather than trusting the label.
    assert source == "environment", (
        f"basic auth did not come from the environment (source={source!r}); "
        f"set SWML_BASIC_AUTH_USER and SWML_BASIC_AUTH_PASSWORD, or the SDK "
        f"invents a password that exists only in this process and the "
        f"number's webhook gets a 401"
    )
    assert user and password, (user, bool(password))
    return user
