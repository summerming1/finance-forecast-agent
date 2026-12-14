"""Synthetic v12 responses, with the same frozen facts across both array orders."""
from copy import deepcopy

import pytest
from jsonschema import Draft202012Validator
from test_decision_direct_basis import pivot
from test_decision_operations import operation

from finance_forecast_agent import grouped_decision as grouped
from finance_forecast_agent.decision_batch import encode_fixture
from finance_forecast_agent.decision_comparison import encode_fixture as encode_comparison
from finance_forecast_agent.decision_intent import encode_local_fixture
from finance_forecast_agent.decision_slots import encode_slots_fixture
from finance_forecast_agent.decision_summary import encode_summary_fixture
from finance_forecast_agent.focused_diagnostics import author_design_budget
from finance_forecast_agent.focused_identity import identity


@pytest.fixture(scope='module', params=['author_budget_v1', 'mechanical_transfer_v1', None])
def example(request):
    source, *_ = pivot()
    packet = grouped.prepare_comparison_prompt(source, profile=request.param)
    contract = grouped.verify_prompt(packet)['compact_decision_contract']
    _, response, *_ = operation()
    encode_local_fixture(response)
    encode_slots_fixture(response)
    encode_summary_fixture(response)
    encode_fixture(response, direct_contract=contract)
    encode_comparison(response, contract)
    response['actions'][0]['reason'] = {'A1': '缩短历史，检验近期样本的效果。'}
    return packet, contract, response


def diagnostic(slot, branches):
    return {'action': 'diagnose', 'reason': {slot: '先检查起点的残差。'},
            'measurement': {'residuals': '起点的残差如何？'}, 'compare': {'describe': ['C1']},
            'scope': 'development_oof', 'pairs': [], 'factor': None, 'tests': ['H1'], 'basis': [],
            'request': {'expected': '残差均值为正。', 'branches': deepcopy(branches)}}


@pytest.mark.parametrize('kind', ['single', 'windows', 'diagnose_first', 'diagnose_second', 'stop'])
def test_authored_fields_follow_original_slot_even_when_array_is_reversed(example, kind):
    packet, contract, fixture = example
    response = deepcopy(fixture)
    first, = response['actions']
    if kind == 'windows':
        second = deepcopy(first)
        second['reason'] = {'A2': '以另一个窗口来对照。'}
        second['change']['policy']['sessions'] = 756
        second['test']['question'] = '固定同一父方法，换成756行窗口的开发MAE如何？'
        response['actions'].append(second)
    elif kind == 'diagnose_first':
        first['reason'] = {'A2': first['reason'].pop('A1')}
        response['actions'].insert(0, diagnostic('A1', first['test']['branches']))
    elif kind == 'diagnose_second':
        response['actions'].append(diagnostic('A2', first['test']['branches']))
    elif kind == 'stop':
        response.update(hypothesis_updates=[], choice_reason='A1',
                        actions=[{'action': 'stop', 'reason': {'A1': '暂时停止并保留反证。'},
                                  'tests': ['H1'], 'basis': []}])

    originals = deepcopy(response['actions'])
    expected = None
    for ordered in (originals, originals[::-1]) if len(originals) == 2 else (originals,):
        response['actions'] = deepcopy(ordered)
        before = deepcopy(response)
        Draft202012Validator(contract['output_schema']).validate(response)
        canonical, binding = grouped.expand_decision(response, packet)
        assert response == before
        assert binding.pop('raw_response_hash') == identity(before, domain='grouped-response-v1')
        slots = [intent['slot'] for intent in binding['research_intents']]
        assert slots == [next(iter(action['reason'])) for action in originals]
        if contract.get('comparison_profile'):
            for raw, row, receipt in zip(originals, canonical['hypotheses'], binding['design_budgets'], strict=True):
                if 'test' not in raw:
                    assert receipt is None
                else:
                    assert receipt == author_design_budget(row['research_design'], raw)
                    assert receipt['author_characters'] == (94 if raw['change']['policy']['sessions'] == 504 else 88)
        else:
            assert 'design_budgets' not in binding and 'comparison_profile' not in binding
        if expected is not None:
            assert (canonical, binding) == expected
        expected = canonical, binding


def test_invalid_slot_and_missing_fields_still_reject(example):
    packet, _, fixture = example
    for reason in ({'A1': '重复'}, {'A3': '非法'}, {}, None):
        response = deepcopy(fixture)
        action = deepcopy(response['actions'][0])
        if reason is None:
            del action['reason']
        else:
            action['reason'] = reason
        response['actions'].insert(0, action)
        before = deepcopy(response)
        with pytest.raises(ValueError):
            grouped.expand_decision(response, packet)
        assert response == before


def test_budget_still_rejects_stale_source_and_oversized_design(example):
    packet, contract, fixture = example
    canonical, _ = grouped.expand_decision(fixture, packet)
    stale = deepcopy(fixture['actions'][0])
    stale['test']['question'] = '在另一个窗口中会怎样？'
    with pytest.raises(ValueError, match='original scientific fields'):
        author_design_budget(canonical['hypotheses'][0]['research_design'], stale)
    if contract.get('comparison_profile'):
        response = deepcopy(fixture)
        response['actions'][0]['test']['branches'] = dict.fromkeys(stale['test']['branches'], '验' * 250)
        Draft202012Validator(contract['output_schema']).validate(response)
        with pytest.raises(ValueError, match='budget'):
            grouped.expand_decision(response, packet)
