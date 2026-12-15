"""Official GenLayer direct mode quote validation test.

Run with genlayer-test installed:
    pytest tests/direct/test_quote_validation_direct.py -v
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]


def test_exact_quote_accepted_and_invented_quote_rejected_by_validator(
    direct_vm, direct_deploy, direct_alice
):
    contract = direct_deploy(str(ROOT / "release_promise_auditor.py"))
    direct_vm.sender = direct_alice
    direct_vm.mock_web(r".*example\.com/a.*", {"status": 200, "body": 'full offline mode free'})
    direct_vm.mock_web(r".*example\.com/b.*", {"status": 200, "body": 'Offline mode is live'})
    direct_vm.mock_llm(r".*", json.dumps({'verdict': 'DELIVERED', 'reasoning': 'ok', 'promise_quote': 'full offline mode free', 'release_quote': 'Offline mode is live'}))

    contract.audit_release(*['Notesy', 'offline', 'https://example.com/a', 'https://example.com/b'])
    assert contract.get_count() == 1

    invented = dict({'verdict': 'DELIVERED', 'reasoning': 'ok', 'promise_quote': 'full offline mode free', 'release_quote': 'Offline mode is live'})
    invented["promise_quote"] = "invented quote not on page"
    assert direct_vm.run_validator(leader_result=invented) is False
    assert direct_vm.run_validator(leader_result=dict({'verdict': 'DELIVERED', 'reasoning': 'ok', 'promise_quote': 'full offline mode free', 'release_quote': 'Offline mode is live'})) is True
