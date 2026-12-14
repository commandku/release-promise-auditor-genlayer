"""Local logic tests with a stubbed genlayer runtime.

Run: python3 tests/test_auditor.py
The stub fakes web fetch and the LLM so validation, verdict handling,
quote storage, and view functions are exercised without a network.
"""
import sys
import types

gl = types.ModuleType("genlayer")
gl_types = types.ModuleType("genlayer.types")


class UserError(Exception):
    pass


class Return:
    def __init__(self, calldata):
        self.calldata = calldata


class Contract:
    pass


def deco(fn):
    return fn


gl.contract = types.SimpleNamespace(Contract=Contract)
gl.public = types.SimpleNamespace(write=deco, view=deco)
gl.vm = types.SimpleNamespace(UserError=UserError, Return=Return)
gl.message = types.SimpleNamespace(sender_address="0x00000000000000000000000000000000000000aa")
gl_types.u256 = int
sys.modules["genlayer"] = gl
sys.modules["genlayer.types"] = gl_types

PAGES = {
    "https://example.com/promise": "We promise full offline mode free for everyone.",
    "https://example.com/release": "Offline mode is live for all users, syncs automatically.",
    "https://example.com/broken": "Export is now limited to 50 per month, Pro required.",
}
LLM = {"verdict": "DELIVERED", "reasoning": "Promise said offline mode, release ships offline mode.",
       "promise_quote": "full offline mode free", "release_quote": "Offline mode is live"}


class Resp:
    def __init__(self, body):
        self.status = 200
        self.body = body.encode()


gl.nondet = types.SimpleNamespace(
    web=types.SimpleNamespace(get=lambda url: Resp(PAGES[url])),
    exec_prompt=lambda prompt, response_format=None: dict(LLM),
)
gl.vm.run_nondet = lambda leader, validator: leader() if validator(Return(leader())) else (_ for _ in ()).throw(AssertionError("validator disagreed"))

sys.path.insert(0, ".")
import release_promise_auditor as mod

c = mod.ReleasePromiseAuditor.__new__(mod.ReleasePromiseAuditor)
c.__init__()
assert c.get_count() == 0 and c.get_latest() == "" and c.get_all_audits() == "[]"

audit_id = c.audit_release("Notesy", "Ship full offline mode free", "https://example.com/promise", "https://example.com/release")
assert audit_id == 0 and c.get_count() == 1
import json
entry = json.loads(c.get_latest())
assert entry["verdict"] == "DELIVERED"
assert entry["promise_quote"] and entry["release_quote"] and entry["reasoning"]
assert json.loads(c.get_audit(0))["project_name"] == "Notesy"
assert c.get_audit(99) == ""

for bad in [
    ("", "p", "https://a.example", "https://b.example"),
    ("X", "", "https://a.example", "https://b.example"),
    ("X", "p", "http://a.example", "https://b.example"),
    ("X", "p", "https://same.example", "https://same.example"),
]:
    try:
        c.audit_release(*bad)
        raise AssertionError("expected UserError for " + repr(bad))
    except UserError:
        pass

LLM["verdict"] = "MAYBE"
try:
    c.audit_release("X", "p", "https://example.com/promise", "https://example.com/release")
    raise AssertionError("expected UserError for bad verdict")
except UserError:
    pass
assert c.get_count() == 1, "failed audits must not store"

print("ALL TESTS PASSED")
