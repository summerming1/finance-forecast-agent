from copy import deepcopy

import pytest
from jsonschema import Draft202012Validator

from finance_forecast_agent.decision_comparison import apply_transfer, source_obligations, transfer_shape
from finance_forecast_agent.focused_diagnostics import author_design_budget
from finance_forecast_agent.grouped_schema_projection import compact_closed_required


def design(reason, alternative, refs):
    return {'competing_explanation': alternative, 'falsification_condition': 'f',
            'decision': {'visible_basis': {'description': reason, 'evidence_refs': refs},
                         'priority_reason': reason, 'experiment_question': 'q',
                         'feedback_update': {'supports': 's', 'weakens': 'w', 'not_distinguished': 'i', 'next_step': 'n'}}}


@pytest.mark.parametrize('count', [999, 1000, 1001])
def test_author_unicode_budget_and_independent_internal_bytes(count):
    item = design('研' * 313, '研' * 313, ['E' * 75] * 6)
    item['decision']['feedback_update']['next_step'] = '测' * (count - 631)
    if count > 1000:
        with pytest.raises(ValueError, match='budget'):
            author_design_budget(item)
        return
    receipt = author_design_budget(item)
    assert receipt['author_characters'] == count
    assert receipt['characters_by_source']['alternative'] == receipt['characters_by_source']['reason'] == 313
    short = deepcopy(item)
    short['decision']['visible_basis']['evidence_refs'] = ['E' * 20] * 6
    assert author_design_budget(short)['author_characters'] == count
    assert receipt['serialized_bytes'] - author_design_budget(short)['serialized_bytes'] == 330
    short['decision']['visible_basis']['description'] = '空' * 7000
    with pytest.raises(ValueError, match='byte budget'):
        author_design_budget(short)


def test_measurement_unique_defaults_and_schema_required_choices():
    from finance_forecast_agent.diagnostic_measurements import measurement_contract

    for name, spec in measurement_contract()['measurements'].items():
        keys = ['measurement', 'scope', 'pairs', 'factor', 'basis']
        branch = {'type': 'object', 'additionalProperties': False, 'properties': {k: {} for k in keys},
                  'required': keys[:], 'oneOf': [{'properties': {'measurement': {'propertyNames': {'enum': [name]}}}}]}
        transfer_shape(branch)
        choices = {key for key, needed in [('scope', len(spec['scopes']) != 1),
                                           ('pairs', spec['pairs'] != 'none'), ('factor', spec['factor_required'])]
                   if needed}
        raw = {'measurement': {name: 'which quantity?'}, **dict.fromkeys(choices, 'chosen')}
        for schema in (branch, compact_closed_required(branch)):
            check = Draft202012Validator(schema)
            assert check.is_valid(raw)
            for key in choices:
                assert not check.is_valid({k: v for k, v in raw.items() if k != key})
        apply_transfer(raw | {'action': 'diagnose'})
    action = {'action': 'diagnose', 'measurement': {'paired_group_loss': 'which group?'}}
    apply_transfer(action)
    assert (action['scope'], action['pairs'], action['factor'], action['basis']) == ('development_oof', [], None, [])
    with pytest.raises(ValueError, match='conflicting'):
        apply_transfer(action | {'scope': 'selected_train'})


def test_transfer_scopes_are_unique_and_do_not_supply_scientific_fields():
    for kind, scope in [('ablate', 'contribution'), ('simplify', 'simplification')]:
        action = {'action': kind}
        apply_transfer(action)
        assert action == {'action': kind, 'basis': [], 'metric_scope': scope}
    action = {'action': 'improve'}
    apply_transfer(action)
    assert 'metric_scope' not in action
    c = {'experiment_fact_links': {'E1': ['F1', 'F2']}, 'version_evidence_worklist': {
        'rows': [['H1', ['h', 1], [], ['F1']], ['H2', ['h', 2], ['F1'], []]]}}
    assert source_obligations(c) == {'E1': {'F1': ['H1'], 'F2': []}}


def test_pair_reports_original_received_separately_from_compile_and_truncation():
    from run_core_research_live import pair_delivery

    jobs = [{'key': k} for k in ('a', 'b')]
    rows = [{'case_id': k, 'delivery': 'model_text_received', 'upstream_http_numbers': [i],
             'status': 'strictly_valid_REQUIRES_SEMANTIC_REVIEW' if i == 1 else 'failed_or_invalid'}
            for i, k in enumerate(('a', 'b'), 1)]
    rows[1]['strict_evaluation'] = 'REJECTED'
    calls = [{'case': k, 'number': i, 'state': 'response_received', 'http_status': 200, 'model': 'm', 'provider': 'p',
              'base_url': 'u', 'actual_generation': {}, 'finish_reason': 'stop'} for i, k in enumerate(('a', 'b'), 1)]
    incomplete = pair_delivery(jobs, rows, calls)
    assert not incomplete['comparable_originals']
    assert incomplete['configuration'] == 'UNKNOWN'
    assert all(m['complete'] for m in incomplete['members'].values())
    for call in calls:
        call['actual_generation'] = {'max_tokens': 4096, 'temperature': 0, 'enable_thinking': False,
                                     'response_format': {'type': 'json_object'}}
    report = pair_delivery(jobs, rows, calls)
    assert report['comparable_originals'] and report['strict_accepted'] == 1
    assert report['assessment'] == 'COMPARABLE_STRICT_REJECTION'
    calls[-1]['finish_reason'] = 'length'
    truncated = pair_delivery(jobs, rows, calls)
    assert not truncated['comparable_originals']
    assert truncated['members']['b']['completion'] == 'TRUNCATED'
