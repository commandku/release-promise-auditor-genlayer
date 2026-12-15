"""Quote validation tests with a stubbed genlayer runtime.

Run: python3 tests/test_quote_validation.py
Proves invented quotes are rejected by leader validation and by the
validator quote check, while exact literal quotes are accepted.
"""
import pathlib
import sys
import types

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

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
gl.message = types.SimpleNamespace(
    sender_address="0x00000000000000000000000000000000000000aa"
)
gl_types.u256 = int
sys.modules["genlayer"] = gl
sys.modules["genlayer.types"] = gl_types

PAGES = {'https://example.com/a': 'We promise full offline mode free.', 'https://example.com/b': 'Offline mode is live for all users.'}
LLM = {'verdict': 'DELIVERED', 'reasoning': 'Shipped as promised.', 'promise_quote': 'full offline mode free', 'release_quote': 'Offline mode is live'}
VALID_LLM = dict(LLM)


class Resp:
    def __init__(self, body):
        self.status = 200
        self.body = body.encode()


gl.nondet = types.SimpleNamespace(
    web=types.SimpleNamespace(get=lambda url: Resp(PAGES[url])),
    exec_prompt=lambda prompt, response_format=None: dict(LLM),
)
gl.vm.run_nondet = (
    lambda leader, validator: leader()
    if validator(Return(leader()))
    else (_ for _ in ()).throw(AssertionError("validator disagreed"))
)

import release_promise_auditor as mod

source = (ROOT / "release_promise_auditor.py").read_text()
lines = source.splitlines()
assert lines[0] == "# v0.4.0"
assert lines[1].startswith('# { "Depends": "py-genlayer:')
assert lines[2] == ""
assert "gracetyn" not in source.lower()

# Helper level: valid exact quote accepted, invented, empty and
# overlong quotes rejected without truncation.
page = list(PAGES.values())[0]
assert mod.is_exact_quote(VALID_LLM["promise_quote"], page)
assert not mod.is_exact_quote("invented quote not on page", page)
assert not mod.is_exact_quote("   ", page)
assert not mod.is_exact_quote("a" * 241, "a" * 300)
assert mod.exact_quote_or_raise(VALID_LLM["promise_quote"], page, "promise_quote")
try:
    mod.exact_quote_or_raise("invented quote not on page", page, "promise_quote")
    raise AssertionError("expected UserError for invented quote")
except UserError:
    pass

c = mod.ReleasePromiseAuditor.__new__(mod.ReleasePromiseAuditor)
c.__init__()
args = ['Notesy', 'Ship offline mode', 'https://example.com/a', 'https://example.com/b']

# Valid exact quotes accepted end to end.
c.audit_release(*args)
assert c.get_count() == 1

# Leader rejects an invented quote even when verdict is valid.
LLM["promise_quote"] = "invented quote not on page"
try:
    c.audit_release(*args)
    raise AssertionError("expected UserError for invented leader quote")
except UserError:
    pass
assert c.get_count() == 1, "invented quote must not store"
LLM.clear()
LLM.update(VALID_LLM)

# Validator independently rejects leader data with an invented quote,
# even though its own judgement would agree on the verdict.
captured = {}


def capture_run_nondet(leader, validator):
    captured["validator"] = validator
    return leader()


gl.vm.run_nondet = capture_run_nondet
c.audit_release(*args)
validator = captured["validator"]
invented = dict(VALID_LLM)
invented["promise_quote"] = "invented quote not on page"
assert validator(Return(invented)) is False
assert validator(Return(dict(VALID_LLM))) is True

print("QUOTE VALIDATION TESTS PASSED")
