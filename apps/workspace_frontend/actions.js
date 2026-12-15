let confirmedContext=null;
function confirmation(action,title,body,{live=false,review=false}={}){confirmedContext={action, ...currentArgs()};openModal(title,body+(live?'<label class="check-field"><input id="operation-live" type="checkbox"><span>明确同意本次可能新增的真实提供者调用与资料发送，费用未知。</span></label>':'')+(review?'<div class="field"><label for="reviewer">审核人</label><input class="input" id="reviewer" autocomplete="off" required></div>':''),`${btn('close-modal','返回')}${btn('confirm-'+action,action==='refit'?'确认额外训练1次':'明确确认','check','primary',`data-live="${live}" data-review="${review}"`)}`)}
async function act(action,el){
 if(S.busy)return;
 if(S.uncertain && ['new','manual-open','submit','confirm-create','refit','continue','resume','cancel','review-approve','review-reject','register'].includes(action))
   throw new Error('上次提交的状态未知，请先核对运行队列及成果记录。');
 switch(action){
 case 'acknowledge':markPending(null);S.uncertain=false;render(true);return;
 case 'manual-open':{
   const c=curr(), fromTask=c&&S.view!=='new'&&isManual(c);
   const previous=fromTask?c.request:S.draft;
   const project=S.snapshot.projects.find(p=>p.project_id===(fromTask?c.link.project_id:previous.project_id));
   S.manual={project_id:'',project_dir:project?.root||previous.project_dir||S.snapshot.config.default_project,
    raw_path:previous.input_kind==='controlled'?'':previous.raw_path||'',source_metadata:previous.source_metadata||'',
    sessions:null,data_consent:false,preview:null,scope:S.scope};
   showManual(S.manual);return;
 }
 case 'manual-example':{
   const d=S.manual, sample=S.snapshot.config.window_example;
   if(!d||d.preview||!sample)return;
   Object.assign(d,sample,{project_id:'',data_consent:false});
   showManual(d);return;
 }
 case 'manual-preview':return submitManual(false);
 case 'manual-back':S.manual.preview=null;S.error='';showManual(S.manual);return;
 case 'trace-id':{
   S.traceId=el.dataset.id;S.traceOpen=true;S.fold=null;render(true);
   document.querySelector('[data-action="trace-id"][aria-pressed="true"]')?.focus({preventScroll:true});return;
 }
 case 'daily':{
   const args={...currentArgs(),candidate_id:el.dataset.id,fold_id:Number(el.dataset.fold)};
   const scope=S.scope;
   const result=await rpc('read_fold',args);
   const active=currentArgs();
   if(scope!==S.scope||args.campaign_id!==active.campaign_id||args.project_id!==active.project_id)return;
   if(result.available&&Object.keys(args).some(k=>result[k]!==args[k]))throw new Error('当前批次已变化，请重新查看。');
   document.querySelector('[data-action="daily"]')?.focus({preventScroll:true});
   openModal('第 '+(args.fold_id+1)+' 折 · 逐日证据',result.available?dailyBody(result):'<p>缺少成对预测或完整日期，仍可查看原折次汇总。</p>',btn('close-modal','返回结果'));
   document.querySelector('.modal').classList.add('daily-modal');return;
 }
 case 'day-order':{
   const table=el.closest('.daily-content').querySelector('tbody');
   const desc=el.dataset.order==='1';
   table.append(...[...table.rows].sort((a,b)=>(desc?Number(b.dataset.delta)-Number(a.dataset.delta):0)||a.dataset.index-b.dataset.index));
   for(const b of el.parentNode.children){b.setAttribute('aria-pressed',b===el);b.classList.toggle('active',b===el)}
   return;
 }
 case 'manual-fold':case 'manual-table':{
   if(el.closest('.u1-machine'))S.traceOpen=true;
   if(action==='manual-fold')S.fold=Number(el.dataset.fold);
   else S.asTable=el.dataset.table==='true';
   render(true);
   document.querySelector(action==='manual-fold'?'[data-action="manual-fold"][data-fold="'+S.fold+'"]':'[data-action="manual-table"][aria-pressed="true"]')?.focus({preventScroll:true});
   return;
 }
 case 'select-round':{
   S.round=el.dataset.round;S.drawer=null;S.focusTrial=null;render(true);
   document.querySelector('[data-action="select-round"][aria-pressed="true"]')?.focus({preventScroll:true});
   document.querySelector('.journey')?.scrollIntoView({block:'start'});
   return;
 }
 case 'lineage-node':S.lineageId=el.dataset.id;render(true);return;
 case 'go-trial':{
   S.round=el.dataset.round;S.focusTrial=el.dataset.id;changeView('research');
   const target=[...document.querySelectorAll('[data-trial]')].find(row=>row.dataset.trial===S.focusTrial)||document.querySelector('.journey');
   target?.scrollIntoView({block:'start'});target?.focus({preventScroll:true});return;
 }
 case 'compare-trial':{
   await rpc('select',{...currentArgs(),candidate_id:el.dataset.id});
   if(curr()?.selected_candidate_id!==el.dataset.id)throw new Error('未能打开所选候选。');
   S.filter='all';S.query='';changeView('experiments');S.drawer='candidate';render(true);focusDrawer();return;
 }
 case 'queue-filter':S.queueFilter=el.dataset.filter;render(true);return;
 case 'view':changeView(el.dataset.view);return;
 case 'new':S.preview=null;S.error='';changeView('new');return;
 case 'sidebar':S.sidebar=!S.sidebar;render(true);return;
 case 'close-drawer':S.drawer=null;render(true);restoreDrawerFocus();return;
 case 'drawer':S.drawer=el.dataset.drawer;S.drawerOrigin={drawer:S.drawer};render(true);focusDrawer();return;
 case 'close-modal':if(!S.busy)closeModal();return;
 case 'refresh':await rpc('refresh');return;
 case 'open-campaign':{
   const {project,campaign,target}=el.dataset;
   closeModal();S.error='';S.sidebar=false;S.drawer=null;
   await rpc('select',{project_id:project,campaign_id:campaign});
   if(curr()?.link.project_id!==project || curr()?.payload.campaign.campaign_id!==campaign)throw new Error('未取得匹配的批次，请刷新研究库。');
   S.view=target==='artifacts'?'artifacts':'research';
   render();schedulePoll();return;
 }
 case 'candidate':S.drawer=null;await rpc('select',{...currentArgs(),candidate_id:el.dataset.id});
   if(curr()?.selected_candidate_id!==el.dataset.id)throw new Error('未取得所选候选的记录。');
   S.drawer='candidate';S.drawerOrigin={id:el.dataset.id};render(true);focusDrawer();return;
 case 'expand':S.expanded[el.dataset.key]=!(S.expanded[el.dataset.key]??el.dataset.default==='true');render(true);return;
 case 'sort':S.sort=!S.sort;render(true);return;
 case 'baselines':S.baselines=!S.baselines;render(true);return;
 case 'filter':S.filter=el.dataset.filter;render(true);return;
 case 'lab':await rpc('navigate_legacy',{target:'lab'});return;
 case 'legacy':await rpc('navigate_legacy',{target:'legacy'});return;
 case 'search':S.libraryQuery='';changeView('projects');document.getElementById('project-search')?.focus();return;
 case 'batches':{const records=S.snapshot.campaigns.filter(x=>x.project_id===curr().link.project_id&&x.mission_id===curr().link.mission_id);openModal('同一研究的历史批次',`<div class="action-list">${records.map(c=>`<button data-action="open-campaign" data-project="${esc(c.project_id)}" data-campaign="${esc(c.campaign_id)}"><span>${esc(short(c.campaign_id))} · ${esc(modeLabel(c))}</span>${badge(c.status)}</button>`).join('')}</div>`);return}
 case 'settings':openModal('原工作区与安全边界',`${kv('状态数据库',S.snapshot.config.state_path)}${kv('当前租户',S.snapshot.config.tenant)}<p>路径由启动环境 FFA_WORKSPACE_STATE_DB 指定。已有研究必须使用原数据库，不复制空库冒充未暴露数据。</p><p>此界面复用现有本地队列、研究引擎和模型交付。请仅在可信本地环境运行，不作为公共多租户服务。</p>`);return;
 case 'register':openModal('打开已有本地项目',`<p>登记项目目录到启动环境指定的原状态库。不会读取其他数据库替换当前权威，也不会启动研究。</p><div class="field"><label for="register-root">项目目录</label><input class="input" id="register-root" value="${esc(S.snapshot.config.default_project)}"></div>`,`${btn('close-modal','取消')}${btn('confirm-register','确认打开','folder','primary')}`);return;
 case 'confirm-register':{const root=document.getElementById('register-root').value;const r=await rpc('register_project',{project_dir:root,confirmed:true});S.draft.project_id=r.project_id;S.draft.project_dir=root;closeModal();saveDraft();render(true);return}
 case 'draft-entry':S.draft.entry_mode=el.dataset.value;break;
 case 'draft-mode':S.draft.mode=el.dataset.value;S.draft.live_consent=false;S.draft.evidence_send_consent=false;break;
 case 'draft-preset':S.draft.preset=el.dataset.value;break;
 case 'wizard-back':S.draft.step=Math.max(1,S.draft.step-1);S.preview=null;S.error='';render();saveDraft();return;
 case 'wizard-step':{const target=Number(el.dataset.step);if(!Number.isInteger(target)||target<1||target>3)throw new Error('无效步骤');if(target<S.draft.step){S.draft.step=target;S.preview=null;S.error='';render();saveDraft();return}while(S.draft.step<target)await act('wizard-next',el);return;}
 case 'wizard-next':if(S.draft.step===1&&!S.draft.project_id&&!S.draft.project_dir.trim())throw new Error('请指定本地项目目录。');if(S.draft.step===2&&(!S.draft.raw_path.trim()||!S.draft.data_consent))throw new Error('请选择真实本机数据并明确确认来源和可用时点。');S.draft.step=Math.min(3,S.draft.step+1);S.error='';render();saveDraft();return;
 case 'load-literature':{const root=S.draft.literature_project||S.snapshot.projects.find(p=>p.project_id===S.draft.project_id)?.root||S.draft.project_dir;const r=await rpc('literature',{project_dir:root});S.literature=r.rows;render(true);return}
 case 'preflight':S.error='';S.preview=await rpc('preflight',{form:formPayload()});render(true);return;
 case 'submit':{if(!S.preview)throw new Error('请先预检当前配置。');const form=formPayload();const p=S.preview;confirmation('create','开始新的研究批次',`<p>此操作将提交到真实本地队列。模式：<strong>${esc(MODE_NAMES[form.mode])}</strong>。</p>${kv('数据',form.raw_path)}${kv('有效行数',p.dataset.row_count)}${kv('训练上限',p.budget.max_fit_calls)}${kv('HTTP 上限',p.budget.max_http_requests)}${kv('货币费用','未知；不是免费运行保证')}<div class="callout">开始后按冻结合同执行；页面浏览和切换不改变任务。</div>`);return}
 case 'confirm-create':{if(S.manual)return submitManual(true);await rpc('create',{form:formPayload(),preflight_hash:S.preview.preflight_hash,confirmed:true});closeModal();S.preview=null;S.view='research';S.drawer=null;render();schedulePoll();return}
 case 'refit':{
 const c=curr(),scope=el.dataset.scope,r=deliveryTarget(c,scope,el.dataset.candidate);
 if(!['recommended','other'].includes(scope)||!r||!c.delivery?.by_candidate?.[r.id]?.eligible)throw new Error('请明确选择具备交付资格的模型。');
 if(c.delivery.by_candidate[r.id].refits?.length)throw new Error('此对象已有登记模型包，请先下载或检查记录，不重复训练。');
 const policy=r.candidate?.training_policy;
 const windowText=policy?.mode==='rolling'?`最近 ${policy.sessions} 个成熟且合格的监督行`:policy?.mode==='expanding'?'扩展窗口：截至训练时点的全部成熟且合格监督行':'旧合同：全部开发训练行（以原交付政策为准）';
 confirmation('refit',`训练 ${short(r.id)} 并生成模型包（额外1次）`,`<p><strong>将新增1次本地训练（refit），在研究预算之外单独记录。</strong>不是下载已有模型，也不是最后一折模型。不调用 LLM，不产生新的样本外或独立确认成绩。</p>${kv('即将训练',referenceLabel(r.id,c))}${kv('完整候选ID',r.id)}${kv('是否为最终推荐',r.id===c.delivery.recommendation_id?'是':'非最终推荐')}${kv('冻结推荐',referenceLabel(c.delivery.recommendation_id,c))}${kv('数据快照范围（不是最终拟合范围）',`${c.payload.campaign.dataset?.start_date||'未知'} → ${c.payload.campaign.dataset?.end_date||'未知'}`)}${kv('快照监督样本总数（不是选中训练行数）',c.payload.campaign.dataset?.row_count??'未知')}${kv('最终候选训练窗口',windowText)}<p>同一许可快照，按显式 training_asof 选择成熟合格行后应用上述窗口；不足时拒绝，不缩短窗口。实际训练时点、选中行数及范围以执行回执和模型包为准。关闭确认框不训练；提交后已经发生的计算不能免费撤回。</p>${kv('额外训练','1 次 refit')}${kv('费用','独立记录，金额未知')}`);
 confirmedContext={...confirmedContext,candidate_id:r.id,delivery_scope:scope};return;}
 case 'confirm-refit':{const target=confirmedContext?.candidate_id;await rpc('refit',{...confirmedContext,confirmed:true});closeModal();toast(`已完成 ${short(target)} 的额外1次训练与可信登记；不是重新评价。`);return;}
 case 'download-model':{const scope=el.dataset.scope,target=deliveryTarget(curr(),scope,el.dataset.candidate);if(!target||!['recommended','other'].includes(scope))throw new Error('缺少明确交付对象');const r=await rpc('download_model',{...currentArgs(),candidate_id:target.id,delivery_scope:scope,refit_id:el.dataset.refit});download(r.download);return}
 case 'export':confirmation('export','导出本批研究包',kv('当前批次',currentArgs().campaign_id)+'<p>导出实际已记录的研究过程与证据。文献权限受限时，原后端会省略不允许再分发的内容；不会因为导出而调用模型或训练。</p>');return;
 case 'confirm-export':{if(confirmedContext?.campaign_id!==currentArgs().campaign_id || confirmedContext?.project_id!==currentArgs().project_id)throw new Error('研究批次已切换，请重新确认导出。');const r=await rpc('export_research',{...confirmedContext,confirmed:true});closeModal();download(r.download);return}
 case 'continue':{const r=await rpc('preview_continue',currentArgs());confirmation('continue','从当前候选开始新批次',`<p>不是恢复旧任务。父研究与历史费用保留，新训练独立计入。</p>${kv('父候选',r.parent.candidate_id)}${kv('数据',r.dataset.semantic_fingerprint)}${kv('方式',MODE_NAMES[r.advisor_mode])}${kv('原批次训练',r.prior_fit_calls)}<details class="event-details"><summary>继承范围</summary>${jsonView(r.inherited_options)}</details>${jsonView(r.new_budget)}${evidenceOperationConsent()}`,{live:r.advisor_mode==='live'});return}
 case 'confirm-continue':{const live=el.dataset.live==='true';if(live&&!document.getElementById('operation-live')?.checked)throw new Error('请明确确认新增真实调用费用与资料发送。');await rpc('continue',{...confirmedContext,confirmed:true,live_consent:live,evidence_send_consent:document.getElementById('operation-evidence')?.checked===true});closeModal();S.view='research';S.drawer=null;render();schedulePoll();return}
 case 'resume':confirmation('resume','检查原合同并恢复',`<p>保留原计划、已接受实验和历史费用。源码或资料变化、记录缺失、未知响应等仍由原恢复保护拒绝，不自动当成免费重试。</p>${kv('当前状态',curr().task.status)}${evidenceOperationConsent()}`,{live:curr().request.advisor_mode==='live'});return;
 case 'confirm-resume':{const live=el.dataset.live==='true';if(live&&!document.getElementById('operation-live')?.checked)throw new Error('请明确确认可能新增的真实调用。');await rpc('resume',{...confirmedContext,confirmed:true,live_consent:live,evidence_send_consent:document.getElementById('operation-evidence')?.checked===true});closeModal();return}
 case 'cancel':confirmation('cancel','取消当前研究','<p>将调用原队列的取消操作，阻止后续接受结果并结束受管理进程。已发生训练和请求不会清零。</p>');return;
 case 'confirm-cancel':await rpc('cancel',{...confirmedContext,confirmed:true});closeModal();return;
 case 'review-approve':case 'review-reject':confirmation(action==='review-approve'?'review-approve':'review-reject',action==='review-approve'?'批准研究继续请求':'拒绝研究继续请求',`<p>审核已记录的请求，不自动修改模型或预算。决定登记后，需另行明确恢复执行。</p>${jsonView(curr().review?.hypothesis||curr().review)}`,{review:true});return;
 case 'confirm-review-approve':case 'confirm-review-reject':{const reviewer=document.getElementById('reviewer').value;if(!reviewer.trim())throw new Error('请填写审核人。');await rpc('review',{...confirmedContext,decision:action==='confirm-review-approve'?'approve':'reject',reviewer,confirmed:true});closeModal();return}
 default:return;
 }
 S.preview=null;S.error='';render(true);saveDraft();
}
document.addEventListener('click',event=>{const el=event.target.closest('[data-action]');if(!el||el.disabled||S.busy||S.modal&&!el.closest('.modal'))return;event.preventDefault();Promise.resolve(act(el.dataset.action,el)).catch(showError)});
document.addEventListener('input',event=>{
 const el=event.target;
 if(el.dataset.manual){updateManualField(el);return}
 if(el.id==='project-search'){S.libraryQuery=el.value;render(true);return}
 if(el.id==='candidate-search'){S.query=el.value;render(true);return}
 if(el.dataset.draft){if(el.tagName==='SELECT')return;const key=el.dataset.draft;S.draft[key]=el.type==='checkbox'?el.checked:el.type==='number'?Number(el.value):el.value;S.preview=null;S.error='';if(key==='ext_name'){S.draft.groups=S.draft.groups.filter(g=>g!=='external_numeric');if(el.value)S.draft.groups.push('external_numeric')}saveDraft();if(['ext_name','input_kind','project_id','advanced_contract','provenance_type','change_scope'].includes(key)||el.type==='checkbox')render(true)}
});
document.addEventListener('change',event=>{
 const el=event.target;
 // Text/number values are already saved on input. Repainting on blur would
 // remove the next button between mousedown and click and swallow that action.
 if(el.dataset.draft){if(el.tagName!=='SELECT')return;const key=el.dataset.draft;S.draft[key]=el.value;S.preview=null;
 if(key==='change_scope'&&el.value==='feature_window_model'){S.draft.family='ridge_regression';S.draft.params=JSON.stringify({alpha:1});toast('已选择固定注册三工具范围，起点重置为Ridge alpha=1；RF需使用登记配置，原范围配置仍可另建研究。')}
 if(key==='change_scope'&&['price_features','feature_window','feature_window_model'].includes(el.value)){S.draft.groups=['base_lags','momentum','volatility'];S.draft.starting_groups=['base_lags'];S.draft.input_kind='yahoo';S.draft.max_rounds=2;S.draft.max_new_candidates_per_round=2;S.draft.max_fit_calls=32;if(['feature_window','feature_window_model'].includes(el.value))S.draft.diagnostic_mode='on';toast('已切换价格专用范围：固定价格组、Yahoo输入、本Campaign总计费训练上限32，含对照/起点/候选及失败预留；请重新核对。')}
 if(['research_protocol_id','change_scope'].includes(key))S.draft.evidence_send_consent=false;
 if(key==='feature_arm'&&el.value==='one_shot')S.draft.max_rounds=1;
 if(key==='family')S.draft.params=S.draft.family==='ridge_regression'?' {"alpha":1}':S.draft.family==='random_forest_regressor'?' {"n_estimators":80,"max_depth":4,"min_samples_leaf":5}':' {"n_estimators":80,"learning_rate":0.03,"max_depth":2}';
 if(key==='project_id'){rpc('select',{project_id:el.value}).catch(showError)}
 render(true);saveDraft();return}
 if(el.dataset.feature){const key=el.dataset.feature;S.draft[key]=el.checked?[...new Set([...S.draft[key],el.value])]:S.draft[key].filter(v=>v!==el.value);S.preview=null;saveDraft();return}
 if(el.dataset.literature){const id=el.dataset.literature;if(el.checked&&S.draft.literature_ids.length>=3){el.checked=false;toast('最多选择 3 条审核资料');return}S.draft.literature_ids=el.checked?[...new Set([...S.draft.literature_ids,id])]:S.draft.literature_ids.filter(v=>v!==id);S.preview=null;saveDraft();return}
 if(el.id==='known-input'&&el.value!==''){const request=S.snapshot.input_choices[Number(el.value)];S.draft.raw_path=request.raw_path;S.draft.source_metadata=request.source_metadata||'';if(request.options?.input_contract){S.draft.input_kind='controlled';S.draft.advanced_contract=true;S.draft.contract_json=JSON.stringify(request.options.input_contract,null,2);S.draft.groups=request.options.allowed_feature_groups||['base_lags','momentum']}else{S.draft.input_kind='yahoo'}S.draft.data_consent=false;S.draft.mode='deterministic';S.draft.live_consent=false;S.preview=null;render(true);saveDraft()}
});
document.addEventListener('keydown',event=>{
 if(event.key==='Escape'){
  if(S.busy)return;
  if(S.modal)closeModal();
  else if(S.drawer){S.drawer=null;render(true);restoreDrawerFocus()}
  else{S.sidebar=false;render(true)}
  return;
 }
 if(event.key==='Tab'&&S.modal){const list=[...document.querySelectorAll('.modal button:not(:disabled),.modal input:not(:disabled),.modal summary,.modal a,.modal select,.modal textarea')];const first=list[0],last=list.at(-1);if(event.shiftKey&&document.activeElement===first){event.preventDefault();last?.focus()}else if(!event.shiftKey&&document.activeElement===last){event.preventDefault();first?.focus()}}
 if(['INPUT','TEXTAREA','SELECT'].includes(event.target.tagName)||S.modal||S.busy)return;
 if((event.ctrlKey||event.metaKey)&&event.key.toLowerCase()==='k'){event.preventDefault();S.libraryQuery='';changeView('projects');document.getElementById('project-search')?.focus()}
 else if(!event.ctrlKey&&!event.metaKey&&event.key.toLowerCase()==='n'){event.preventDefault();if(!S.uncertain)changeView('new')}
 if(event.key==='Enter'&&event.target.matches('[data-action][role="button"],tr[data-action]'))event.target.click();
});
function updateManualField(el){
 const d=S.manual,key=el.dataset.manual;if(!d||d.preview||S.busy)return;
 if(key==='sessions')d.sessions=['504','756'].includes(el.value)?Number(el.value):null;
 else if(key==='data_consent')d.data_consent=el.checked;
 else if(['project_dir','raw_path','source_metadata'].includes(key)){
   d[key]=el.value;d.data_consent=false;document.getElementById('manual-data_consent').checked=false;
 }
 document.getElementById('manual-error').hidden=true;validateManual();
}
async function submitManual(confirm){
 const d=S.manual;
 if(!d||S.uncertain||S.busy||Boolean(d.preview)!==confirm||d.scope!==S.scope)return;
 const form=formPayload(d),body=document.querySelector('.manual-modal');
 if(!body)return;
 body.setAttribute('aria-busy','true');
 body.querySelectorAll('input,button').forEach(el=>el.disabled=true);
 S.error='';
 try{
   if(confirm){
     if(JSON.stringify(form)!==d.identity)throw new Error('输入已变化，请重新预检。');
     const result=await rpc('create',{form,preflight_hash:d.preview.preflight_hash,confirmed:true});
     if(d!==S.manual)return;
     closeModal();S.preview=null;
     if(!result.campaign_id||curr()?.payload.campaign.campaign_id!==result.campaign_id){
       S.view='queue';S.error='已提交，但未能打开匹配批次。请在运行队列核对，勿重复提交。';
     }else S.view='research';
     render();schedulePoll();return;
   }
   const p=await rpc('preflight',{form});
   if(d!==S.manual||d.scope!==S.scope||!body.isConnected||JSON.stringify(form)!==JSON.stringify(formPayload(d)))return;
   if(!p.preflight_hash||p.manual_preview?.source!=='manual_window_v1'||p.manual_preview.sessions!==d.sessions||!Array.isArray(p.manual_preview.folds))
     throw new Error('预检返回的窗口或来源不匹配，不能提交。');
   d.preview=p;d.identity=JSON.stringify(form);showManual(d);
 }catch(error){
   if(d!==S.manual)return;
   d.preview=null;S.error='';showManual(d,String(error.message||error));
   document.getElementById('manual-error')?.scrollIntoView({block:'nearest'});
 }
}
function focusDrawer(){document.querySelector('.drawer [data-action="close-drawer"]')?.focus({preventScroll:true})}
function restoreDrawerFocus(){
 const origin=S.drawerOrigin;
 if(!origin)return;
 [...document.querySelectorAll('[data-action]')].find(x=>origin.drawer?x.dataset.drawer===origin.drawer:x.dataset.id===origin.id)?.focus({preventScroll:true});
 S.drawerOrigin=null;
}
post('streamlit:componentReady',{apiVersion:1});setHeight();
