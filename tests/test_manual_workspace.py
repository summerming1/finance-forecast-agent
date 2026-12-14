"""A user-controlled one-step experiment, using only synthetic local price data."""
import json
import sys
from pathlib import Path

import pytest
from test_focused_pr5_delivery import _write_chart
from test_focused_r6_workspace import _wait_task

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "apps"))
from workspace_ui_service import WorkspaceUI

from finance_forecast_agent import research_mission as mission
from finance_forecast_agent.focused_identity import file_sha256
from finance_forecast_agent.focused_persistence import load_research_request, manual_input_hashes
from finance_forecast_agent.focused_research import ResearchBudget
from finance_forecast_agent.task_queue import LocalTaskQueue


@pytest.fixture
def experiment(tmp_path):
    raw = tmp_path / 'simulation.json'
    _write_chart(raw, 1200)
    meta = tmp_path / 'source.json'
    meta.write_text('{"provenance_type":"simulation_only"}')
    service = WorkspaceUI(tmp_path / 'state.sqlite3', default_project=tmp_path / 'project')
    return service, {'raw_path': str(raw), 'source_metadata': str(meta), 'data_consent': True,
                     'manual_experiment': {'v': 1, 'axis': 'training_window', 'sessions': 504}}


def _attempts(service):
    with service.store.transaction() as db:
        return db.execute("SELECT COUNT(*), COALESCE(SUM(reserved),0) FROM attempts").fetchone()[:]


def _confirmed(service, form):
    preview = service.preflight(form)
    return {'form': form, 'confirmed': True, 'preflight_hash': preview['preflight_hash']}


def test_manual_preflight_is_read_only_and_bound_to_inputs(experiment):
    service, form = experiment
    preview = service.preflight(form)
    action = preview['manual_preview']
    assert action['source'] == 'manual_window_v1'
    assert action['sessions'] == 504
    assert len(action['folds']) == 4
    assert all(row['eligible_count'] >= 756 and row['selected_count'] == 504 for row in action['folds'])
    assert preview['initial_fit_calls'] == 12
    assert preview['budget']['max_fit_calls'] == 16
    assert preview['fit_calls_started'] == preview['http_requests_sent'] == 0
    assert preview['dataset']['exposure'] == 'simulation_only'
    args = _confirmed(service, form)
    with pytest.raises(PermissionError):
        service.execute('create', {**args, 'confirmed': False}, 'no-consent')
    with pytest.raises(PermissionError):
        service.execute('create', {**args, 'form': {**form, 'data_consent': False}}, 'no-license')
    other = {**form, 'manual_experiment': {**form['manual_experiment'], 'sessions': 756}}
    with pytest.raises(ValueError, match='preflight'):
        service.execute('create', {**args, 'form': other}, 'window-changed')
    for key in ('raw_path', 'source_metadata'):
        path = Path(form[key])
        old = path.read_bytes()
        path.write_bytes(old + b' ')
        with pytest.raises(ValueError, match='preflight'):
            service.execute('create', args, 'changed-' + key)
        path.write_bytes(old)
    assert service.snapshot()['campaigns'] == []
    assert _attempts(service) == (0, 0)


@pytest.mark.parametrize('change', [
    {'manual_experiment': None}, {'manual_experiment': {'v': 1, 'axis': 'training_window', 'sessions': 504.0}},
    {'mode': 'live', 'live_consent': True}, {'mode': 'replay'}, {'feature_strategy': {'arm': 'random'}},
    {'research_protocol_id': 'evidence_research_v1'}, {'entry_mode': 'provided_start'}, {'input_kind': 'controlled'},
    {'change_scope': 'feature_window_model'}, {'budget': {'max_fit_calls': 32}},
    {'manual_input_hashes': {}}, {'literature_review_ids': ['untrusted']}, {'preset': 'quick'},
])
def test_manual_preflight_rejects_hidden_settings(experiment, change):
    service, form = experiment
    with pytest.raises((TypeError, ValueError, PermissionError)):
        service.preflight({**form, **change})
    assert service.snapshot()['campaigns'] == []
    assert _attempts(service) == (0, 0)


def test_manual_mission_api_cannot_bypass_authoritative_options(experiment):
    service, form = experiment
    pid = mission.register_workspace_project(service.state_path, service.default_project)
    inputs = {key: form[key] for key in ('raw_path', 'source_metadata')}
    choice = {'manual_experiment': form['manual_experiment']}
    absent = manual_input_hashes(form['raw_path'], None)
    assert absent['source_metadata_sha256'] is None
    for overrides in [{'budget': ResearchBudget()}, {'advisor_mode': 'live'}, {'advisor_mode': 'replay'},
                      {'expected_manual_inputs': absent},
                      {'options': {**choice, 'manual_input_hashes': absent}},
                      {'options': {**choice, 'continuation_from': {}}},
                      {'options': {**choice, 'advisor_wire_version': 'evidence_decision_v7'}}]:
        with pytest.raises(ValueError):
            mission.submit_workspace_mission(service.state_path, pid, **inputs, start_immediately=False,
                                            **{'options': choice, **overrides})
    assert not mission.workspace_queue(service.state_path).list(dispatch=False)
    assert _attempts(service) == (0, 0)


def test_unknown_submission_requires_inspection_not_another_dispatch(experiment, monkeypatch):
    service, form = experiment
    args = _confirmed(service, form)

    def interrupted(_queue):
        raise ConnectionError("simulated interruption during dispatch")

    monkeypatch.setattr(LocalTaskQueue, 'dispatch', interrupted)
    with pytest.raises(ConnectionError):
        service.execute('create', args, 'unknown')
    with pytest.raises(RuntimeError, match='do not automatically retry'):
        service.execute('create', args, 'unknown')
    rows = service.snapshot()['campaigns']
    assert len(rows) == 1 and rows[0]['status'] == 'queued'
    assert _attempts(service) == (0, 0)


@pytest.mark.parametrize('sessions', [504, 756])
def test_manual_confirmation_existing_worker_and_reopen(experiment, sessions):
    service, form = experiment
    manual = form['manual_experiment']
    manual['sessions'] = sessions
    args = _confirmed(service, form)
    created = service.execute('create', args, 'once')
    queue = mission.workspace_queue(service.state_path)
    finished = _wait_task(queue, created['task_id'], timeout=100)
    assert finished.status == 'completed', Path(finished.log_path).read_text()
    assert service.execute('create', args, 'once') == created
    other = {**form, 'manual_experiment': {**manual, 'sessions': 756 if sessions == 504 else 504}}
    with pytest.raises(ValueError, match='Operation identity'):
        service.execute('create', _confirmed(service, other), 'once')
    assert len(queue.list(dispatch=False)) == 1
    p, c = created['project_id'], created['campaign_id']
    reopened = WorkspaceUI(service.state_path)
    view = reopened.snapshot(p, c)
    assert view['campaigns'][0]['manual_experiment'] == manual
    current = view['current']
    req = current['request']
    assert req['options']['manual_experiment'] == manual
    assert req['manual_input_hashes'] == {'raw_sha256': file_sha256(form['raw_path']),
                                         'source_metadata_sha256': file_sha256(form['source_metadata'])}
    cmd = finished.command
    frozen = load_research_request(cmd[cmd.index('--request-json') + 1], cmd[cmd.index('--request-hash') + 1])
    assert frozen['manual_experiment'] == manual
    assert frozen['manual_input_hashes'] == req['manual_input_hashes']
    payload = current['payload']
    assert payload['campaign']['research_options']['manual_experiment'] == manual
    assert payload['scientific_claim'] == 'simulation_only_no_financial_evidence'
    assert payload['fit_calls'] == 16
    assert payload['resource_usage']['provider']['http_requests'] == 0
    assert len(payload['rounds']) == 1
    assert len(payload['rounds'][0]['items']) == 1
    candidate = payload['rounds'][0]['items'][0]['candidate']
    plan = reopened.store.get('campaign:' + c, 'plan:1')['plan']
    assert plan['advisor_source'] == 'manual_window_v1'
    assert plan['items'][0]['candidate']['training_policy'] == candidate['training_policy']
    assert view['campaigns'][0]['manual_summary']['mae'] == payload['rounds'][0]['items'][0]['result']['metrics']['mae']
    assert candidate['training_policy']['sessions'] == sessions
    assert candidate['candidate_id'] == current['selected_candidate_id']
    assert current['deliverable'] is False
    for action in ('preview_continue', 'continue', 'refit'):
        with pytest.raises(ValueError, match='manual'):
            reopened.execute(action, {**created, 'candidate_id': candidate['candidate_id'], 'confirmed': True}, action)
    assert len(queue.list(dispatch=False)) == 1


@pytest.mark.parametrize('kind', ['raw_path', 'source_metadata', 'request'])
def test_manual_worker_rejects_same_name_replacement_before_any_fit(experiment, monkeypatch, kind):
    service, form = experiment
    args = _confirmed(service, form)
    with monkeypatch.context() as ctx:
        ctx.setattr(LocalTaskQueue, 'dispatch', lambda self: None)
        created = service.execute('create', args, 'pending')
    queue = mission.workspace_queue(service.state_path)
    task = queue.load(created['task_id'])
    assert task.status == 'queued'
    if kind == 'request':
        target = Path(task.command[task.command.index('--request-json') + 1])
        request = json.loads(target.read_bytes())
        request['manual_experiment']['sessions'] = 756
        target.write_text(json.dumps(request))
    else:
        path = Path(form[kind])
        path.write_bytes(path.read_bytes() + b' ')  # parseable, semantically unchanged
    queue.dispatch()
    failed = _wait_task(queue, task.task_id, timeout=90)
    assert failed.status == 'blocked'
    log = Path(failed.log_path).read_text()
    assert ('request hash mismatch' if kind == 'request' else 'manual input') in log
    assert _attempts(service) == (0, 0)
    assert service.store.get('campaign:' + created['campaign_id'], 'contract') is None
    assert len(queue.list(dispatch=False)) == 1
    current = service.snapshot(created['project_id'], created['campaign_id'])['current']
    assert current['summary']['conclusion_code'] == 'incomplete_research'
    assert current['payload']['fit_calls'] == 0 and current['comparison'] is None

def test_bundled_simulation_cannot_default_to_historical(experiment, tmp_path):
    service, form = experiment
    example = service.snapshot()["config"]["window_example"]
    inputs = {**form, **example}
    preview = service.preflight(inputs)
    assert preview["dataset"]["exposure"] == "simulation_only"
    assert not Path(example["project_dir"]).exists()
    wrong = tmp_path / "real.json"
    wrong.write_text('{"provenance_type":"historical_development_only"}')
    for source in ("", str(wrong)):
        with pytest.raises(ValueError, match="simulation_only"):
            service.preflight({**inputs, "source_metadata": source})
    assert _attempts(service) == (0, 0)
