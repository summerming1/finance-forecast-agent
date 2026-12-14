"""Synthetic ledger only. No live entry point, training or upstream calls."""
import json
from copy import deepcopy
from types import SimpleNamespace

import pytest
import run_core_research_live as driver

from finance_forecast_agent.focused_identity import file_sha256
from finance_forecast_agent.llm_adapters import decision_response_format


@pytest.fixture
def ledger():
    jobs = [{'key': k, 'case_id': k} for k in ('a', 'b')]
    rows = [{'case_id': k, 'upstream_http_numbers': [i], 'delivery': 'model_text_received',
             'status': 'strictly_valid_REQUIRES_SEMANTIC_REVIEW'} for i, k in enumerate(('a', 'b'), 1)]
    calls = [{'case': k, 'number': i, 'state': 'response_received', 'http_status': 200,
              'finish_reason': 'stop', 'raw_envelope_sha256': k * 64,
              'provider': 'p', 'base_url': 'url', 'model': 'm',
              'actual_generation': {'temperature': 0, 'enable_thinking': False,
                                    'response_format': {'type': 'json_object'}, 'max_tokens': 4096}}
             for i, k in enumerate(('a', 'b'), 1)]
    return jobs, rows, calls


@pytest.mark.parametrize('structured', [False, True])
def test_complete_registered_originals_do_not_claim_scientific_or_joint_success(ledger, structured):
    jobs, rows, calls = ledger
    if structured:
        schema = {'properties': {'actions': {'type': 'array', 'items': {'type': 'object'}}},
                  'required': ['actions'], 'additionalProperties': False}
        fmt = decision_response_format({'compact_decision_contract': {'authoring_form_version': 12,
                                        'output_schema': schema}}, model='qwen4-max',
                                       endpoint=driver.ENDPOINT, thinking=False)
        assert fmt['type'] == 'json_schema'
        for c in calls:
            c['actual_generation'].update(response_format=fmt, stream=False)
    calls.append({'case': 'unrelated', 'number': 3})
    rows.append({'case_id': 'unrelated'})
    saved = deepcopy(ledger)
    report = driver.pair_delivery(jobs, rows, calls)
    assert ledger == saved
    assert report['comparable_originals'] and report['configuration'] == 'MATCH'
    assert report['assessment'] == 'REQUIRES_RAW_SEMANTIC_REVIEW' and report['strict_accepted'] == 2
    assert report['scientific_review'] == report['joint_acceptance'] == 'NOT_RUN'
    assert report['actual_originals']['a']['actual_generation'] == calls[0]['actual_generation']
    assert report['members']['a']['raw_sha256'] == 'a' * 64
    assert report['members']['a']['structure'] == 'UNKNOWN'


@pytest.mark.parametrize('key', ['provider', 'base_url', 'model', 'actual_generation', 'temperature',
                                 'enable_thinking', 'max_tokens', 'response_format'])
def test_missing_identical_config_is_never_a_match(ledger, key):
    for c in ledger[2]:
        del (c if key in c else c['actual_generation'])[key]
    report = driver.pair_delivery(*ledger)
    assert not report['comparable_originals'] and report['configuration'] == 'UNKNOWN'
    assert report['members']['a']['complete'] and report['members']['a']['configuration'] == 'UNKNOWN'


@pytest.mark.parametrize('field,value', [
    ('model', ' '), ('provider', False), ('base_url', []), ('actual_generation', None),
    ('actual_generation', 'string'), ('actual_generation', {}), ('actual_generation', []),
    ('max_tokens', True), ('max_tokens', 4096.0), ('max_tokens', 4097), ('max_tokens', 0),
    ('temperature', False), ('temperature', '0'), ('temperature', float('nan')),
    ('temperature', float('inf')), ('temperature', -1), ('temperature', 2),
    ('enable_thinking', 0), ('enable_thinking', True), ('stream', 0), ('stream', True),
    ('response_format', {}), ('response_format', {'type': 'json_schema', 'json_schema': {}}),
    ('response_format', {'type': 'json_object', 'extra': True}), ('response_format', 'json_object'),
    ('unregistered_setting', False)])
def test_bad_configuration_never_crashes_or_becomes_equal(ledger, field, value):
    for c in ledger[2]:
        (c if field in c else c['actual_generation'])[field] = value
    report = driver.pair_delivery(*ledger)
    assert report['configuration'] == 'UNKNOWN' and not report['comparable_originals']
    assert report['members']['a']['complete']
    json.dumps(report, allow_nan=False)


@pytest.mark.parametrize('field,value', [('model', 'other'), ('provider', 'other'),
                                         ('base_url', 'other'), ('temperature', 1), ('stream', False)])
def test_actual_configuration_mismatch_or_unproven_equivalence(ledger, field, value):
    second = ledger[2][1]
    (second if field in second else second['actual_generation'])[field] = value
    report = driver.pair_delivery(*ledger)
    assert not report['comparable_originals']
    assert report['configuration'] == ('UNKNOWN' if field == 'stream' else 'MISMATCH')
    assert len(report['actual_originals']) == 2


@pytest.mark.parametrize('fault', ['absent_row', 'duplicate_row', 'missing_number', 'duplicate_number',
                                   'invalid_number', 'out_of_range', 'wrong_case', 'duplicate_job',
                                   'missing_job_key', 'wrong_job_case', 'absent_call', 'ambiguous_call',
                                   'inconsistent_attempt_receipt', 'unlisted_attempt', 'wrong_order'])
def test_incomplete_or_ambiguous_registration_or_attempt_identity(ledger, fault):
    jobs, rows, calls = ledger
    if fault == 'absent_row':
        rows.pop()
    elif fault == 'duplicate_row':
        rows.append(deepcopy(rows[1]))
    elif fault == 'missing_number':
        del rows[1]['upstream_http_numbers']
    elif fault == 'duplicate_number':
        rows[1]['upstream_http_numbers'] = [2, 2]
    elif fault == 'invalid_number':
        rows[0]['upstream_http_numbers'] = [True]
    elif fault == 'out_of_range':
        rows[1]['upstream_http_numbers'] = [12]
        calls[1]['number'] = 12
    elif fault == 'wrong_case':
        calls[1]['case'] = 'a'
    elif fault == 'duplicate_job':
        jobs.append(deepcopy(jobs[0]))
    elif fault == 'missing_job_key':
        del jobs[1]['key']
    elif fault == 'wrong_job_case':
        jobs[1]['case_id'] = 'c'
    elif fault == 'absent_call':
        calls.pop()
    elif fault == 'ambiguous_call':
        calls.append({'case': 'other', 'number': 2})
    elif fault == 'inconsistent_attempt_receipt':
        rows[1]['upstream_attempts'] = [{'number': 2, 'finish_reason': 'length'}]
    else:
        calls.append(dict(calls[1], number=3))
        if fault == 'wrong_order':
            rows[1]['upstream_http_numbers'] = [3, 2]
    report = driver.pair_delivery(*ledger)
    assert not report['comparable_originals'] and report['issues']
    if fault == 'absent_row':
        assert report['members']['b']['delivery'] == 'delivery_unknown'


@pytest.mark.parametrize('fault', ['finish', 'delivery', 'http', 'state', 'not_sent', 'last_attempt_failed'])
def test_strict_acceptance_cannot_supply_missing_transport_or_end(ledger, fault):
    _, rows, calls = ledger
    if fault == 'finish':
        del calls[1]['finish_reason']
    elif fault == 'delivery':
        del rows[1]['delivery']
    elif fault == 'http':
        calls[1]['http_status'] = 503
    elif fault == 'state':
        calls[1]['state'] = 'unknown'
    elif fault == 'not_sent':
        rows[1].update(upstream_http_numbers=[], delivery='not_sent', status='NOT_RUN')
        calls.pop()
    else:
        rows[1].update(upstream_http_numbers=[2, 3], delivery='delivery_unknown', status='failed_or_invalid')
        calls.append({'case': 'b', 'number': 3, 'state': 'unknown', 'raw_envelope_sha256': 'c' * 64})
    report = driver.pair_delivery(*ledger)
    member = report['members']['b']
    assert not member['complete'] and not report['comparable_originals']
    if fault == 'finish':
        assert member['completion'] == 'UNKNOWN' and member['strict']
        assert report['configuration'] == 'MATCH'
    if fault == 'not_sent':
        assert member['delivery'] == 'not_sent'
    if fault == 'last_attempt_failed':
        assert member['raw_sha256'] == 'c' * 64 and member['attempts'] == [2, 3]


@pytest.mark.parametrize('status', ['NOT_RUN', 'failed_or_invalid', None])
def test_unknown_strict_outcome_is_not_a_rejection(ledger, status):
    ledger[1][1]['status'] = status
    report = driver.pair_delivery(*ledger)
    assert report['comparable_originals'] and report['strict_accepted'] == 1
    assert report['assessment'] == 'COMPARABLE_STRICT_UNRESOLVED'
    assert report['members']['b']['strict_evaluation'] in ('UNKNOWN', 'NOT_RUN')


@pytest.mark.parametrize('failure,expected', [('record', 'NOT_RUN'), ('compile', 'REJECTED'), ('save', 'UNKNOWN')])
def test_only_explicit_compiler_rejection_is_reported_as_such(tmp_path, monkeypatch, ledger, failure, expected):
    jobs, _, calls = ledger
    guard = SimpleNamespace(exchange=None, stopped=False, calls=[])
    recorder = SimpleNamespace(replay=SimpleNamespace(preflight_write=lambda **kw: None), last_fixture_path=None)

    def record(**_kw):
        call = calls[len(guard.calls)]
        path = tmp_path / f"call-{call['number']:02d}.raw-envelope.json"
        path.write_text(json.dumps({'body': {'choices': [{'message': {'content': '{}'}}]}}))
        call.update(raw_path=str(path), raw_envelope_sha256=file_sha256(path))
        guard.calls.append(call)
        if failure == 'record' and guard.label == 'b':
            raise ValueError('recording failed')

    def evaluate(_text, job):
        if job['key'] == 'b' and failure == 'compile':
            raise ValueError('rejected by compiler')
        return {'validation': {'status': 'STRUCTURALLY_VALID_NOT_SEMANTIC_PASS'}}

    write = driver.atomic_json

    def persist(path, body):
        if path.name == 'b.review.json' and failure == 'save':
            raise OSError('disk unavailable')
        write(path, body)

    recorder.complete_json = record
    monkeypatch.setattr(driver, 'FixtureRecordingLLM', lambda *_: recorder)
    monkeypatch.setattr(driver, 'evaluate_response', evaluate)
    monkeypatch.setattr(driver, 'atomic_json', persist)
    work = [dict(job, arm='matched_feedback', payload={}) for job in jobs]
    rows = driver.semantic_challenges(tmp_path, work, guard, driver.SettledWorkerRelay(180), SimpleNamespace())
    report = driver.pair_delivery(work, rows, calls)
    assert report['members']['b']['strict_evaluation'] == expected
    assert report['members']['a']['structure'] == 'STRUCTURALLY_VALID_NOT_SEMANTIC_PASS'
    assert report['comparable_originals'] and report['strict_accepted'] == 1
    assert (report['assessment'] == 'COMPARABLE_STRICT_REJECTION') == (failure == 'compile')
