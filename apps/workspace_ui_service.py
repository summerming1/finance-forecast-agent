"""Thin UI adapter over the existing Mission API; no new executor or evaluator.

Lives outside the research package intentionally: changing presentation must not
change the package-wide frozen research source identity. The trusted local
operator supplies the state path and tenant, never a browser command.
"""
from __future__ import annotations

import base64
import copy
import hashlib
import json
from pathlib import Path
from typing import Any

import workspace_evidence as evidence

from finance_forecast_agent import research_mission as mission
from finance_forecast_agent.focused_data import FocusedTaskSpec
from finance_forecast_agent.focused_identity import file_sha256, identity
from finance_forecast_agent.focused_literature import literature_choices
from finance_forecast_agent.focused_persistence import manual_input_hashes, manual_request
from finance_forecast_agent.focused_protocol import FEATURE_GROUPS
from finance_forecast_agent.focused_research import FocusedResearchController, ResearchBudget
from finance_forecast_agent.focused_state import RuntimeDB, now, safe_id
from finance_forecast_agent.focused_summary import build_candidate_comparison, build_round_reviews
from finance_forecast_agent.llm_adapters import OpenAIJsonClient, safe_error_facts

FORM_FIELDS = {
    'project_id', 'project_dir', 'raw_path', 'source_metadata', 'input_kind', 'input_contract',
    'mode', 'entry_mode', 'starting_config', 'change_scope', 'allowed_feature_groups', 'research_notes',
    'preset', 'budget', 'fixture_dir', 'replay_call_ids', 'literature_project', 'literature_review_ids',
    'data_consent', 'live_consent', 'feature_strategy', 'diagnostic_mode',
    'research_protocol_id', 'evidence_send_consent', 'advisor_wire_version', 'manual_experiment',
}
BUDGET_FIELDS = {'max_rounds', 'max_new_candidates_per_round', 'max_fit_calls', 'max_advisor_calls',
                 'max_http_requests', 'max_provider_seconds'}
MUTATIONS = {'register_project', 'create', 'refit', 'continue', 'resume', 'review', 'cancel'}
ACTIONS = MUTATIONS | {'read_fold', 'preflight', 'preview_continue', 'download_model', 'export_research', 'literature'}


def _text(value: Any, *, required: bool = False, maximum: int = 4096) -> str:
    if not isinstance(value, str) or len(value) > maximum or '\x00' in value:
        raise ValueError('Invalid text field')
    if required and not value.strip():
        raise ValueError('Required field is empty')
    return value.strip()


def _download(data: bytes, name: str) -> dict:
    if len(data) > 64 * 1024 * 1024:
        raise ValueError('Artifact exceeds the UI 64 MiB transfer limit; use the existing local export path.')
    return {'download': {'base64': base64.b64encode(data).decode('ascii'), 'filename': name,
                         'mime': 'application/zip', 'sha256': hashlib.sha256(data).hexdigest()}}


class WorkspaceUI:
    def __init__(self, state_path: str | Path, *, tenant_id: str = 'default',
                 default_project: str | Path = 'projects/finance_agent'):
        self.state_path = Path(state_path).resolve()
        self.tenant_id = safe_id(tenant_id)
        self.default_project = Path(default_project).resolve()
        self.store = RuntimeDB(self.state_path)

    def _project(self, project_id: str) -> dict:
        project = next((p for p in mission.workspace_projects(self.state_path, tenant_id=self.tenant_id)
                        if p['project_id'] == project_id), None)
        if not project:
            raise PermissionError('Unknown project or tenant mismatch')
        return project

    def _prepare(self, form: dict) -> tuple[dict, dict]:
        if not isinstance(form, dict) or set(form) - FORM_FIELDS:
            raise ValueError('Unsupported research request fields')
        if form.get('data_consent') is not True:
            raise PermissionError('Explicit data/permission confirmation is required')
        mode = form.get('mode', 'deterministic')
        manual = 'manual_experiment' in form
        if manual:
            common = {'project_id', 'project_dir', 'raw_path', 'source_metadata', 'data_consent', 'mode', 'input_kind'}
            manual_options, manual_budget = manual_request(
                {k: v for k, v in form.items() if k not in common}, advisor_mode=mode)
            form = {**form, **manual_options}
        if mode not in {'deterministic', 'live', 'replay'}:
            raise ValueError('Unsupported Advisor mode')
        if mode == 'live' and form.get('live_consent') is not True:
            raise PermissionError('Live requires explicit provider cost and data transmission consent')
        project_id = form.get('project_id') or ''
        project_dir = (Path(self._project(project_id)['root']) if project_id else
                       Path(_text(form.get('project_dir', str(self.default_project)), required=True)).resolve())
        raw = Path(_text(form.get('raw_path', ''), required=True)).resolve()
        source_value = _text(form.get('source_metadata', ''))
        source = Path(source_value).resolve() if source_value else None
        if not raw.is_file() or (source is not None and not source.is_file()):
            raise FileNotFoundError('The selected input or source metadata does not exist on the server')
        input_kind = form.get('input_kind', 'yahoo')
        options: dict[str, Any] = {'entry_mode': form.get('entry_mode', 'goal'),
                                  'change_scope': form.get('change_scope', 'explore'),
                                  'context_mode': 'compact_v1',
                                  'research_notes': _text(form.get('research_notes', ''), maximum=4000)}
        method_mode = options['change_scope'] in {'feature_window','feature_window_model'}
        price_mode = options['change_scope'] in {'price_features','feature_window','feature_window_model'}
        if method_mode:
            options['diagnostic_mode'] = 'on'
        if form.get('research_protocol_id') is not None:
            if not method_mode or form['research_protocol_id']!='evidence_research_v1':
                raise ValueError('Unsupported research protocol/profile pair')
            options['research_protocol_id']=form['research_protocol_id']
            if mode=='live':
                if form.get('evidence_send_consent') is not True:
                    raise PermissionError('New evidence protocol requires explicit consent for question/history/parent evidence sends')
                from finance_forecast_agent.research_state import evidence_send_manifest
                options['evidence_send_authorization']=evidence_send_manifest()
        if form.get('advisor_wire_version') is not None:
            from finance_forecast_agent.focused_persistence import validate_advisor_wire_options
            options['advisor_wire_version'] = form['advisor_wire_version']
            validate_advisor_wire_options(options)
        if form.get('diagnostic_mode') is not None:
            options['diagnostic_mode'] = form['diagnostic_mode']
        if 'feature_strategy' in form:
            if not price_mode:
                raise ValueError('Price planning policy requires the explicit price_features scope')
            options['feature_strategy'] = copy.deepcopy(form['feature_strategy'])
        if price_mode and input_kind != 'yahoo':
            raise ValueError('Price feature research currently requires frozen adjusted-price Yahoo JSON')
        if input_kind == 'controlled':
            contract = form.get('input_contract')
            if not isinstance(contract, dict) or not all(contract.get(k) for k in
                    ('dataset_format', 'source_name', 'license_status', 'provenance_type')):
                raise ValueError('Controlled data requires its explicit source, permission and temporal/feature contract')
            options['input_contract'] = copy.deepcopy(contract)
        elif input_kind != 'yahoo':
            raise ValueError('Unsupported input type')
        elif form.get('input_contract'):
            raise ValueError('Yahoo input cannot silently carry a different external contract')
        if options['entry_mode'] == 'provided_start':
            options['starting_baseline'] = copy.deepcopy(form.get('starting_config'))
            if options['change_scope']=='feature_window_model' and isinstance(options['starting_baseline'],dict):
                # Empty parameters explicitly select the named registered pack;
                # supplied nonempty parameters are validated, never overwritten.
                start=options['starting_baseline']
                if start.get('model_params') == {}:
                    from finance_forecast_agent.focused_methods import registered_model_params
                    start['model_params']=registered_model_params(start.get('model_family'))
        elif form.get('starting_config'):
            raise ValueError('Goal entry cannot carry a hidden user model')
        if form.get('allowed_feature_groups') is not None:
            if not isinstance(form['allowed_feature_groups'], list) or not form['allowed_feature_groups']:
                raise ValueError('Select an explicit, non-empty feature scope')
            options['allowed_feature_groups'] = list(form['allowed_feature_groups'])
        review_ids = form.get('literature_review_ids', [])
        if not isinstance(review_ids, list) or len(review_ids) > 3 or any(not isinstance(x, str) for x in review_ids):
            raise ValueError('Select at most three actual reviewed source revisions')
        options['literature_review_ids'] = review_ids
        options['literature_project'] = str(Path(form.get('literature_project') or project_dir).resolve())
        fixture = str(Path(form.get('fixture_dir') or project_dir/'llm_fixtures_focused').resolve())
        if mode == 'replay':
            mapping = form.get('replay_call_ids')
            if not isinstance(mapping, dict) or not mapping or any(not isinstance(k, str) or
                    not isinstance(v, str) for k, v in mapping.items()):
                raise ValueError('Replay requires an explicit prompt-hash to call-ID mapping')
            options['replay_call_ids'] = mapping
        elif form.get('replay_call_ids'):
            raise ValueError('Replay call mapping supplied for a non-Replay run')
        confirmed_inputs = None
        if manual:
            options = manual_options
            budget = manual_budget
            confirmed_inputs = manual_input_hashes(raw, source)
        elif form.get('preset', 'quick') == 'quick':
            if method_mode:
                one_shot = (options.get('feature_strategy') or {}).get('arm') == 'one_shot'
                budget = ResearchBudget(max_rounds=1 if one_shot else 2,
                    max_new_candidates_per_round=2, max_fit_calls=32)
            elif price_mode:
                one_shot = (options.get('feature_strategy') or {}).get('arm') == 'one_shot'
                budget = ResearchBudget(max_rounds=1, max_new_candidates_per_round=1,
                    max_fit_calls=32 if one_shot else 20)
            else:
                budget = mission.quick_trial_budget(starting_config=options.get('starting_baseline'))
        elif form.get('preset') == 'custom':
            supplied = form.get('budget', {})
            if not isinstance(supplied, dict) or set(supplied) - BUDGET_FIELDS:
                raise ValueError('Unsupported budget fields')
            budget = ResearchBudget(**supplied)
        else:
            raise ValueError('Unsupported budget preset')
        for key, low, high in [('max_rounds', 1, 20), ('max_new_candidates_per_round', 1, 6),
                               ('max_fit_calls', 12, 500), ('max_advisor_calls', 1, 40),
                               ('max_http_requests', 1, 200), ('max_provider_seconds', 1, 86400)]:
            if not low <= getattr(budget, key) <= high:
                raise ValueError('Budget is outside the workspace bounds: ' + key)
        frame, snapshot, provenance, specs, raw_history = mission.load_workspace_input(
            raw, source, options, include_raw_history=True, expected_input_hashes=confirmed_inputs)
        controller = FocusedResearchController(
            project_dir=project_dir, task=FocusedTaskSpec(exposure=snapshot.exposure) if price_mode else FocusedTaskSpec(),
            dataset=snapshot, frame=frame, budget=budget,
            advisor_mode=mode, fixture_dir=fixture, state_path=self.state_path, tenant_id=self.tenant_id,
            starting_baseline=options.get('starting_baseline'), entry_mode=options['entry_mode'],
            change_scope=options['change_scope'], allowed_feature_groups=options.get('allowed_feature_groups'),
            research_notes=options.get('research_notes', ''), input_provenance=provenance, feature_specs=specs,
            literature_project=options.get('literature_project'), literature_review_ids=review_ids,
            context_mode='compact_v1', replay_call_ids=options.get('replay_call_ids'),
            raw_history=raw_history, feature_strategy=options.get('feature_strategy'),
            manual_experiment=options.get('manual_experiment'),
            research_protocol_id=options.get('research_protocol_id'),
            advisor_wire_version=options.get('advisor_wire_version'),
            evidence_send_authorization=options.get('evidence_send_authorization'),
            diagnostic_mode=options.get('diagnostic_mode'), use_memory_prior=not bool(options.get('diagnostic_mode')))
        controller.split_spec.build_splits(len(frame))
        if budget.max_fit_calls < controller.required_initial_fit_calls():
            raise ValueError('Budget is too small for the fixed controls and user start')
        provider = OpenAIJsonClient().contract() if mode == 'live' else {}
        if mode == 'live' and review_ids:
            controller._check_literature_send()  # permissions only; no model request
        request = {'project_id': project_id, 'project_dir': str(project_dir), 'raw_path': str(raw),
                   'source_metadata': str(source) if source else None, 'options': options,
                   'budget': budget.to_dict(), 'advisor_mode': mode, 'fixture_dir': fixture}
        binding = {'request': request, 'raw_sha256': snapshot.raw_sha256,
                   'dataset_fingerprint': snapshot.semantic_fingerprint,
                   'source_metadata_sha256': (confirmed_inputs['source_metadata_sha256'] if manual
                                              else file_sha256(source) if source else None),
                   'literature': controller.literature_snapshot, 'provider': provider}
        if manual:
            request['manual_input_hashes'] = confirmed_inputs
            binding.update(manual_preview=controller.manual_preview, split_spec=controller.split_spec.to_dict())
        preview = {'preflight_hash': identity(binding, domain='workspace-ui-preflight-v1'),
                   'dataset': snapshot.to_dict(), 'budget': budget.to_dict(),
                   'input_verification': provenance or {'provenance_type': 'historical_development_only'},
                   'feature_groups': controller.allowed_feature_groups,
                   'initial_fit_calls': controller.required_initial_fit_calls(),
                   'mode': mode, 'literature_count': len(review_ids), 'currency_cost': None,
                   'provider': provider, 'fit_calls_started': 0, 'http_requests_sent': 0}
        if manual:
            preview.update(manual_experiment=options['manual_experiment'], manual_preview=controller.manual_preview,
                           split_spec=binding['split_spec'], manual_input_hashes=confirmed_inputs)
        if price_mode:
            from finance_forecast_agent.focused_feature_program import feature_capability
            preview.update(feature_capability=feature_capability(), feature_strategy=controller.feature_strategy,
                planning_policy=controller._feature_policy(), literature_capabilities=[
                    {'review_id': row['evidence_id'], **row.get('recipe_capabilities', {
                        'local_executable': row['applicability']['executable'], 'audit_package_exportable': True,
                        'full_model_bundle_exportable': None})} for row in controller.literature_snapshot])
        if method_mode:
            from finance_forecast_agent.focused_methods import method_capability, model_method_capability
            preview['method_capability'] = (model_method_capability()
                if options['change_scope']=='feature_window_model' else method_capability())
            if controller.research_protocol_id:preview['research_protocol_id']=controller.research_protocol_id
            if options.get('advisor_wire_version') is not None:
                preview['advisor_wire_version'] = options['advisor_wire_version']
        return request, preview

    def preflight(self, form: dict) -> dict:
        return self._prepare(form)[1]

    def snapshot(self, project_id: str = '', campaign_id: str = '', candidate_id: str = '') -> dict:
        projects = mission.workspace_projects(self.state_path, tenant_id=self.tenant_id)
        if project_id:
            self._project(project_id)
        campaigns, errors = [], []
        with self.store.transaction() as db:
            links = [json.loads(r[0]) for r in db.execute("SELECT payload FROM objects WHERE ns='workspace-campaigns'")]
            for link in links:
                if link.get('tenant_id') != self.tenant_id:
                    continue
                request = self.store.read(db, 'workspace-requests', link['request_key'])
                task_row = db.execute('SELECT payload FROM queue_tasks WHERE task_id=?', (link['task_id'],)).fetchone()
                if not request or not task_row:
                    errors.append('A registered campaign has missing request/task records; use legacy recovery tools.')
                    continue
                task = json.loads(task_row[0])
                cid = (task.get('research_context') or {}).get('campaign_id')
                if not cid:
                    continue
                final = self.store.read(db, 'campaign:' + cid, 'final', {}) or {}
                campaigns.append({'project_id': link['project_id'], 'mission_id': link['mission_id'],
                                  'campaign_id': cid, 'task_id': task['task_id'],
                                  'question': request.get('question', mission.SUPPORTED_QUESTION),
                                  'notes': (request.get('options') or {}).get('research_notes', ''),
                                  'status': final.get('execution_status') or task['status'],
                                  'outcome': final.get('research_outcome'), 'mode': request['advisor_mode'],
                                  'created_at': task.get('created_at', ''), 'updated_at': task.get('updated_at', '')})
                if 'manual_experiment' in (request.get('options') or {}):
                    items = [row for batch in final.get('rounds', []) for row in batch.get('items', [])
                             if row.get('status') == 'completed']
                    result = (items[0].get('result') or {}) if len(items) == 1 else {}
                    recommendation = (final.get('diagnostic_research') or {}).get('recommendation') or {}
                    campaigns[-1].update(manual_experiment=request['options']['manual_experiment'],
                        manual_summary={'mae': (result.get('metrics') or {}).get('mae'),
                                        'selection': recommendation.get('selection_action')})
        campaigns.sort(key=lambda r: (r['updated_at'], r['campaign_id']), reverse=True)
        result = {'schema_version': 'agent_workspace_ui_v1', 'projects': projects, 'campaigns': campaigns,
                  'current': None, 'errors': errors, 'input_choices': [],
                  'config': {'default_project': str(self.default_project),
                             'state_path': str(self.state_path), 'tenant': self.tenant_id,
                             'task': FocusedTaskSpec().to_dict(), 'feature_groups': FEATURE_GROUPS, 'no_automatic_paid_calls': True}}
        examples = Path(__file__).resolve().parent / 'window_example'
        if (examples / 'simulation.json').is_file() and (examples / 'source.json').is_file():
            result['config']['window_example'] = {
                'raw_path': str(examples / 'simulation.json'), 'source_metadata': str(examples / 'source.json'),
                'project_dir': str(self.state_path.parent / 'window-example-project'),
            }
        if project_id:
            result['input_choices'] = mission.workspace_input_choices(self.state_path, project_id, tenant_id=self.tenant_id)
        if not campaign_id:
            return result
        current = mission.workspace_campaign(self.state_path, project_id, campaign_id, tenant_id=self.tenant_id)
        payload = current['payload']
        details = current['projection']['candidate_details']
        candidates = []
        controls = {r['candidate']['candidate_id'] for r in payload.get('baseline_results', [])}
        start = (payload.get('incumbent_result') or {}).get('candidate', {}).get('candidate_id')
        for cid, detail in details.items():
            data = detail.get('result') or detail
            candidates.append({'id': cid, 'candidate': detail['candidate'], 'metrics': data.get('metrics', {}),
                               'fold_metrics': data.get('fold_metrics', []),
                               'status': detail.get('status', 'completed'),
                               'role': 'fixed_control' if cid in controls else 'user_start' if cid == start else 'research_candidate',
                               'is_user_start': cid == start, 'hypothesis': detail.get('hypothesis'),
                               'config_diff': detail.get('config_diff'), 'feedback': detail.get('feedback'),
                               'research_verdict': data.get('research_verdict'),
                               'actual_features': data.get('actual_features', []),
                               'feature_execution': data.get('feature_execution'),
                               'training_execution': data.get('training_execution'),
                               'diagnostic': detail.get('diagnostic'), 'observation': detail.get('observation'),
                               'reused_candidate_id': detail.get('reused_candidate_id')})
        manual = 'manual_experiment' in (current['request'].get('options') or {})
        selected = candidate_id if candidate_id in details else payload.get('best_candidate_id')
        if manual and candidate_id not in details:
            selected = next((row['id'] for row in candidates if row['role'] == 'research_candidate'), selected)
        if selected not in details:
            selected = next(iter(details), '')
        selection = next((r for r in candidates if r['id'] == selected), None)
        deliverable = bool(not manual and selection and selection['status'] == 'completed' and
                           not selection['candidate']['model_family'].startswith('naive_') and
                           current['task']['status'] == 'completed')
        refits = mission.workspace_refits(self.state_path, project_id, campaign_id, selected,
                                         tenant_id=self.tenant_id) if selected and not manual else []
        # Delivery is explicit and independent of the read-only inspected candidate.
        recommendation = (payload.get('diagnostic_research') or {}).get('recommendation') or {}
        recommended_id = (recommendation.get('selected_recommendation') or {}).get('candidate_id')
        if recommended_id not in details:
            recommended_id = None  # Never promote legacy best/selected as a frozen recommendation.
        delivery = {'recommendation_id': recommended_id, 'by_candidate': {}}
        for row in candidates:
            eligible = bool(not manual and row['status'] == 'completed' and
                            not row['candidate']['model_family'].startswith('naive_') and
                            current['task']['status'] == 'completed')
            records = refits if manual or row['id'] == selected else mission.workspace_refits(
                self.state_path, project_id, campaign_id, row['id'], tenant_id=self.tenant_id)
            delivery['by_candidate'][row['id']] = {'eligible': eligible, 'refits': records}
        summary = mission.workspace_research_summary(self.state_path, project_id, campaign_id, tenant_id=self.tenant_id)
        safe_events = [{k: e[k] for k in ('type', 'event_type', 'at', 'created_at', 'candidate_id',
                       'round_index', 'error_type', 'status') if k in e} for e in current['events'][-100:]]
        evaluation_windows = []
        reference_id = payload.get('research_start_candidate_id') or payload.get('best_baseline_candidate_id')
        entry = self.store.get('campaign:' + campaign_id, 'result:' + reference_id) if reference_id else None
        if entry:
            accepted_result = entry['row'].get('result', entry['row'])
            prediction_ref = accepted_result.get('prediction_artifact_ref')
            for ref in entry.get('artifacts', []):
                if ref['path'] != prediction_ref:
                    continue
                root = Path(current['root']).resolve()
                target = root / ref['path']
                if target.is_symlink() or root not in target.resolve().parents:
                    raise ValueError('prediction display path mismatch')
                data = target.read_bytes()
                if hashlib.sha256(data).hexdigest() != ref['sha256']:
                    raise ValueError('prediction display hash mismatch')
                prediction = json.loads(data)
                rows = prediction['rows']
                if prediction['candidate_id'] != reference_id or prediction['campaign_id'] != campaign_id:
                    raise ValueError('prediction display identity mismatch')
                for fold_id in sorted({r['fold_id'] for r in rows}):
                    dates = [r.get('session_date') for r in rows if r['fold_id'] == fold_id]
                    if not all(isinstance(d, str) and d for d in dates):
                        continue
                    evaluation_windows.append({'fold_id': fold_id, 'start': min(dates),
                                               'end': max(dates), 'count': len(dates)})
        result['current'] = {'payload': payload, 'task': current['task'], 'link': current['link'],
                             'delivery': delivery,
                             'evaluation_windows': evaluation_windows,
                             'candidate_comparisons': {r['id']: build_candidate_comparison(
                                 payload, current['accepted_manifests'], r['id'])
                                 for r in candidates if r['role'] == 'research_candidate'},
                             'request': current['request'], 'summary': summary,
                             'round_reviews': build_round_reviews(payload, manifests=current['accepted_manifests']),
                             'selected_candidate_id': selected, 'candidates': candidates, 'refits': refits,
                             'deliverable': deliverable, 'review': current['review'], 'events': safe_events,
                             'best_comparison': build_candidate_comparison(payload, current['accepted_manifests'], payload['best_candidate_id']) if payload.get('best_candidate_id') else None,
                             'comparison': build_candidate_comparison(payload, current['accepted_manifests'], selected)
                             if selected else None}
        if evidence.allowed(current):
            result['current']['fold_evidence'] = evidence.summaries(payload, result['current']['candidate_comparisons'])
        return result

    def _once(self, action: str, args: dict, operation_id: str, run) -> dict:
        safe_id(operation_id)
        key = identity({'tenant': self.tenant_id, 'operation_id': operation_id}, domain='workspace-ui-operation-v1')
        digest = identity({'action': action, 'args': args}, domain='workspace-ui-request-v1')
        with self.store.transaction() as db:
            old = self.store.read(db, 'workspace-ui-operations', key)
            if old:
                if old['request_hash'] != digest:
                    raise ValueError('Operation identity cannot be rebound to another action or candidate')
                if old['status'] == 'completed':
                    return old['result']
                raise RuntimeError('Previous operation is incomplete or failed; do not automatically retry. Inspect existing records.')
            self.store.write(db, 'workspace-ui-operations', key,
                             {'status': 'started', 'request_hash': digest, 'action': action, 'started_at': now()}, immutable=True)
        try:
            value = run()
        except Exception as exc:
            # If storage itself fails this may also fail. No exactly-once claim.
            self.store.put('workspace-ui-operations', key,
                           {'status': 'failed_or_unknown', 'request_hash': digest, 'action': action,
                            'error': safe_error_facts(exc, phase='workspace_ui')})
            raise
        self.store.put('workspace-ui-operations', key,
                       {'status': 'completed', 'request_hash': digest, 'action': action, 'result': value})
        return value

    def execute(self, action: str, args: dict, operation_id: str) -> dict:
        if action not in ACTIONS or not isinstance(args, dict):
            raise ValueError('Unsupported workspace action')
        if action in MUTATIONS | {'export_research'} and args.get('confirmed') is not True:
            raise PermissionError('This action requires explicit confirmation')
        if action == 'preflight':
            return self.preflight(args['form'])
        if action == 'literature':
            root = _text(args.get('project_dir', str(self.default_project)), required=True)
            return {'rows': literature_choices(root, tenant_id=self.tenant_id)}
        if action == 'register_project':
            root = _text(args.get('project_dir', ''), required=True)
            return self._once(action, args, operation_id, lambda: {
                'project_id': mission.register_workspace_project(self.state_path, root, tenant_id=self.tenant_id)})
        if action == 'create':
            request, preview = self._prepare(args['form'])
            if args.get('preflight_hash') != preview['preflight_hash']:
                raise ValueError('The preflight identity changed; inspect and confirm the current input/configuration again')
            def create():
                pid = request['project_id'] or mission.register_workspace_project(
                    self.state_path, request['project_dir'], tenant_id=self.tenant_id)
                _, task = mission.submit_workspace_mission(
                    self.state_path, pid, raw_path=request['raw_path'], source_metadata=request['source_metadata'],
                    options=request['options'], budget=ResearchBudget(**request['budget']),
                    expected_manual_inputs=request.get('manual_input_hashes'),
                    advisor_mode=request['advisor_mode'], fixture_dir=request['fixture_dir'],
                    tenant_id=self.tenant_id, operation_id=operation_id)
                return {'project_id': pid, 'campaign_id': task.research_context['campaign_id'], 'task_id': task.task_id}
            return self._once(action, args, operation_id, create)
        pid, cid = _text(args.get('project_id', ''), required=True), _text(args.get('campaign_id', ''), required=True)
        current = mission.workspace_campaign(self.state_path, pid, cid, tenant_id=self.tenant_id)
        if action == 'read_fold':
            return evidence.read_fold(self.store, current, args)
        candidate = args.get('candidate_id', '')
        if action in {'refit', 'continue', 'preview_continue', 'download_model'} and candidate not in current['projection']['candidate_details']:
            raise ValueError('Select an actual accepted candidate from this campaign')
        if action in {'refit', 'download_model'} and 'delivery_scope' in args:
            if args['delivery_scope'] not in {'recommended', 'other'}:
                raise ValueError('Unknown delivery scope')
            recommendation = (current['payload'].get('diagnostic_research') or {}).get('recommendation') or {}
            recommended = (recommendation.get('selected_recommendation') or {}).get('candidate_id')
            if args['delivery_scope'] == 'recommended' and candidate != recommended:
                raise ValueError('Frozen recommendation does not match requested delivery candidate')
        if action in {'continue', 'resume'} and current['request']['advisor_mode'] == 'live' and args.get('live_consent') is not True:
            raise PermissionError('Live continuation/resume requires explicit additional cost consent')
        evidence_live=(current['request']['advisor_mode']=='live' and
            current['request']['options'].get('research_protocol_id')=='evidence_research_v1')
        if action in {'continue','resume'} and evidence_live and args.get('evidence_send_consent') is not True:
            raise PermissionError('New history/parent evidence send scope needs current explicit consent')
        if action == 'preview_continue':
            return mission.preview_workspace_continuation(self.state_path, pid, cid, candidate, tenant_id=self.tenant_id)
        if action == 'download_model':
            rid = safe_id(args.get('refit_id', ''))
            return _download(mission.workspace_model_download(self.state_path, pid, cid, candidate, rid,
                             tenant_id=self.tenant_id), f'{candidate}-{rid}.zip')
        if action == 'export_research':
            _, path = mission.export_workspace_package(self.state_path, pid, cid, tenant_id=self.tenant_id)
            return _download(evidence.annotated_download(self.store, current, Path(path).read_bytes()),
                             cid + '.research-package.zip')
        def mutate():
            if action == 'refit':
                root = mission.refit_workspace_model(self.state_path, pid, cid, candidate, tenant_id=self.tenant_id)
                meta = json.loads((root/'bundle.json').read_text(encoding='utf-8'))
                return {'refit_id': meta['bundle_id'], 'candidate_id': candidate}
            if action == 'continue':
                from finance_forecast_agent.research_state import evidence_send_manifest
                _, task = mission.continue_workspace_campaign(self.state_path, pid, cid, candidate,
                            tenant_id=self.tenant_id, operation_id=operation_id,
                            evidence_send_authorization=evidence_send_manifest() if evidence_live else None)
                return {'project_id': pid, 'campaign_id': task.research_context['campaign_id'], 'task_id': task.task_id}
            if action == 'resume':
                task = mission.resume_workspace_campaign(self.state_path, pid, cid, tenant_id=self.tenant_id)
                return {'task_id': task.task_id, 'status': task.status}
            if action == 'review':
                decision = args.get('decision')
                if decision not in {'approve', 'reject'}:
                    raise ValueError('Review decision must be approve or reject')
                reviewer = _text(args.get('reviewer', ''), required=True, maximum=200)
                mission.decide_workspace_review(self.state_path, pid, cid, decision=decision,
                                                reviewer=reviewer, tenant_id=self.tenant_id)
                return {'decision': decision, 'resume_required': True}
            task = mission.workspace_queue(self.state_path).cancel(current['task']['task_id'])
            return {'task_id': task.task_id, 'status': task.status}
        return self._once(action, args, operation_id, mutate)
