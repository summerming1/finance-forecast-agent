// Display-only projections of saved facts: never re-plan or re-evaluate models.
function maeChange(value){return !Number.isFinite(value)?'不可比 / 未知':value===0?'MAE不变':`MAE${value>0?'降低':'升高'}${fmt(Math.abs(value)*100,3)}%`;}
function trialStatus(value){return ({meets_predeclared_observation:'符合事前观察规则',does_not_meet:'不符合事前观察规则',insufficient_evidence:'证据不足，不能判定',development_screen_passed:'通过开发筛选',development_screen_not_passed:'未通过开发筛选',completed:'已完成',improved:'通过开发筛选',not_improved:'未通过开发筛选',select_research_candidate:'推荐研究候选',retain_start:'保留研究起点',unresolved:'尚不能确定推荐',passed_frozen_primary_screen:'通过冻结主筛选',research_candidate_did_not_qualify_to_replace_start:'研究候选未达到替换起点的条件',max_rounds_reached:'达到预设规划轮数；不表示已穷尽研究可能',advisor_stop:'建议停止，详见原始停止理由',fit_budget_exhausted:'训练预算耗尽',advisor_budget_exhausted:'规划预算耗尽',no_new_executable_hypothesis:'没有新的可执行实验',review_rejected:'审核未获批准',round_failed_no_completed_candidate:'本轮失败，没有完成候选'})[value]||value||'未记录';}
function referenceLabel(id,c=curr()){
 const r=c?.candidates?.find(x=>x.id===id);if(!r)return id||'未知';
 const role=r.role==='fixed_control'?'固定对照':r.role==='user_start'?'用户提供配置':'研究候选';
 return `${short(id)} · ${role} · ${name(r)}（${configText(r)}）`;
}
function humanFormula(node){
 if(node?.arg?.op==='input'&&node.arg.name==='return_1'&&['rolling_mean','rolling_std'].includes(node.op))return `${node.window}日收益${node.op==='rolling_mean'?'均值':'标准差（波动率）'}`;
 return priceFormula(node);
}
function actualChange(candidate,parent){
 if(!candidate)return '没有已保存的训练配置（可能为停止/诊断动作）';
 if(!parent)return '父配置不可用；不推断改动。实际配置见详情。';
 const before=parent.feature_program?.features||[],after=candidate.feature_program?.features||[];
 const signature=x=>JSON.stringify(x);
 const windowLabel=p=>!p?'旧协议固定范围':p.mode==='expanding'?'扩展窗口':`最近 ${p.sessions} 个成熟合格训练行`;
 const added=after.filter(x=>!before.some(y=>signature(x)===signature(y)));
 const removed=before.filter(x=>!after.some(y=>signature(x)===signature(y)));
 let parts=[];try{parts=[...added.map(x=>'新增 '+humanFormula(x.expression)),...removed.map(x=>'移除 '+humanFormula(x.expression))]}catch(_){parts=['公式无法可靠展示，请查看原始配置差异'];}
 if(signature(candidate.training_policy)!==signature(parent.training_policy))parts.push(`训练窗口：${windowLabel(parent.training_policy)} → ${windowLabel(candidate.training_policy)}`);
 else if(candidate.training_policy)parts.push('训练窗口保持 '+windowLabel(candidate.training_policy));
 const same=['model_family','model_params','feature_groups'].every(k=>signature(candidate[k])===signature(parent[k]));
 parts.push(same?'模型、参数、内置特征组保持不变':'模型、参数或内置特征组有变化：请核对实际配置差异');
 if(!added.length&&!removed.length)parts.unshift('没有新增或移除价格公式');
 return parts.join('；');
}
function foldLabel(id){return Number.isInteger(id)?'第 '+(id+1)+' 折':String(id??'原固定范围')}
function maeHelp(c=curr()){
 const r=c?.candidates?.find(x=>x.id===c.payload?.research_start_candidate_id)||c?.candidates?.find(x=>x.status==='completed');
 const folds=r?.fold_metrics||[],known=folds.length&&folds.every(x=>Number.isInteger(x.test_count));
 const count=known?folds.reduce((n,f)=>n+f.test_count,0):'未知';
 return `<details class="event-details" data-testid="mae-help"><summary>MAE怎么算？相对谁改善？</summary><p>逐日绝对误差 = |预测下一交易日收益率 − 实际收益率|；MAE = 全部评价目标的绝对误差之和 ÷ 目标数。预测+0.2%、实际−0.3%，误差是0.5个百分点，即0.005。</p><p>可用监督样本 ${esc(c?.payload?.campaign?.dataset?.row_count??'未知')} 行，不是全部用于评价；保存的评价目标 ${count} 行，${folds.length} 个窗口。各窗口使用此前训练数据；这不是独立确认。</p><p>相对变化 =（参照MAE − 当前MAE）÷ 参照MAE。不同参照的分母不同。冻结主门槛 ${esc(c?.payload?.evaluation_policy?.min_relative_mae_improvement==null?'见原合同':fmt(c.payload.evaluation_policy.min_relative_mae_improvement*100,3)+'%')}；不是盈利或显著性门槛。局部观察、主筛选与最终推荐分别判断。</p>${(c?.evaluation_windows||[]).map(f=>kv(foldLabel(f.fold_id),`${f.start} → ${f.end} · ${f.count} 个目标`)).join('')}</details>`;
}
function diagnosticOperationView(actual,query,c){
 const q=actual?.query||query||{},ids=actual?.object_ids||q.object_ids||[];
 const paired=actual?actual.mode==='paired':ids.length===2&&['DQ-02','DQ-04','DQ-05'].includes(q.kind);
 const reference=actual?actual.reference:paired?ids[1]:null;
 const variables=actual?.factor||q.factor||(actual?.variable_pairs||q.variable_pairs||[]).map(p=>p.join(' ↔ ')).join('；')||'未指定变量；读取已接受执行/预测回执';
 const note=actual?.object_note||(paired?'双对象配对；对象减参照为正表示误差较大；以冻结共同范围/掩码为准。':ids.length===1?'单对象描述，无配对参照；不能据此编造相对误差或改善。':ids.length===2?'各对象分别描述；第二对象不是损失参照，不提供两对象相对误差。':'旧记录未记录完整工具对象；不从建议文字或control字段补造。');
 return `<section data-testid="actual-diagnostic-query">${kv('实际工具',actual?.kind||q.kind||'未记录')}${kv('实际对象（按工具顺序）',ids.map(id=>referenceLabel(id,c)).join(' → ')||'未记录')}${kv('实际对象',referenceLabel(actual?.subject??ids[0],c))}${kv('实际参照',reference?referenceLabel(reference,c):'无配对参照')}${kv('实际范围',actual?.scope||q.scope||'未记录')}${kv('指定变量',variables)}${kv('返回量说明',actual?.returns_label||'旧记录未保存可读返回量，见完整冻结查询')}<p>${esc(note)}</p><p>${esc(actual?.semantic_note||'原问题/预期与实际工具并列；未自动核验语义一致性，不改写原记录。')}</p><p>${esc(actual?.adoption_note||'局部诊断、总体采用、机制判断与额外子组问题分开；不改变冻结推荐。')}</p></section>`;
}
function trialExperiment(item,batch,c){
 const candidate=item.candidate,id=candidate?.candidate_id,h=item.hypothesis||{},design=h.research_design||{};
 if(!candidate&&h.action_type==='diagnose'&&h.evidence_request?.query){
  const r=h.evidence_request,q=r.query,d=item.diagnostic_result||{};
  const review=(c.round_reviews||[]).find(x=>x.round_index===batch.round_index);
  const position=(batch.items||[]).indexOf(item);
  const projected=(position>=0?review?.experiments?.[position]:review?.experiments?.find(x=>x.candidate_id===h.hypothesis_id))?.diagnostic_operation;
  const labels={pearson:'Pearson相关',spearman:'Spearman相关',valid_n:'有限配对数',excluded_n:'排除数',mae:'已存预测MAE',n_tail:'尾部目标数',n_other:'非尾部目标数',tail_mae:'尾部MAE',other_mae:'非尾部MAE',tail_loss_delta:'配对尾部损失差'};
  return `<section class="drawer-section" data-testid="diagnostic-operation">${diagnosticOperationView(projected,q,c)}${kv('取证问题（原记录）',r.question)}${kv('取证预期（原记录）',r.expected||'未记录')}${kv('建议说明（原记录）',h.statement||'未记录')}${kv('执行状态',d.status==='unavailable'?'不可得：'+(d.reason==='no_saved_train_predictions'?'未保存训练集预测':d.reason||'来源不足'):item.status)}<p>仅定向取证，不生成候选或新的模型MAE，不改变冻结推荐。新增fit=0 / HTTP=0；计算成本独立记录。</p>${kv('查询计算墙钟秒',d.compute_wall_seconds??'未知')}${(d.results||[]).map(x=>`<p>${esc(foldLabel(x.fold_id))} · ${x.values?.low_support?'证据薄弱提醒；不是科学支持':''}</p>${Object.entries(x.values||{}).filter(([k])=>k in labels).map(([k,v])=>kv(labels[k],v??'不可估/未知')).join('')}`).join('')}<details><summary>完整请求、实际读取回执与原始诊断</summary>${jsonView({request:r,result:d})}</details></section>`;
 }
 const parent=c.candidates.find(x=>x.id===candidate?.parent_candidate_id);
 const controlId=design.control_candidate_id||h.control_candidate_id;
 const comparison=c.candidate_comparisons?.[id]?.comparisons?.find(x=>x.reference_candidate_id===controlId);
 const followers=(c.payload.rounds||[]).filter(x=>x.round_index>batch.round_index).flatMap(x=>x.items||[]).filter(x=>x.candidate?.parent_candidate_id===id);
const reason=design.decision?.visible_basis?.description||h.mechanism||'';
 const generic=!reason||/Visible diagnosis if supplied|past returns may contain useful information/i.test(reason);
 const evidence=generic?'记录的理由较笼统，未说明为何选择该窗口；不补充推断。':reason;
 return `<div class="drawer-section" data-testid="trial-experiment">${kv('从谁开始',referenceLabel(candidate?.parent_candidate_id,c))}${kv('实际改动',actualChange(candidate,parent?.candidate))}${kv('为什么尝试（已记录）',evidence)}${kv('本实验MAE',fmt(item.result?.metrics?.mae,8))}${kv('比较对象',referenceLabel(controlId,c))}${kv('比较结果',comparison?.comparable?maeChange(comparison.relative_mae_improvement):'不可比 / 未知')}${kv('后续实验',followers.length?followers.map(x=>referenceLabel(x.candidate.candidate_id,c)).join('；'):'未记录以它为父候选的后续实验；不推断原因')}<details><summary>观察判定与原始依据</summary>${kv('局部观察',trialStatus(item.observation?.observation_status))}<p>是否符合实验前约定的预期，不等于最终推荐。</p>${kv('开发筛选',trialStatus(item.result?.research_verdict||item.status))}<p>是否达到冻结开发门槛；不是独立确认或盈利证明。</p><p>${isManual(c)?'用户选择窗口，系统套用已登记检验模板。':c.request?.advisor_mode==='deterministic'?'有限规则建议，不是LLM研究判断。':'仅展示保存依据，不补写缺失理由。'}</p>${jsonView({recorded_basis:reason,statement:h.statement,decision:design.decision,feedback:item.feedback})}</details></div>`;
}
function roundReviewView(review,original){
 if(!review)return '<p>旧记录缺少可读投影；不补造研究理由。</p><details><summary>原始技术审计 JSON</summary>'+jsonView(original)+'</details>';
 return `<section data-testid="round-review"><p>${esc(review.policy_note)}</p><h4>上一轮实际结果</h4>${review.prior_results.map(r=>`<p>${esc(short(r.candidate_id))}，相对 ${esc(short(r.control))}：${esc(r.comparison)}；MAE ${fmt(r.mae,8)}。</p>`).join('')}<h4>本轮从哪里继续</h4>${review.experiments.map(r=>`<p>从 ${esc(short(r.control))} 开始：${esc(r.change)}。</p>`).join('')}<p>${esc(review.limitation)}</p><p>以上是保存事实的中文整理，不是新生成的事前理由。原建议的语义解释不覆盖确定性数值或推荐。</p><details><summary>原始技术审计 JSON / 原记录理由</summary>${jsonView(original)}</details></section>`;
}
function evidenceMainlineView(){
 const v=curr()?.summary?.evidence_mainline;if(!v)return '';
 const refs=x=>(x||[]).map(r=>Array.isArray(r)?`${r[0]} v${r[1]}`:r).join('；')||'未记录';
 return `<section data-testid="evidence-mainline" class="drawer-section"><h2>问题、假设与证据主线</h2><p>${esc(v.limitation)}</p>${v.reference_policy?'<p>本臂为冻结参考策略；不补造认识更新。</p>':''}${kv('待处理证据×假设版本',v.pending_count)}${kv('待分配证据',v.unassigned_count)}${v.questions.map(q=>`<h3>问题 ${esc(q.id)} · ${esc(q.status_label)}</h3><p>${esc(q.goal)}</p>${kv('范围',q.scope)}${kv('依据',refs(q.basis_refs))}`).join('')}${v.hypotheses.map(h=>`<article data-testid="evidence-hypothesis"><h3>${esc(h.id)} v${h.version} · ${esc(h.status_label)}</h3>${kv('主张（原记录）',h.claim)}${kv('适用条件',h.conditions)}${kv('竞争解释',h.alternatives)}${kv('支持引用',refs(h.support_refs))}${kv('反证引用',refs(h.counter_refs))}${kv('保留历史版本',h.history_versions.join('、'))}</article>`).join('')}${v.requests.map(r=>`<details data-testid="evidence-request"><summary>取证请求 ${esc(r.id)} · ${esc(r.status_label||r.status)}</summary>${kv('来源Campaign',r.owner_campaign_id||'未记录')}${diagnosticOperationView(r.diagnostic_operation,r.query,curr())}${kv('所缺信息',r.question)}${kv('预期',r.expected)}${kv('关联假设',refs(r.hypothesis_refs))}${kv('支持时',r.branches.supports)}${kv('削弱时',r.branches.weakens)}${kv('不足时',r.branches.insufficient)}${kv('下一步分支',r.branches.next_step)}${kv('依赖',refs(r.depends_on))}${kv('实际结果引用',r.result_ref||'未完成/无诊断结果')}<details><summary>冻结工具参数</summary>${jsonView(r.query)}</details></details>`).join('')}${v.updates.map(u=>`<details data-testid="evidence-update" open><summary>第 ${u.round_index} 轮已接受认识更新</summary>${kv('原选择理由',u.choice_reason)}${u.assessments.map(a=>`<p>${esc(a.hypothesis_id)} v${a.hypothesis_version} ← ${esc(a.evidence_id)}：${esc(a.assessment_label)}；${esc(a.disposition_label)}。</p>${kv('原判断',a.finding)}${kv('尚未解决',a.open_question)}`).join('')||'<p>初始化或安排更新；没有虚构上轮实验结果。</p>'}</details>`).join('')}<details data-testid="pending-evidence"><summary>末批及其它待处理关系（${v.pending_count}）</summary>${v.pending.map(r=>`<p>${esc(r[1])} v${r[2]} ← ${esc(r[0])}</p>`).join('')}<p>末批之后不追加隐藏总结；可在同Mission显式新建续接研究，预算另核对，历史成本不重置。</p></details><details><summary>事实来源与诊断数值</summary>${v.evidence.map(e=>`<h4>${esc(e.kind_label)} · ${esc(e.query_kind||'')}</h4>${kv('完整证据ID',e.id)}${kv('来源Campaign',e.owner_campaign_id)}${kv('关联假设',refs(e.hypothesis_refs))}${e.details.map(d=>`<p>${esc(foldLabel(d.fold_id))} · ${d.values?.low_support?'证据薄弱提醒；不是科学支持':''}</p>${Object.entries(d.values||{}).map(([k,val])=>kv(({n_tail:'尾部目标数',n_other:'非尾部目标数',tail_mae:'尾部MAE',other_mae:'非尾部MAE',tail_loss_delta:'尾部配对损失差',valid_n:'有限配对数',pearson:'Pearson相关',spearman:'Spearman相关',excluded_n:'排除数'})[k]||k,typeof val==='object'?JSON.stringify(val):val)).join('')}`).join('')}`).join('')}${kv('查询计算墙钟秒',v.query_compute_wall_seconds)}${kv('CPU秒（未知不等于0）',v.query_cpu_seconds)}${kv('完整历史入口',v.audit_source)}${kv('显示省略数量（未标记完成）',JSON.stringify(v.omitted))}</details></section>`;
}
function sidebar(){
 const projects=S.snapshot.projects;
 const groups=projects.map(p=>{
   const rows=S.snapshot.campaigns.filter(c=>c.project_id===p.project_id);
   const unique=rows.filter((c,i)=>rows.findIndex(x=>x.mission_id===c.mission_id)===i);
   const title=String(p.root).split(/[\\/]/).filter(Boolean).pop();
   return `<div class="project-group">${I('folder','small-icon')}${esc(title)}</div>${unique.map(c=>`<button class="task-item ${curr()?.link.project_id===c.project_id&&curr()?.link.mission_id===c.mission_id?'selected':''}" data-action="open-campaign" data-project="${esc(c.project_id)}" data-campaign="${esc(c.campaign_id)}"><span class="dot ${STATES[c.status]?.[1]||''}"></span><div class="grow"><div class="task-name">${esc(c.notes?c.notes.slice(0,45):'SPY 下一交易日收益研究')}</div><div class="task-note">${esc(statusName(c.status))} · ${esc(modeLabel(c))} · ${esc(short(c.campaign_id))}</div></div></button>`).join('')||'<div class="side-note">尚无研究批次</div>'}`;
 }).join('');
 return `<aside class="sidebar"><div class="brand"><div class="brand-mark">${I('branch')}</div><div class="brand-name">Research<span>WORKSPACE</span></div></div>${btn('new',`${I('plus')}新建研究<span class="kbd">N</span>`,'','new-button')}<button class="nav-item ${S.view==='projects'?'active':''}" data-action="view" data-view="projects">${I('grid')}研究库</button>${[['queue','运行队列','checkList'],['archive','成果库','stack']].map(([v,t,i])=>`<button class="nav-item ${S.view===v?'active':''}" data-action="view" data-view="${v}">${I(i)}${t}</button>`).join('')}<button class="nav-item" data-action="search">${I('search')}查找研究<span class="grow"></span><span class="kbd">⌘ K</span></button><div class="side-label">我的项目<span class="context-label">本地</span></div><div class="side-tasks">${groups||'<div class="side-note">使用原有状态库打开项目，或创建第一项研究。</div>'}</div><div class="side-bottom"><button class="nav-item" data-action="register">${I('folder')}打开已有项目</button><button class="nav-item ${S.view==='guide'?'active':''}" data-action="view" data-view="guide">${I('book')}使用指南</button><button class="nav-item" data-action="lab">${I('flask')}高级实验室${I('slant','small-icon')}</button><button class="nav-item" data-action="legacy">${I('panel')}旧版工作区</button><button class="workspace-label text-button" data-action="settings"><span class="local-square">${I('terminal','small-icon')}</span>本地工作区 · 原状态库</button></div></aside>`
}
function topbar(){return `<div class="topbar"><div class="row"><button class="icon-button mobile-nav-button" data-action="sidebar" aria-label="打开导航">${I('menu')}</button><div class="crumbs"><span>工作区</span><span class="slash">/</span><strong>${S.view==='projects'?'研究库':S.view==='queue'?'运行队列':S.view==='archive'?'成果库':S.view==='new'?'新建研究':S.view==='guide'?'使用指南':'SPY 日频研究'}</strong></div></div><div class="connection-label"><span class="dot teal"></span>已连接本地研究引擎<button class="icon-button" data-action="refresh" aria-label="刷新状态">${I('refresh')}</button></div></div>`}
function taskHeader(){const c=curr(),p=c.payload,ds=p.campaign.dataset||{},options=p.campaign.research_options||{};return `<header class="workspace-header"><div class="title-row"><div class="grow"><h1>SPY 次日收益预测</h1><p class="subtitle">${isManual(c)?`全部已成熟历史 → 最近 ${esc(manualOptions(c).sessions)} 个合格样本 · 仅限开发验证`:esc(c.request.options?.research_notes||'日频 · 预测下一交易日的复权收盘收益率')}</p></div>
 <div class="header-actions">${isManual(c)&&S.view==='research'?btn('export','导出报告','download','',p.execution_status==='completed'&&c.task.status==='completed'?'':'disabled title="请等待研究记录完成"')+btn('manual-open','新建实验','plus','primary'):
 btn('batches',`批次 ${esc(short(p.campaign.campaign_id))}${I('down','small-icon')}`,'branch','batch-button')}</div></div><div class="meta-row">${badge(p.execution_status||c.task.status)}<span class="badge ${isSynthetic(c)?'amber':'outline'}">${isSynthetic(c)?'合成示例 · 仅工程验证':esc(ds.exposure||'数据身份未记录')}</span><span class="meta-divider"></span><button class="meta-action" data-action="drawer" data-drawer="data">${I('data','small-icon')}SPY · ${esc(ds.row_count??'—')} 行</button><span class="row">${I(c.request.advisor_mode==='live'?'bolt':'terminal','small-icon')}${isManual(c)?'用户选择窗口':esc(MODE_NAMES[c.request.advisor_mode]||c.request.advisor_mode)}</span><button class="meta-action" data-action="drawer" data-drawer="cost">${I('cpu','small-icon')}${esc(p.fit_calls??'—')} 次训练预留</button></div><nav class="tabs" role="tablist" aria-label="研究视图">${[['research',isManual(c)?'实验结果':'研究历程'],['lineage','实验关系'],['experiments','实验对比'],['artifacts','成果交付']].map(([v,t])=>`<button class="tab ${S.view===v?'active':''}" role="tab" aria-selected="${S.view===v}" data-action="view" data-view="${v}">${I(({research:'stack',lineage:'branch',experiments:'activity',artifacts:'folder'})[v],'small-icon')}${t}${v==='experiments'?`<span class="count">${c.candidates.length}</span>`:''}</button>`).join('')}<div class="tab-right">${selected()&&(!isManual(c)||S.view==="experiments")?`<button class="selected-chip" data-action="drawer" data-drawer="candidate">正在查看 <strong>${esc(short(selected().id))} · ${esc(name(selected()))}</strong>${I('panel','small-icon')}</button>`:''}<button class="text-button" data-action="drawer" data-drawer="audit">${I('shield','small-icon')}审计</button></div></nav></header>`}
function timeline(){
 const c=curr(),p=c.payload,rounds=p.rounds||[],controls=c.candidates.filter(r=>r.role==='fixed_control');
 const tabs=[['all','全部记录',`${rounds.length} 轮`],['start','研究起点','配置与固定对照'],
   ...rounds.map(b=>[String(b.round_index),`第 ${b.round_index} 轮`,`${b.items.length} 项记录`]),['summary','研究结论','选择与停止原因']];
 const start=c.candidates.find(r=>r.id===p.research_start_candidate_id);
 const showAll=S.round==='all';
 const origin=`<section class="studio-card start-step" tabindex="-1" data-trial="${esc(start?.id)}">
   <h2>研究起点</h2><p>${esc(referenceLabel(start?.id,c))}</p>
   <div class="origin-facts">${kv('数据身份',isSynthetic(c)?'合成示例，仅工程验证':p.campaign.dataset?.exposure)}
    ${kv('起点 MAE',readMAE(start?.metrics?.mae))}</div>
   <details data-testid="fixed-controls" ${showAll?'':'open'}><summary>固定对照 · ${controls.length} 个结果</summary>
    ${controls.map(r=>kv(referenceLabel(r.id,c),readMAE(r.metrics?.mae))).join('')}</details>
   ${btn('drawer','核对数据','data','sm','data-drawer="data"')} ${btn('drawer','文献与依据','book','sm','data-drawer="literature"')}</section>`;
 const roundsHtml=rounds.filter(b=>showAll||String(b.round_index)===S.round).map(batch=>{
   const review=(c.round_reviews||[]).find(r=>r.round_index===batch.round_index);
   const next=rounds[rounds.indexOf(batch)+1];
   return `<section class="studio-card round-step" data-testid="round-panel">
    <div class="row spread"><h2>第 ${esc(batch.round_index)} 轮</h2><span class="small subtle">${esc(MODE_NAMES[c.request.advisor_mode]||'来源未记录')} · ${batch.items.length} 项记录</span></div>
    ${batch.research_update?`<details data-testid="research-update" data-round-id="${esc(batch.round_index)}"><summary>承接证据与本轮选择依据</summary>${roundReviewView(review,batch.research_update)}</details>`:
      review?.prior_results?.length?roundReviewView(review,null):'<p>本轮未保存更早的认识更新。</p>'}
    ${batch.items.length>1?'<p>同轮计划一起冻结，列表顺序不代表继承关系。</p>':''}
    ${batch.items.map(item=>{
      const h=item.hypothesis||{},id=item.candidate?.candidate_id;
      const available=id&&c.candidates.some(r=>r.id===id);
      return `<article class="trial-panel ${S.focusTrial&&S.focusTrial===id?'selected':''}" tabindex="-1" data-trial="${esc(id)}">
       <div class="row spread"><b>${id?`${esc(short(id))} · ${esc(MODEL_NAMES[item.candidate.model_family]||item.candidate.model_family)}`:h.action_type==='diagnose'?'定向取证':'控制动作'}</b>
       ${badge(item.status)}</div>
       <p>${esc(h.statement||'未记录事前提案')}</p>
       ${item.error_type?`<p class="live-error">${esc(item.error_type)} · ${esc(JSON.stringify(item.error_facts??'失败细节未记录'))}</p>`:''}
       ${trialExperiment(item,batch,c)}
       ${available?`<div class="trial-actions">${btn('candidate','查看依据','file','sm',`data-id="${esc(id)}"`)}
         ${btn('compare-trial','查看比较','arrow','sm',`data-id="${esc(id)}"`)}</div>`:''}
      </article>`;
    }).join('')||'<p>本轮没有已登记的实验。</p>'}
    <footer class="step-next">${next?btn('select-round',`进入第 ${esc(next.round_index)} 轮`,'arrow','sm',`data-round="${esc(next.round_index)}"`):
      `<b>后续</b> · ${esc(p.stop_reason?trialStatus(p.stop_reason):'尚无后续记录')}`}</footer>
    </section>`;
 }).join('');
 const outcome=`<section class="studio-card">${recommendationSummary(c)}
   ${kv('停止原因',trialStatus(p.stop_reason))}${kv('执行状态',p.execution_status)}${kv('终止状态',p.terminal_status??'未记录')}
   ${kv('研究结果',p.research_outcome)}${kv('待处理证据',c.summary.evidence_mainline?.pending_count??'未记录')}</section>`;
 return `<div class="journey"><nav class="round-index" aria-label="研究步骤"><span>研究步骤</span>
   ${tabs.map(([key,title,note])=>`<button data-action="select-round" data-round="${esc(key)}" aria-pressed="${S.round===key}">${I(key==='summary'?'checkList':key==='all'?'stack':'branch','small-icon')}<span>${esc(title)}<small>${esc(note)}</small></span></button>`).join('')}
   <div class="round-budget">拟合预留 / 上限<br><b>${p.fit_calls??'—'} / ${c.request.budget?.max_fit_calls??'—'}</b></div></nav>
   <div class="round-stream">${showAll||S.round==='start'?origin:''}${roundsHtml}${showAll||S.round==='summary'?outcome:''}</div></div>`;
}
function researchView(){const c=curr(),p=c.payload,complete=p.execution_status==='completed';const best=c.candidates.find(r=>r.id===p.best_candidate_id);const comparison=c.best_comparison;const ref=comparison?.comparisons?.find(r=>r.reference_candidate_id===p.best_baseline_candidate_id);const relative=ref?.comparable?ref.relative_mae_improvement:null;const running=['running','starting','queued','held'].includes(c.task.status);const title=complete?(p.research_outcome==='improved'?'候选通过了开发筛选。':p.research_outcome==='no_improvement'?'研究已完成，<br><span class="soft">尚未达到开发门槛。</span>':'本轮尚无完成的研究候选。'):running?'研究正在推进。':esc(statusName(p.execution_status||c.task.status));return `<div class="reading journey-reading"><div class="hero-line"><span class="hero-tick">${I(complete?'check':running?'activity':'info','small-icon')}</span>${complete?'本轮结论':'当前研究状态'}<span class="muted">/ 来自已保存记录</span></div><h2 class="hero-title">${title}</h2><p class="hero-description">${esc(c.summary.explanation)}<br><span class="small">预测下一交易日收益率，不是自动交易或未来收益承诺。</span></p>${running?`<div class="run-stats"><div class="run-stat"><small>完成研究候选 / 上限</small><strong>${c.summary.research_candidates_completed} <span>/ ${c.request.budget.max_rounds*c.request.budget.max_new_candidates_per_round}</span></strong></div><div class="run-stat"><small>训练预留 / 上限</small><strong>${p.fit_calls??0} <span>/ ${c.request.budget.max_fit_calls}</span></strong></div></div><p class="inline-guidance">候选上限不是必然完成量；状态自动读取，不触发新的研究。</p>`:''}${['waiting_provider','waiting_review','blocked','resumable'].includes(c.task.status)?`<div class="waiting-callout"><div>${I('warning')}</div><div><h3>${esc(statusName(c.task.status))}</h3><p>${esc(c.review?.status==='pending'?'需要明确审核人和批准/拒绝；不会自动继续。':c.task.blocker||p.provider_error?.error_category||'检查已记录信息后，使用对应操作。')}</p></div></div>`:''}${complete?machineEvidence(c):''}${timeline()}${evidenceMainlineView()}${maeHelp(c)}<details class="event-details" data-testid="diagnostic-fold"><summary>诊断依据与局部观察（详情）</summary>${diagnosticResearchView()}</details><details class="event-details"><summary>结果角色与选择审计</summary>${researchResultRoles(c)}${diagnosticRecommendation()}</details></div>`}
function experimentsView(){const c=curr(),refId=c.payload.best_baseline_candidate_id;let rows=c.candidates.filter(r=>(S.filter==='all'||r.role==='research_candidate')&&`${r.id} ${name(r)} ${configText(r)}`.toLowerCase().includes(S.query.toLowerCase()));if(!S.baselines)rows=rows.filter(r=>r.role!=='fixed_control'||r.id===refId||r.id===c.selected_candidate_id);if(S.sort)rows.sort((a,b)=>(a.metrics.mae??Infinity)-(b.metrics.mae??Infinity));return `<div class="view-wrap"><div class="row spread"><h2 class="view-title">实验对比</h2>${btn('view','返回'+(isManual(c)?'结果':'历程'),'arrowLeft','sm','data-view="research"')}</div><p class="view-description">单击候选查看实际修改与分折结果。切换只读，不触发训练。</p><div class="table-toolbar"><div class="segmented">${[['all','全部对象'],['research','研究候选']].map(([v,t])=>`<button class="segment ${S.filter===v?'active':''}" data-action="filter" data-filter="${v}">${t}</button>`).join('')}</div><label class="search-input">${I('search')}<input id="candidate-search" value="${esc(S.query)}" placeholder="搜索模型、配置或 ID" aria-label="搜索候选"></label></div><div class="table-scroll"><table class="data-table"><thead><tr><th></th><th>候选 / 模型</th><th><button class="sort-button" data-action="sort">MAE${I('sort','small-icon')}</button></th><th>角色</th><th>执行 / 开发筛选</th></tr></thead><tbody>${rows.map(r=>`<tr data-candidate="${esc(r.id)}" data-action="candidate" data-id="${esc(r.id)}" tabindex="0" class="${c.selected_candidate_id===r.id?'selected':''}" aria-label="选择候选 ${esc(r.id)}"><td><span class="radio"></span></td><td><div class="table-name"><span class="candidate-id">${esc(short(r.id))}</span>${esc(name(r))}</div><div class="table-config">${esc(configText(r))}</div></td><td class="mono">${fmt(r.metrics.mae)}</td><td>${r.role==='fixed_control'?'固定对照':r.role==='user_start'?'用户起点':'研究候选'}${r.is_user_start&&r.role!=='user_start'?' / 用户起点':''}${r.id===c.payload.best_candidate_id?' · 最佳观察':''}</td><td>${r.status!=='completed'?esc(statusName(r.status)):r.role==='research_candidate'?(r.research_verdict==='development_screen_passed'?'<span class="badge teal">开发筛选通过</span>':'<span class="badge outline">未达开发门槛</span>'):'已完成'}</td></tr>`).join('')}</tbody></table></div>${!rows.length?'<div class="table-empty">没有符合条件的已记录对象。</div>':''}<div class="table-help"><button class="text-button" data-action="baselines">${I(S.baselines?'up':'down','small-icon')}${S.baselines?'收起其他固定对照':'展开其他固定对照'}</button><span>当前选择：${esc(short(c.selected_candidate_id))}</span></div><div class="table-disclaimer">${I('info')}改善比例与同折差值在右侧明确参照，身份不匹配时显示不可比。</div></div>`}
function deliveryTarget(c,scope,id){
 const target=scope==='recommended'?c?.delivery?.recommendation_id:id;
 return c?.candidates?.find(x=>x.id===target)||null;
}
function recommendationSummary(c=curr()){
 const rec=c?.payload?.diagnostic_research?.recommendation,r=deliveryTarget(c,'recommended');
 if(!rec||!r)return '<section data-testid="recommendation-summary"><h3>尚无可核对的冻结推荐</h3><p>旧记录、未完成或无推荐时，不用最佳分数或当前浏览对象代替推荐。其他候选可显式查看交付资格。</p></section>';
 const parent=c.candidates.find(x=>x.id===r.candidate.parent_candidate_id);
 return `<section data-testid="recommendation-summary"><h3>最终推荐：${esc(referenceLabel(r.id,c))}</h3><p>${esc(r.id===c.payload.research_start_candidate_id?'保留本次研究起点；不是发现新模型。':actualChange(r.candidate,parent?.candidate))}</p>${kv('开发评价 MAE',fmt(r.metrics?.mae,8))}${kv('选择原因',trialStatus(rec.selection_reason))}${kv('相对本次研究起点 '+referenceLabel(c.payload.research_start_candidate_id,c),maeChange(rec.recommendation_gain_vs_start))}<p>仅开发证据，不是独立确认或盈利证明。${rec.execution_status!=='completed'?'执行未完成；保守回退不是研究成功。':''}</p></section>`;
}
function modelDelivery(c,r,scope){
 if(!r)return '';
 const info=c.delivery?.by_candidate?.[r.id],last=info?.refits?.at(-1);
 const label=scope==='recommended'?'推荐模型':'其他候选';
 const attrs=`data-candidate="${esc(r.id)}" data-scope="${scope}"`;
 return `<div class="artifact-row" data-testid="delivery-${scope}" data-delivery-candidate="${esc(r.id)}"><div class="artifact-icon">${I('cpu')}</div><div class="artifact-main"><h3>${scope==='recommended'?'推荐模型包':'其他候选模型包'} · ${esc(short(r.id))}</h3><p>${esc(referenceLabel(r.id,c))}</p><p>${scope==='other'&&r.id!==c.delivery.recommendation_id?'非最终推荐；仅在你确实需要此候选时生成。':''}${last?'该对象已有已登记包；下载会重新校验身份与可信登记，不训练。':'生成可推理模型需要额外1次本地训练，研究预算之外单独记录。'}</p></div><div class="artifact-side">${last?btn('download-model',`下载${label} ${short(r.id)}`,'download','primary',attrs+` data-refit="${esc(last.refit_id)}"`):btn('refit',`训练 ${short(r.id)} 并生成包`,'cpu','primary',attrs+(info?.eligible?'':' disabled'))}<span class="status">${last?'已有登记 · '+esc(short(last.refit_id)):info?.eligible?'需确认额外1次训练':'当前不具备模型交付资格'}</span></div></div>`;
}
function artifactsView(){
 const c=curr(),r=deliveryTarget(c,'recommended');
 if(isManual(c))return `<div class="studio-page"><section class="studio-card"><h2>导出本次研究报告</h2>
 <p>本批只生成研究包，含只读 REPORT.html 与允许分发的记录。不会重新拟合或调用外部模型。</p>
 ${kv('批次',c.payload.campaign.campaign_id)}${kv('窗口',manualOptions(c).sessions)}
 ${kv('正式选择',decisionText(c,manualComparison(c)))}
 ${btn('export','导出研究包','download','primary',c.payload.execution_status==='completed'&&c.task.status==='completed'?'':'disabled title="请等待研究完成"')}</section></div>`;
 return `<div class="view-wrap"><h2 class="view-title">带走推荐结果与研究依据。</h2><p class="view-description">查看候选不会改变这里的推荐交付对象。</p>${recommendationSummary(c)}<details class="event-details"><summary>查看选择依据与评价口径</summary>${diagnosticRecommendation()}${researchResultRoles(c)}${maeHelp(c)}</details><div class="artifact-row"><div class="artifact-icon">${I('file')}</div><div class="artifact-main"><h3>研究包</h3><p>包含可读实验报告及原始证据；解压后先打开 REPORT.html。不是可预测模型；受限资料按原权限导出。</p></div><div class="artifact-side">${btn('export','导出研究包','download')}<span class="status">不会训练或调用LLM</span></div></div>${modelDelivery(c,r,'recommended')}<details class="event-details" data-testid="other-delivery"><summary>其他候选模型包（非默认交付）</summary><p>下列按钮明确指定交付对象，不沿用实验页的浏览选择。</p>${c.candidates.filter(x=>x.id!==r?.id&&c.delivery?.by_candidate?.[x.id]?.eligible).map(x=>modelDelivery(c,x,'other')).join('')||'<p>没有其他可交付候选。</p>'}</details><details class="event-details"><summary>继续研究（新批次与新增预算）</summary><p>续接对象：${esc(referenceLabel(c.selected_candidate_id,c))}。这是当前浏览对象，不一定是推荐。提交前再次确认，不是免费恢复。</p>${btn('continue','查看续接配置','branch','',c.deliverable&&c.request.advisor_mode!=='replay'?'':'disabled')}</details><div class="security-line">${I('shield','small-icon')}下载不代表独立确认、生产部署或跨机器信任迁移。</div></div>`;
}
function drawer(){if(!S.drawer||!curr())return '';const c=curr(),r=selected(),p=c.payload;let title='',body='';
 if(S.drawer==='judgment'&&isManual(c)){title='判断依据';body=judgment(c)}else if(S.drawer==='candidate'&&r){title='候选审阅';const comps=c.comparison?.comparisons||[];body=`<div class="drawer-identifier"><span class="candidate-id">${esc(short(r.id))}</span><h2>${esc(name(r))}</h2></div><p class="drawer-subtitle">${esc(configText(r))}</p>${kv('完整候选 ID',r.id)}${priceCandidateDetail(r)}<div class="drawer-section"><h3>实际修改</h3>${r.config_diff?.changes?.length?r.config_diff.changes.map(d=>`<div class="diff-row"><span>${esc(d.path)}</span></div><div class="row small actual-diff"><span class="diff-old">${esc(JSON.stringify(d.old_value))}</span>${I('arrow','small-icon')}<span class="diff-new">${esc(JSON.stringify(d.new_value))}</span></div>`).join(''):'<p>固定起点或没有已记录的参数改动。</p>'}${kv('参数差异参照',r.candidate.parent_candidate_id||'无父候选')}</div>${selectedComparison(c,r)}<div class="drawer-section"><h3>实际结果与明确参照</h3><div class="drawer-score">${fmt(r.metrics.mae)}</div>${comps.map(v=>`<div class="kv"><span>相对 ${esc(referenceLabel(v.reference_candidate_id,c))}</span><span class="${v.comparable?'accent':'incomparable'}">${v.comparable&&typeof v.relative_mae_improvement==='number'?maeChange(v.relative_mae_improvement):'不可比 / 未知'}</span></div>`).join('')}<p>正值表示误差降低，不等于达到开发门槛。</p></div><div class="drawer-section"><h3>历史开发窗口</h3>${r.fold_metrics.map(f=>kv(foldLabel(f.fold_id),`MAE ${fmt(f.mae)} · ${f.test_count??'—'} 个目标`)).join('')}<p>不是四次独立确认。</p></div><div class="drawer-section"><h3>已记录的研究提案</h3><p>${esc(r.hypothesis?.statement||'未记录')}</p>${r.hypothesis?.mechanism?`<p>${esc(r.hypothesis.mechanism)}</p>`:''}<p class="muted">提案陈述不替代上方实际参数和指标。</p>${r.hypothesis?.literature_uses?.length?btn('drawer','查看关联文献','book','sm','data-drawer="literature"'):''}</div>${r.feedback?`<details class="event-details"><summary>确定性反馈</summary>${jsonView(r.feedback)}</details>`:''}`;
 }else if(S.drawer==='data'){title='数据与任务';const ds=p.campaign.dataset||{};body=`<h2 class="view-title">SPY · 日频</h2>${kv('有效行数',ds.row_count)}${kv('时间范围',`${ds.start_date||'未知'} → ${ds.end_date||'未知'}`)}${kv('来源',ds.source_name)}${kv('许可状态',ds.license_status)}${kv('曝光',ds.exposure)}${kv('原始文件',c.request.raw_path)}<div class="drawer-section"><h3>任务与核验</h3>${jsonView({task:p.campaign.task,input_verification:p.input_verification||p.campaign.research_options?.input_provenance||'没有额外输入核验记录'})}</div><details class="event-details"><summary>数据身份</summary>${jsonView(ds)}</details>`;
 }else if(S.drawer==='literature'){title='文献与实验依据';const papers=c.summary.literature||[];body=papers.length?papers.map(v=>`<div class="drawer-section"><h3>${esc(v.review_id)}</h3>${jsonView({author_fact:v.paper_fact,conditions:v.conditions,limitations:v.limitations,local_decisions:v.local_decisions,not_used_reason:v.not_used_reason})}</div>`).join(''):'<p class="drawer-subtitle">本批没有选用已审核文献。没有资料也能基础研究。</p>';
 }else if(S.drawer==='cost'){title='资源与费用';body=`<h2 class="view-title">成本分开记录</h2>${kv('本批训练预留',p.fit_calls)}${kv('已完成研究候选',c.summary.research_candidates_completed)}${kv('历史研究训练',c.summary.cost.prior_research_fit_calls)}${kv('本批显式 refit',c.summary.cost.current_explicit_refit_calls)}${p.resource_usage?.feature_planning?`<div class="drawer-section"><h3>价格特征规划账本</h3>${jsonView(p.resource_usage.feature_planning)}<p>逻辑规划、Advisor尝试、HTTP与fit不是同一计数；未知费用不计零。</p></div>`:''}${kv('货币费用','未知；不计为零')}<div class="drawer-section"><h3>本批资源上限</h3>${jsonView(c.request.budget)}</div><details class="event-details"><summary>账本用量</summary>${jsonView(c.summary.cost)}</details>`;
 }else{title='技术审计';body=`${kv('批次 ID',p.campaign.campaign_id)}${kv('执行状态',p.execution_status)}${kv('研究结论',p.research_outcome)}${kv('终止原因',p.stop_reason)}${kv('开发筛选通过',p.development_screen_passed??'旧记录未分列')}<div class="drawer-section"><h3>任务、协议与证据边界</h3>${jsonView({task:p.campaign.task,evaluation_policy:p.evaluation_policy||p.campaign.evaluation_policy,split:p.split_spec||p.campaign.split_spec,evidence_status:p.evidence_status,execution_contract_hash:p.execution_contract_hash})}</div><details class="event-details"><summary>最近 100 项事件摘要</summary>${jsonView(c.events)}</details>${p.error_facts?jsonView(p.error_facts):''}`}
 return `<button class="drawer-overlay-close" data-action="close-drawer" aria-label="关闭详情"></button><aside class="drawer"><div class="drawer-head"><span class="drawer-title">${I('panel','small-icon')}${title}</span><button class="icon-button" data-action="close-drawer" aria-label="关闭详情">${I('close')}</button></div><div class="drawer-content">${body}</div><div class="drawer-foot">只读审阅 · 不运行训练或新的模型调用</div></aside>`
}
function dock(){const c=curr();if(!c||isManual(c)&&(c.payload.execution_status==='completed'||!['running','starting','queued','held','waiting_provider','waiting_review','resumable'].includes(c.task.status)))return '';let controls='';const status=c.task.status;if(status==='waiting_review'&&c.review?.status==='pending'){controls=btn('review-approve','审核并批准','check','primary')+btn('review-reject','拒绝','close','danger')}else if(['waiting_provider','waiting_review','resumable','held'].includes(status)){controls=btn('resume','检查并恢复','refresh','primary')}else if(['running','starting','queued'].includes(status)){controls=btn('cancel','取消研究','stop','danger')}else{controls=btn('view',S.view==='artifacts'?'查看实验':'查看成果',S.view==='artifacts'?'grid':'arrow','primary',`data-view="${S.view==='artifacts'?'experiments':'artifacts'}"`)}return `<div class="dock"><div class="dock-copy"><strong>${esc(statusName(c.payload.execution_status||status))} · ${isManual(c)?'人工单步实验':esc(MODE_NAMES[c.request.advisor_mode])}</strong><span>当前 ${esc(short(c.selected_candidate_id))||'无候选'} · 开发证据与独立确认分开</span></div><div class="dock-actions">${controls}</div></div>`}
function proposalValidationView(c=curr()){
 const v=c?.summary?.proposal_validation;if(!v?.issues?.length)return '';
 return `<section class="live-error" role="alert" data-testid="proposal-validation"><h3>提案未通过协议校验</h3><p>${esc(v.note)}</p><ul>${v.issues.slice(0,24).map(i=>`<li><code>${esc(i.path)}</code>：${esc(i.message)}</li>`).join('')}</ul></section>`;
}
function taskWorkspace(){return `${taskHeader()}<div class="content-shell"><div class="main-pane"><main class="main-scroll">${notices()}${proposalValidationView()}${S.view==='lineage'?lineageView(curr()):S.view==='experiments'?experimentsView():S.view==='artifacts'?artifactsView():isManual(curr())?manualResult(curr()):researchView()}</main>${dock()}</div>${drawer()}</div>`}
function notices(){return `${S.uncertain?'<div class="op-warning">上一次操作尚未确认。请先在运行队列和成果库核对，不要重复提交。<button class="button sm" data-action="acknowledge">我已核对任务记录</button></div>':''}${S.error?`<div class="live-error" role="alert">${esc(S.error)}</div>`:''}${(S.snapshot.errors||[]).map(e=>`<div class="live-error" role="alert">${esc(e)}</div>`).join('')}`}
function guideView(){return `<div class="content-shell"><main class="main-scroll"><div class="reading"><div class="eyebrow">WORKSPACE GUIDE</div><h2 class="view-title" style="margin-top:18px">主线清楚，细节随时可查。</h2>${[['人工单步实验','在研究库直接选择训练窗口，或在新建研究中打开人工单步实验。预览不会拟合。确认后只改窗口，按同一批评价样本比较，未通过筛选也保留结果。'],['研究','沿研究历程选择轮次，关系图只按记录中的父候选连线。点击查看比较后可返回原轮次。'],['实验','选择一行，右侧查看实际修改、分折结果与明确参照。只有可比结果才显示改善比例。'],['成果','研究包导出证据；模型包明确额外训练一次。主要交付绑定冻结推荐；其他候选需显式选择。已有匹配包可直接下载，不训练。'],['模式','规则演示不是大模型；真实LLM需要明确费用与资料发送确认；离线回放需要匹配旧源码、环境和明确调用ID。'],['继续与恢复','继续研究创建有父候选的新Campaign，新增预算；故障恢复仍受原冻结合同和录制中断防重发限制。'],['数据与权限','使用启动环境指定的原RuntimeDB。页面不提供任意模型文件执行，不重置曝光，不创建金融确认授权。'],['兼容入口','左侧保留旧版工作区和高级实验室。新界面没有增加研究引擎、API服务或另一套状态库。']].map(([t,p])=>`<section class="guide-section"><h3>${t}</h3><p>${p}</p></section>`).join('')}</div></main></div>`}
function priceCandidateDetail(r){if(!r.candidate.feature_program)return '';let formulas;try{formulas=r.candidate.feature_program.features.map(f=>kv(f.name,priceFormula(f.expression))).join('')||'<p>无新增价格公式。</p>'}catch(_){formulas='<p>无法展示公式；请核查已保存的 AST。</p>'}return `${diagnosticCandidateDetail(r)}<div class="drawer-section" data-testid="price-program"><h3>实际价格公式（只读）</h3><div data-testid="readable-formula">${formulas}</div><details><summary>原始 AST</summary>${jsonView(r.candidate.feature_program)}</details>${r.candidate.training_policy?`<section data-testid="method-training"><h4>实际训练窗口</h4>${kv('窗口',r.candidate.training_policy.mode==='rolling'?r.candidate.training_policy.sessions+' 个成熟合格行':'扩展窗口')}${(r.training_execution||[]).map(f=>kv(foldLabel(f.fold_id),`合格 ${f.eligible_count} → 实训 ${f.selected_count}；模型fit ${f.actual_fit_calls} / 处理fit ${f.actual_transformer_fit_calls}`)).join('')}<p>共同评价目标不随窗口变化；每折拟合一次。合法历史仍可用于特征回看。</p><details><summary>行身份、截止、列序、有效参数与拟合统计</summary>${jsonView(r.training_execution)}</details></section>`:''}${kv('实际列顺序',(r.actual_features||[]).join(', '))}${kv('模型回看长度',r.feature_execution?.lookback)}${kv('保护除法次数',JSON.stringify(r.feature_execution?.protected_divisions??{}))}<p>生成式建议不是执行权限；公式由有界计算器执行。当前协议禁止独立确认。</p></div>`}

function priceFormula(node,depth=1){
 if(!node||typeof node!=='object'||depth>4)throw Error('Invalid saved formula');
 const op=node.op, sub=n=>priceFormula(n,depth+1);
 if(op==='input'&&node.name==='return_1')return 'return_1';
 if(['add','subtract','multiply','safe_divide'].includes(op))return `${op}(${sub(node.left)}, ${sub(node.right)})`;
 if(op==='abs')return `abs(${sub(node.arg)})`;
 const value=op==='lag'?node.periods:node.window;
 const allowed=op==='lag'?[1,2,5,10,20]:['rolling_mean','rolling_std'].includes(op)?[2,5,10,20,60]:[];
 if(!Number.isInteger(value)||!allowed.includes(value))throw Error('Invalid saved operator');
 return `${op}(${sub(node.arg)}, ${value})`;
}
function researchResultRoles(c){
 if(!c)return '';
 const rows=(c.candidates||[]).filter(r=>r.status==='completed'&&Number.isFinite(r.metrics?.mae));
 const best=list=>list.reduce((a,b)=>!a||b.metrics.mae<a.metrics.mae?b:a,null);
 const research=best(rows.filter(r=>r.role==='research_candidate'));
 const baseline=best(rows.filter(r=>r.role==='fixed_control'));
 const start=rows.find(r=>r.is_user_start||r.role==='user_start');
 const available=best(rows), label=r=>r?`${r.id} · MAE ${fmt(r.metrics.mae)}`:'无已完成结果';
 return `<section class="reading drawer-section" data-testid="research-result-roles"><h3>结果角色</h3>${kv('最佳研究候选',label(research))}${kv('最佳固定对照',label(baseline))}${kv('用户提供的模型配置',start?label(start):(c.payload?.campaign?.research_options?.entry_mode==='provided_start'?'已提供，尚无已完成结果':'未提供'))}${kv('本次研究起点',label(rows.find(x=>x.id===c.payload?.research_start_candidate_id)))}${kv('最佳可用模型（含对照）',label(available))}${research?'<p>开发集观察，不代表独立确认或盈利。</p>':'<p>未评估研究效果：没有已完成研究候选；基线结果不能替代研究结果。</p>'}</section>`;
}

function diagnosticResearchView(){
 const c=curr(),v=c?.payload?.diagnostic_research;if(!v)return '';
 const diagnostics=v.diagnostics||[],d=diagnostics.find(x=>x.candidate_id===c.payload.research_start_candidate_id)||diagnostics[0];
 const items=(c.payload.rounds||[]).flatMap(r=>r.items||[]),remaining=Math.max(0,(c.request?.budget?.max_fit_calls||0)-(c.payload.fit_calls||0));
 return `<section class="reading" data-testid="diagnostic-research"><h3>研究起点诊断与实验观察</h3>${kv('诊断对象',referenceLabel(d?.candidate_id,c))}<p>此区展示研究起点的已保存诊断，不随当前选中候选切换；起点与自身比较时差值为0。各候选实际结果见实验详情。</p><p>来源：已接受预测、原始价格及实际训练行；自动新增 HTTP=0 / fit=0。${esc(v.policy.diagnostic_visibility==='off'?'OFF规划不接收本区诊断；此处仅事后审计。':'诊断已进入冻结规划上下文。')}</p>${d?kv('残差中位数',d.residual.residual_median)+kv('残差均值（不自动平移）',d.residual.residual_mean)+kv('训练—开发差距',d.residual.train_development_gap==='unavailable_no_saved_train_predictions'?'无法计算：本次未保存训练集预测':d.residual.train_development_gap)+relativeDiagnostic(d):'<p>unavailable：缺少可靠制品</p>'}<section data-testid="research-question-history"><h4>已计算的问题与尚未解决的限制</h4>${kv('本批剩余fit上限',remaining)}${kv('规划支持',v.policy.decision_support||'旧策略')}${items.map(x=>kv(x.candidate?.candidate_id||x.hypothesis?.hypothesis_id||'控制动作',x.observation?`${x.hypothesis?.research_design?.question} · ${x.observation.observation_status} · ${x.observation.information?.analysis_novelty||'旧记录'}`:x.hypothesis?.statement||x.status)).join('')}<p>观察只回答冻结的局部问题；竞争原因仍未区分。没有合适动作可以停止，不要求填满槽位。${c.request?.options?.change_scope==='feature_window_model'?'本profile支持注册Ridge/RF、特征与扩展/504/756窗口，每项单轴；时间权重、参数搜索和任意代码未开放。':c.request?.options?.change_scope==='feature_window'?'本profile支持特征与扩展/504/756训练窗口；每项只能改一个轴。时间权重、新预处理和模型搜索未开放。':'窗口、时间权重、校准和组合执行当前未开放，需求记录不代表执行。'}</p><details><summary>已知比较身份（审计，不是另一套规划历史）</summary>${jsonView(v.comparison_index||[])}</details></section><details><summary>真实来源、训练范围与计算成本</summary>${jsonView(diagnostics)}</details><details><summary>预登记固定对照组合（只读，不交付新模型）</summary>${jsonView(v.pair_diagnostics||[])}</details></section>`;
}
function relativeDiagnostic(d){const r=d?.relative_losses;if(!r)return '<p>相对分组诊断 unavailable：缺少绑定控制预测。</p>';return `<h4>相对冻结控制的分组损失</h4>${kv('固定参照',r.reference_candidate_id)}${kv('整体 MAE 差（正值更差）',r.overall?.loss_delta)}<details><summary>各fold完整目标组与样本数</summary>${(r.folds||[]).map(f=>kv(`${foldLabel(f.fold_id)} · ${f.group} · n=${f.rows}`,f.loss_delta===null?'unavailable':fmt(f.loss_delta))).join('')}</details><p>这是开发集描述，不是显著性或金融确认；控制不按组内成绩另选。</p>`}
function diagnosticRecommendation(){
 const r=curr()?.payload?.diagnostic_research?.recommendation;if(!r)return '';
 const label=x=>x?`${x.candidate_id} · MAE ${fmt(x.metrics?.mae)}`:'无已完成结果';
 return `<section data-testid="frozen-recommendation"><h3>冻结推荐（不是独立确认）</h3>${kv('选择动作',trialStatus(r.selection_action))}${kv('最佳研究候选',label(r.best_research_candidate))}${kv('本次研究起点',label(r.research_start))}${kv('最终推荐',label(r.selected_recommendation))}${kv('最佳可用模型（含对照）',label(r.best_available_model))}${kv('选择原因',trialStatus(r.selection_reason))}${kv('主筛选相对冻结参照',maeChange(r.relative_research_improvement_vs_selection_reference))}${kv('推荐相对起点（非金融确认）',maeChange(r.recommendation_gain_vs_start))}${kv('证据等级',r.evidence_tier||'见原记录')}${kv('执行状态',r.execution_status)}<p>保留起点不是发现新模型，也不表示它胜过所有固定对照。局部观察、主 MAE / 0.25% 相对改善筛选与最终推荐分别判断；未完成任务的回退不算研究成功。</p></section>`;
}
function diagnosticCandidateDetail(r){
 const design=r.hypothesis?.research_design,o=r.observation;if(!design&&!o)return '';
 const info=o?.information,decision=design?.decision;
 const posthoc=info?.formation_status==='posthoc_exploratory';
 return `<div class="drawer-section" data-testid="observation-detail"><h3>开发观察与事前研究判断</h3>${kv('研究问题',design?.question)}${kv('配方',design?.recipe_id)}${kv('实际 parent',design?.parent_candidate_id)}${kv('实际控制',design?.control_candidate_id)}${r.reused_candidate_id?kv('复用已接受模型（本项无新fit）',r.reused_candidate_id):kv('训练成本','按原attempt账本计费；读此卡不训练')}${kv('竞争解释',design?.competing_explanation)}${kv('依据',design?.basis)}${decision?`<section data-testid="research-decision">${kv('可见依据',decision.visible_basis?.description)}${kv('尚待实验回答的问题',decision.experiment_question)}${kv('本轮优先理由',decision.priority_reason)}<details><summary>事前冻结的预期反馈分支</summary>${jsonView(decision.feedback_update)}</details></section>`:'<p>旧记录 / R、D、Random参考设计：无四项判断；新J训练缺字段会被拒绝，不补写理由。</p>'}${info?`<section data-testid="information-axes">${kv('预测来源',info.prediction_provenance)}${kv('分析新颖度（有限范围）',info.analysis_novelty)}${kv('证据等级',info.evidence_tier)}${kv('形成时点',info.formation_status)}${posthoc?'<p>事后探索性分析：复用已有预测，不增加预测证据，也不追称事前检验成功。</p>':'<p>缓存与事前/事后分别判断：同批事前冻结也可能复用缓存；时序无法证明时标timing_unverified。重复不增加发现；首次分析不等于独立金融证据。</p>'}</section>`:'<p>旧记录未标信息分类，不追溯包装为新证据。</p>'}${kv('确定性判定（按规则计算）',o?.observation_status||'无新增可评价结果')}${kv('MAE绝对减少量（负值表示变差）',o?.overall_abs_improvement)}${o?.actual_feedback_update?`<details><summary>实际反馈（确定性收尾，无新增模型调用）</summary>${jsonView(o.actual_feedback_update)}</details>`:'<p>实际反馈：见原规则数值；未追加事后Advisor评议。</p>'}${o?.interpretation_review?'<p>解释需复核：文字不覆盖数值。</p>':''}<details><summary>冻结规则、数值与全部fold</summary>${jsonView({design,observation:o})}</details>${r.candidate?.model_family==='ridge_regression'?'<p>Ridge按带正则的平方损失训练，主筛选使用MAE；这不是直接优化MAE或证明条件中位数。</p>':''}<p>删除后更差可支持局部贡献观察，但不能推荐更差模型；样本门槛不是显著性检验。</p></div>`;
}

// Every display choice stays local. Deltas only come from the accepted comparison.
function manualOptions(c){
 return c?.payload?.campaign?.research_options?.manual_experiment||c?.request?.options?.manual_experiment;
}
function isManual(c){return manualOptions(c)?.axis==='training_window'}
function modeLabel(row){return row.manual_experiment?`手动窗口 · ${row.manual_experiment.sessions}`:MODE_NAMES[row.mode]||row.mode||'未记录'}
function isSynthetic(c){
 return c.payload.campaign.dataset?.exposure==='simulation_only'||
 c.payload.campaign.research_options?.input_provenance?.provenance_type==='simulation_only'||
 String(c.payload.scientific_claim).includes('simulation_only');
}
function comparisonContext(c,current,ref){
 const projection=c.candidate_comparisons?.[current?.id];
 const match=projection?.comparisons?.find(x=>x.reference_candidate_id===ref&&x.candidate_id===current?.id);
 const reference=c.candidates.find(x=>x.id===ref);
 const comparable=Boolean(current&&reference&&match?.comparable===true);
 const rows=comparable?(match.fold_deltas||[]):[];
 const complete=comparable&&match.fold_metrics_complete===true&&rows.length>0&&rows.every(x=>Number.isFinite(x.mae_delta_current_minus_reference));
 const percent=comparable&&Number.isFinite(match.relative_mae_improvement)?match.relative_mae_improvement:null;
 return {current,projection,match,reference,comparable,rows,complete,percent};
}
function manualComparison(c){
 const candidate=c.candidates.find(x=>x.role==='research_candidate'&&x.status==='completed');
 return comparisonContext(c,candidate,c.payload.research_start_candidate_id);
}
function signedChange(delta){
 if(!Number.isFinite(delta))return '缺失';
 const fixed=fmt(delta,8);
 return (delta>0?'+':'')+(Number(fixed)===0&&delta!==0?delta.toExponential(3):fixed);
}
function direction(delta){return !Number.isFinite(delta)?'缺失':delta>0?'变差':delta<0?'改善':'持平'}
function foldDetails(rows,i){
 const f=rows[i],delta=f?.mae_delta_current_minus_reference;
 if(!f)return '';
 return `<div class="fold-note" aria-live="polite"><b>第 ${i+1} 折</b>
   <span>${readMAE(f.reference_mae)} → ${readMAE(f.current_mae)}</span>
   <b class="${delta>0?'worse':''}">${direction(delta)} ${Number.isFinite(delta)?signedChange(delta):''}</b></div>`;
}
function readMAE(x){return Number.isFinite(x)?fmt(x,8):'缺失'}
function foldView(context){
 const {rows,reference,current,comparable}=context;
 const i=focusFold(rows);
 const max=Math.max(0,...rows.flatMap(f=>[f.reference_mae,f.current_mae]).filter(Number.isFinite));
 const bar=(x,cls)=>Number.isFinite(x)?`<span aria-hidden="true" class="bar ${cls}" style="height:${max>0?x*100/max:0}%"></span>`:'<span class="gap-val">缺失</span>';
 const label=(f,n)=>`第 ${n+1} 折，参照 ${readMAE(f.reference_mae)}，本次 ${readMAE(f.current_mae)}，${direction(f.mae_delta_current_minus_reference)}`;
 const control=(f,n)=>`data-action="manual-fold" data-fold="${n}" aria-pressed="${i===n}" aria-label="${label(f,n)}"`;
 const graph=()=>`<div class="mae-graph"><div class="mae-scale"><span>${fmt(max,6)}</span><span>${fmt(max/2,6)}</span><span>0</span></div>
  <div class="mae-bars">${rows.map((f,n)=>`<button ${control(f,n)} class="fold-group">
    <span class="bar-pair">${bar(f.reference_mae,'ref-bar')}${bar(f.current_mae,f.mae_delta_current_minus_reference>0?'warn-bar':'')}</span>
    <span>第 ${n+1} 折${f.mae_delta_current_minus_reference>0?' ↑':''}</span></button>`).join('')}</div></div>`;
 const difference=()=>{
  const limit=Math.max(...rows.map(f=>Math.abs(f.mae_delta_current_minus_reference)))||1;
  return `<div class="delta-chart"><div class="delta-axis"><span>← 改善</span><span>变差 →</span></div>
   ${rows.map((f,n)=>{
     const d=f.mae_delta_current_minus_reference;
     return `<button class="delta-row" ${control(f,n)}><span>第 ${n+1} 折</span><span class="track"><i class="${d>0?'right':d<0?'left':'zero'}" style="width:${Math.abs(d)*48/limit}%"></i></span>
     <b class="${d>0?'loss':d<0?'gain':''}">${d===0?'持平':signedChange(d)}</b></button>`;
   }).join('')}</div>`;
 };
 const upgraded=curr()?.fold_evidence?.[current?.id]&&context.complete;
 const table=()=>`<div class="fold-list"><div class="fold-row"><span>折</span><span>参照</span><span>本次</span><span>差值</span></div>
   ${rows.map((f,n)=>`<button class="fold-row" ${control(f,n)}><span>${n+1}</span><span>${readMAE(f.reference_mae)}</span><span>${readMAE(f.current_mae)}</span>
    <span class="${f.mae_delta_current_minus_reference>0?'worse':''}">${signedChange(f.mae_delta_current_minus_reference)}</span></button>`).join('')}</div>`;
 return `<section class="fold-panel studio-card" data-testid="mae-folds"><div class="row spread"><h2>${upgraded?'逐折误差变化':'逐折 MAE'}</h2>
   ${rows.length?`<div class="segmented">${['图表','数据表'].map((label,n)=>`<button class="segment ${S.asTable===Boolean(n)?'active':''}" data-action="manual-table" data-table="${Boolean(n)}" aria-pressed="${S.asTable===Boolean(n)}">${label}</button>`).join('')}</div>`:''}</div>
   ${upgraded?'<p>选择一折查看证据。MAE 差值为本次减起点，越低越好。</p>':`<p class="legend"><span><i></i>参照 ${esc(short(reference?.id))} · ${readMAE(reference?.metrics?.mae)}</span>
   <span><i></i>本次 ${esc(short(current?.id))} · ${readMAE(current?.metrics?.mae)}</span><span>越低越好</span></p>`}
   ${rows.length?(S.asTable?table():upgraded?difference():graph())+foldDetails(rows,i):`<div class="no-chart">${I('info')}${comparable?'分折指标缺失，请核对已接受清单。':'缺少可核对的共同测试行或完整执行记录，暂不展示分折比较。'}</div>`}
   ${rows.length&&!context.complete?'<p class="worse">部分分折记录缺失，只展示可核对的差值。</p>':''}</section>`;
}
function decisionText(c,context){
 const rec=c.payload.diagnostic_research?.recommendation;
 const chosen=rec?.selected_recommendation?.candidate_id;
 if(rec?.selection_action==='retain_start'&&chosen===c.payload.research_start_candidate_id)
   return rec.execution_status==='completed'?'保留起点':'执行未完成，保守保留起点';
 if(context.comparable&&rec?.execution_status==='completed'&&c.payload.execution_status==='completed'&&
    rec.selection_action==='select_research_candidate'&&chosen&&chosen===c.delivery?.recommendation_id)return `选用 ${short(chosen)}`;
 return '暂不能确认选择';
}
function resultBasis(c,context){
 const {rows,percent,complete,comparable}=context;
 const rec=c.payload.diagnostic_research?.recommendation;
 const baseline=c.candidates.find(x=>x.id===c.payload.best_baseline_candidate_id);
 const worst=rows.reduce((idx,f,n)=>f.mae_delta_current_minus_reference>(rows[idx]?.mae_delta_current_minus_reference??0)?n:idx,-1);
 const amount=Number.isFinite(percent)?Math.abs(percent)*100:null;
 const display=amount!==null&&amount>0&&amount<.005?'&lt;0.01':fmt(amount,2);
 const title=!comparable?'无法比较':percent===null?'相对变化未知':percent===0?'误差持平':percent>0?'误差下降':'误差上升';
 const stale=rec?.selection_action==='select_research_candidate'&&!comparable;
 return `<aside class="studio-card decision-card" data-testid="manual-decision">
  <div><span>相对起点${title}</span>${amount!==null?`<strong>${display}%</strong>`:
   `<p>${comparable?'起点为零或相对变化未记录。':'请检查任务版本、数据身份、共同测试行和执行合规记录。'}</p>`}</div>
  <div><h2>${esc(decisionText(c,context))}</h2>
  <p>${stale?'缺少可比证据，请核对冻结记录。':esc(trialStatus(rec?.selection_reason))}</p></div>
  <p>最佳固定对照 ${esc(short(baseline?.id))} · ${readMAE(baseline?.metrics?.mae)}</p>
  ${worst>=0?`<p class="worse">第 ${worst+1} 折变差 ${signedChange(rows[worst].mae_delta_current_minus_reference)}</p>`:
     complete?'<p>没有折变差</p>':'<p>分折证据不完整</p>'}
  ${btn('drawer','查看判断依据','shield','','data-drawer="judgment"')}</aside>`;
}
function manualHistory(c,context){
 const rows=S.snapshot.campaigns.filter(r=>r.project_id===c.link.project_id&&r.manual_experiment);
 return `<section class="studio-card manual-history"><div class="row spread"><h2>实验记录</h2><span class="small subtle">本项目 · ${rows.length} 条</span></div>
  <p>每项只与本批起点比较。打开记录后核对相对变化和结论。</p>
  <div class="manual-log labels"><span>批次 / 时间</span><span>窗口</span><span>MAE</span><span>相对起点</span><span>结论 / 状态</span><span></span></div>
  ${rows.map(row=>{
   const active=row.campaign_id===c.payload.campaign.campaign_id;
   return `<button class="manual-log" data-action="open-campaign" data-project="${esc(row.project_id)}" data-campaign="${esc(row.campaign_id)}"
     aria-current="${active}" ${active?'disabled':''}>
     <span>${esc(short(row.campaign_id))}<small>${esc(dateLabel(row.updated_at))}</small></span>
     <span>最近 ${esc(row.manual_experiment.sessions)} 个</span>
     <span>MAE ${readMAE(active?context.current?.metrics?.mae:row.manual_summary?.mae)}</span>
     <span>${active?maeChange(context.percent):'打开核对'}</span>
     <span>${esc(active&&context.current?decisionText(c,context):statusName(row.status))}</span>
     <span>${active?'当前':'打开'}</span></button>`;
  }).join('')}</section>`;
}
function manualResult(c){
 const p=c.payload,context=manualComparison(c);
 const waiting=['running','starting','queued','held'].includes(c.task.status);
 const blocker=c.task.blocker||p.provider_error?.error_category||p.error_type||p.stop_reason;
 return `<div class="studio-page manual-results" data-testid="manual-result">
  ${p.execution_status==='completed'&&c.task.status==='completed'&&context.current?c.fold_evidence?.[context.current.id]&&context.complete?evidenceOverview(c,context):`<div class="result-pair">${foldView(context)}${resultBasis(c,context)}</div>`:
  `<section class="studio-card manual-pending"><h2>${esc(statusName(c.task.status))} · ${waiting?'等待已接受的实验结果':'尚无完整的实验结果'}</h2>
   <p>${waiting?(p.execution_status==='completed'?'实验已计算，正在核对后台任务和导出记录。':'正在读取本批进度，无需再次提交。'):esc(blocker||'没有已完成的候选，请核对审计记录与任务状态。')}</p>
   ${kv('本批拟合记录',`${p.fit_calls??'未知'} / ${c.request.budget?.max_fit_calls??'未知'}`)}
   ${btn('drawer','查看审计','shield','','data-drawer="audit"')}</section>`}
  ${manualHistory(c,context)}</div>`;
}
function judgment(c){
 const {current,projection,reference,match,rows,comparable}=manualComparison(c),p=c.payload;
 const rec=p.diagnostic_research?.recommendation,policy=rec?.selection_policy;
 const threshold=policy?.min_relative_mae_improvement;
 const parent=c.candidates.find(x=>x.id===current?.candidate?.parent_candidate_id);
 return `<h2>选择与证据</h2>
 <p>你选择训练窗口，系统套用已登记检验模板。仅用于开发验证，不推断未来收益。</p>
 ${kv('配置从谁改来',referenceLabel(parent?.id,c))}
 ${kv('实际变化',actualChange(current?.candidate,parent?.candidate))}
 ${kv('评分参照',referenceLabel(reference?.id,c))}
 ${kv('开发筛选参照',referenceLabel(projection?.selection_reference_id,c))}
 ${kv('冻结门槛',Number.isFinite(threshold)?fmt(threshold*100,3)+'%':'未记录')}
 ${kv('执行状态',p.execution_status)}${kv('终止状态',p.terminal_status??'未记录')}
 ${kv('本批结果',p.research_outcome)}${kv('观察最佳',referenceLabel(p.best_candidate_id,c))}
 ${kv('正式选择',decisionText(c,manualComparison(c)))}
 ${kv('选择原因',comparable?trialStatus(rec?.selection_reason):'缺少可比证据')}
 ${kv('独立确认',p.evidence_status?.independent_confirmation??'本次未执行')}
 ${kv('已预留拟合',p.fit_calls)}${kv('外部模型请求',p.resource_usage?.provider?.http_requests??'未记录')}
 ${maeHelp(c)}
 <h3>实际训练范围与共同测试样本</h3>
 ${rows.map((f,n)=>`<section class="scope-row"><b>第 ${n+1} 折 · 测试 ${esc(f.test_count??'未知')} 行</b>
   ${kv('参照 / 本次',`${f.reference_train_count??'未知'} / ${f.current_train_count??'未知'} 行`)}
   ${kv('本次范围',`${f.current_train_first??'未知'} → ${f.current_train_last??'未知'}`)}
   ${kv('本次减参照',signedChange(f.mae_delta_current_minus_reference))}</section>`).join('')||esc(match?.reason||'缺少已核对的共同样本')}
 <details><summary>原始比较与冻结决定</summary>${jsonView({match,rec,training:current?.training_execution})}</details>`;
}

function dateLabel(iso){return String(iso||'').slice(0,16).replace('T',' ')}
function projectName(id){
 const root=S.snapshot.projects.find(p=>p.project_id===id)?.root;
 return String(root||id||'').split(/[\\/]/).filter(Boolean).pop()||id;
}
function projectsView(){
 const queue=S.view==='queue',archive=S.view==='archive';
 const heading=queue?'运行队列':archive?'成果库':'研究库';
 const description=queue?'只列已登记批次，打开任务查看进度和可用操作。':archive?'按完成批次查找研究报告。打开后核对交付资格与已登记的模型包。':'按项目查找问题和批次，继续查看实验依据。';
 const rows=S.snapshot.campaigns.filter(c=>{
   if(archive&&c.status!=='completed')return false;
   if(queue&&S.queueFilter!=='all'){
     const busy=['running','starting','queued'].includes(c.status),done=['completed','cancelled'].includes(c.status);
     if(S.queueFilter==='active'?!busy:busy||done)return false;
   }
   return [c.notes,c.question,c.campaign_id,c.mission_id,projectName(c.project_id),modeLabel(c)].join(' ').toLowerCase().includes(S.libraryQuery.toLowerCase());
 });
 const groups=new Map();
 for(const r of rows){
   const key=JSON.stringify([r.project_id,r.mission_id]);if(!groups.has(key))groups.set(key,[]);
   groups.get(key).push(r);
 }
 const row=r=>`<button class="project-row" data-action="open-campaign" data-target="${archive?'artifacts':'research'}" data-project="${esc(r.project_id)}" data-campaign="${esc(r.campaign_id)}">
   <span class="project-mark">${I(r.manual_experiment?'flask':archive?'file':'branch')}</span>
   <span class="project-text grow"><strong>${esc(r.notes?.slice(0,80)||r.question||'SPY 次日收益预测')}</strong>
    <span>${esc(modeLabel(r))} · ${esc(short(r.campaign_id))} · ${esc(dateLabel(r.updated_at))}</span></span>
    <span class="project-meta">${badge(r.status)}${I('chevron')}</span></button>`;
 return `<div class="content-shell"><main class="main-scroll">${notices()}<div class="studio-page">
   <div class="studio-title"><div><h1>${heading}</h1><p>${description}</p></div>
    ${queue||archive?btn('refresh','刷新记录','refresh'):`<div class="header-actions">${btn('manual-open','人工单步实验','flask') }${btn('new','新建研究','plus','primary')}</div>`}</div>
   <section class="studio-card library-list">
    <div class="row spread">${queue?`<div class="segmented">${[['all','全部'],['active','进行中'],['attention','待处理']].map(([k,t])=>`<button class="segment ${S.queueFilter===k?'active':''}" data-action="queue-filter" data-filter="${k}">${t}</button>`).join('')}</div>`:
     `<span>${groups.size} 个研究 · ${rows.length} 个批次</span>`}
     <label class="search-input">${I('search')}<input id="project-search" placeholder="查找项目、批次或备注" aria-label="查找研究" value="${esc(S.libraryQuery)}"></label></div>
   ${(queue?rows.map(row):[...groups.values()].map(group=>`<div class="study-group"><h3>${I('folder','small-icon')} ${esc(projectName(group[0].project_id))} · ${esc(short(group[0].mission_id))} <span>${group.length} 个批次</span></h3>${group.map(row).join('')}</div>`)).join('')||
   `<div class="library-empty">${I('stack')}<h2>${S.libraryQuery?'没有匹配的记录':queue?'当前筛选暂无任务':archive?'还没有已完成的批次':'开始第一项研究'}</h2>
     <p>${queue||archive||S.libraryQuery?'可刷新记录或调整筛选。':'选择人工单步实验，或新建一个多轮研究。实验结果会保存在本机项目中。'}</p></div>`}</section></div></main></div>`;
}

function selectedComparison(c,r){
 if(r.role!=='research_candidate')return '';
 const h=r.hypothesis||{};
 const ref=isManual(c)?c.payload.research_start_candidate_id:h.research_design?.control_candidate_id||h.control_candidate_id||r.candidate.parent_candidate_id;
 const context=comparisonContext(c,r,ref);
 return `<div class="drawer-section"><h3>同一批评价目标</h3>
  ${kv('配置父方案',referenceLabel(r.candidate.parent_candidate_id,c))}
  ${kv('本次分数参照',referenceLabel(ref,c))}
  ${kv('冻结筛选参照',referenceLabel(context.projection?.selection_reference_id,c))}
  ${kv('总体相对变化',maeChange(context.percent))}
  ${context.rows.map((f,n)=>kv(`第 ${n+1} 折 · ${direction(f.mae_delta_current_minus_reference)}`,signedChange(f.mae_delta_current_minus_reference))).join('')}
  <p>${context.comparable?'分折差值为本次减参照，正值代表误差增大。':'缺少共同测试行或可信执行记录，无法核对相对变化。'}</p></div>`;
}
function lineageView(c){
 const p=c.payload,rounds=p.rounds||[],start=p.research_start_candidate_id;
 const candidates=new Map(c.candidates.map(r=>[r.id,r]));
 const lookup=new Map();
 for(const b of rounds)for(const item of b.items){
   const id=item.candidate?.candidate_id;
   if(id&&candidates.has(id))lookup.set(id,b.round_index);
 }
 const roots=new Set([start]);
 for(const id of lookup.keys()){
   const parent=candidates.get(id).candidate.parent_candidate_id;
   if(parent&&candidates.has(parent)&&!lookup.has(parent))roots.add(parent);
 }
 const groups=[['研究起点与对照',[...roots].filter(id=>candidates.has(id))],
   ...rounds.map(r=>[`第 ${r.round_index} 轮`,[...lookup].filter(x=>x[1]===r.round_index).map(x=>x[0])])];
 const active=candidates.get(S.lineageId)||candidates.get(c.selected_candidate_id)||candidates.get(start);
 const path=new Set();
 let node=active;
 while(node&&!path.has(node.id)){
   path.add(node.id);node=candidates.get(node.candidate.parent_candidate_id);
 }
 const nodeView=id=>{
   const row=candidates.get(id),parent=row.candidate.parent_candidate_id;
   const ref=parent&&comparisonContext(c,row,parent);
   return `<button data-action="lineage-node" id="node-${esc(id)}" data-id="${esc(id)}" data-parent="${esc(parent)}"
      aria-pressed="${id===active?.id}" class="map-node ${path.has(id)?'ancestor':''}">
     <span><b>${esc(short(id))}</b> ${id===start?'起点':lookup.has(id)?parent?(candidates.has(parent)?`来自 ${esc(short(parent))}`:'父方案不在本批'):'未记录父方案':'固定对照'}</span>
     <strong>${esc(name(row))} · ${esc(statusName(row.status))}</strong>
     <span>MAE ${readMAE(row.metrics?.mae)}</span>
     ${parent?`<span>${maeChange(ref?.percent)}</span>`:''}</button>`;
 };
 const parent=active?.candidate.parent_candidate_id;
 const origin=p.campaign.research_options?.continuation_from;
 return `<div class="studio-page"><section class="studio-card lineage-card">
   <div class="row spread"><h2>实验关系图</h2>${btn('view','实验对比','activity','sm','data-view="experiments"')}</div>
   <p>连线表示已登记的父方案，百分比以各自父方案为参照。点击节点只高亮本批继承路径。</p>
   ${origin?kv('跨批续接来源',origin.campaign_id||origin.parent_campaign_id||'见原始审计记录'):''}
   <div class="lineage-scroll"><div class="map-canvas"><svg aria-hidden="true" class="lineage-lines"></svg>
    ${groups.map(([title,ids])=>`<div class="map-column"><h3>${esc(title)}</h3>
      <div>${ids.map(nodeView).join('')||'<p>没有已登记的候选</p>'}</div></div>`).join('')}
   </div></div>
   ${active?`<footer class="lineage-caption"><div><b>${esc([...path].reverse().map(short).join(' → '))}</b>
     <p>${esc(parent?actualChange(active.candidate,candidates.get(parent)?.candidate):configText(active))}</p></div>
     ${btn('go-trial',isManual(c)?'返回结果':lookup.has(active.id)?`回到第 ${esc(lookup.get(active.id))} 轮`:'返回起点','arrow','primary',`data-id="${esc(active.id)}" data-round="${esc(lookup.get(active.id)??'start')}"`)}</footer>`:''}
   </section></div>`;
}
// Geometry only. Never infer parentage from position, score, or completion order.
function drawLineage(){
 const canvas=document.querySelector('.map-canvas');if(!canvas)return;
 const svg=canvas.querySelector('svg');
 const nodes=new Map([...canvas.querySelectorAll('[data-parent]')].map(node=>[node.dataset.id,node]));
 const parent=canvas.getBoundingClientRect();
 svg.replaceChildren();
 for(const n of nodes.values()){
   const from=nodes.get(n.dataset.parent);
   if(!from||from===n)continue;
   const a=from.getBoundingClientRect(),b=n.getBoundingClientRect();
   const x=a.right-parent.left,y=a.top+a.height/2-parent.top,u=b.left-parent.left,v=b.top+b.height/2-parent.top;
   const m=(x+u)/2;
   const line=document.createElementNS('http://www.w3.org/2000/svg','path');
   line.setAttribute('d',`M ${x} ${y} C ${m} ${y}, ${m} ${v}, ${u} ${v}`);
   if(from.classList.contains('ancestor')&&n.classList.contains('ancestor'))line.classList.add('ancestor');
   svg.append(line);
 }
}

// U1 uses the frozen comparison only. Reading a fold never updates the selection.
function focusFold(rows){
 if(Number.isInteger(S.fold)&&rows[S.fold])return S.fold;
 return rows.reduce((best,f,i)=>f.mae_delta_current_minus_reference>rows[best].mae_delta_current_minus_reference?i:best,0);
}
function modelLabel(row){
 return ({baseline_ridge:'Ridge',baseline_gbdt:'GBDT'})[row?.id]||name(row);
}
function evidenceOverview(c,ctx){
 const {current,rows,reference,projection,percent}=ctx;
 const stats=c.fold_evidence[current.id],screen=c.candidates.find(r=>r.id===projection.selection_reference_id);
 const gain=stats.screen_gain;
 const rec=c.payload.diagnostic_research?.recommendation,threshold=rec?.selection_policy?.min_relative_mae_improvement;
 const frozen=decisionText(c,ctx);
 const note=Number.isFinite(gain)&&Number.isFinite(threshold)&&gain<threshold?
    '需要比筛选参照至少改善 '+fmt(threshold*100,2)+'%，本次未达标。':trialStatus(rec?.selection_reason);
 const change=x=>!Number.isFinite(x)?'未知':x===0?'持平':(x>0?'下降 ':'上升 ')+(Math.abs(x)<.00005?'&lt;0.01':fmt(Math.abs(x)*100,2))+'%';
 const metric=(label,value,foot,cls='')=>`<div><span>${esc(label)}</span><strong class="${cls}">${value}</strong><small>${esc(foot)}</small></div>`;
 const confirm=c.payload.confirmation_status;
 const text=String(confirm||'').startsWith('not_run')?'独立确认未执行':('独立确认 · '+(confirm||'未记录'));
 const worst=rows[focusFold(rows)],share=stats.share;
 const manual=isManual(c);
 const count=rows.filter(f=>f.mae_delta_current_minus_reference>0).length;
 return `<section class="u1-overview studio-card" data-testid="manual-decision">
   <div class="u1-verdict"><div><small>本批选择 · ${esc(text)}</small><h2>${esc(frozen)}</h2><p>${esc(note)}</p></div>
   ${manual?btn('drawer','查看判断依据','shield','','data-drawer="judgment"'):''}</div>
   <div class="u1-metrics">
   ${metric('本次 MAE',readMAE(current.metrics.mae),stats.count+' 个交易日 · 越低越好')}
   ${metric('相对起点 · '+modelLabel(reference),change(percent),'起点 MAE  '+readMAE(reference.metrics.mae),percent>0?'gain':percent<0?'loss':'')}
   ${metric('相对筛选参照 · '+(screen?modelLabel(screen):'未记录'),change(gain),'参照 MAE  '+readMAE(screen?.metrics?.mae),gain>0?'gain':gain<0?'loss':'')}
   </div></section>
   <div class="result-pair u1-pair">${foldView(ctx)}
   <aside class="studio-card u1-focus" data-testid="fold-insight">
     <div class="row spread"><h2>第 ${worst.fold_id+1} 折 · ${direction(worst.mae_delta_current_minus_reference)}</h2><span class="small subtle">${worst.test_count} 天</span></div>
     <b class="u1-num ${worst.mae_delta_current_minus_reference>0?'loss':''}">${signedChange(worst.mae_delta_current_minus_reference)}</b>
     <p>起点 → 本次训练样本　${worst.reference_train_count??'—'} → ${worst.current_train_count??'—'}</p>
     <p class="u1-note">${Number.isFinite(share)?`第 ${stats.top_fold} 折占全期净改善的 <b>${fmt(share*100,2)}%</b>。`:count?`共 ${count} 折变差，逐日检查次数和幅度。`:'各折没有出现退化。'}${worst.mae_delta_current_minus_reference>0?` 第 ${worst.fold_id+1} 折的误差上升集中在哪些天？`:''}</p>
     ${btn('daily','查看第 '+(worst.fold_id+1)+' 折逐日证据','activity','primary',`id="open-daily" data-id="${esc(current.id)}" data-fold="${worst.fold_id}"`)}
   </aside></div>`;
}
function machineEvidence(c){
 const rows=c.candidates.filter(x=>c.fold_evidence?.[x.id]);
 if(!rows.length)return '';
 const r=rows.find(x=>x.id===S.traceId)||rows.find(x=>x.id===c.selected_candidate_id)||rows[0];
 const ctx=comparisonContext(c,r,c.payload.research_start_candidate_id);
 const f=ctx.rows[focusFold(ctx.rows)];
 return `<details class="event-details u1-machine" data-testid="machine-evidence" ${S.traceOpen?'open':''}>
 <summary>核对逐日证据 · 机器规划（${esc(MODE_NAMES[c.request.advisor_mode]||'已保存记录')}）</summary>
 <p>同批对比起点 · 按已保存预测核算。末轮读数不代表顾问已再次评读。</p>
 <div class="row">${rows.map(o=>btn('trace-id',esc(short(o.id)),'',r.id===o.id?'primary':'',`aria-pressed="${r.id===o.id}" data-id="${esc(o.id)}"`)).join('')}</div>
 ${foldView(ctx)}${btn('daily','查看第 '+(f.fold_id+1)+' 折逐日证据','activity','primary',`id="open-daily" data-id="${esc(r.id)}" data-fold="${f.fold_id}"`)}
 </details>`;
}
function dailyBody(res){
 const f=res.fold,days=f.days;
 const worst=days.reduce((a,b)=>a.delta>b.delta?a:b);
 const style=x=>x>0?'loss':x<0?'gain':'';
 const extent=Math.max(...days.map(d=>Math.abs(d.delta)))||1;
 const stats=[['改善',f.better,'gain'],['变差',f.worse,'loss'],['持平',f.flat,'']];
 const adverse=worst.delta>0?`最大不利差值出现在 <b>${esc(worst.decision)}</b> → ${esc(worst.target)}，增加 ${signedChange(worst.delta)}。`:'没有单日误差增加。';
 const explain=(f.better>f.worse&&f.mae_delta_current_minus_reference>0)?'改善天数更多，但变差日增加的误差总量更大。':
 (f.worse>f.better&&f.mae_delta_current_minus_reference<0)?'变差天数更多，但改善日减少的误差总量更大。':'';
 const [high,other]=f.groups;
 const contrast=high?.loss_delta<0&&other?.loss_delta>0?'高波动日平均改善，其他日平均变差。':high?.loss_delta>0&&other?.loss_delta<0?'高波动日平均变差，其他日平均改善。':'';
 return `<div class="daily-content" data-testid="daily-body">
 <div class="row spread"><span>${esc(days[0].decision)} 至 ${esc(days.at(-1).decision)} · ${f.test_count} 天</span><b class="${style(f.mae_delta_current_minus_reference)}">平均差 ${signedChange(f.mae_delta_current_minus_reference)}</b></div>
 <div class="day-counts">${stats.map(([label,n,cls])=>`<div><b class="${cls}">${n}</b> 天${label}</div>`).join('')}</div>
 <div class="day-stripe" aria-hidden="true">${stats.map(([,n,cls])=>`<i class="${cls}" style="flex:${n}"></i>`).join('')}</div>
 <p>${explain}${adverse}</p>
 <h3>误差集中在哪里？</h3>
 ${f.groups.length?`<div class="day-groups">${f.groups.map(g=>`<div>${g.group==='high_volatility'?'高波动组':'其他交易日'} · ${g.rows} 天 <b class="${style(g.loss_delta)}">${g.rows?signedChange(g.loss_delta):'无样本'}</b></div>`).join('')}</div>
 <p>${contrast}按候选的自动诊断分组，仅描述该折，无法据此认定原因。</p>`:'<p>没有可核对的候选分组。</p>'}
 <div class="row spread"><h3>逐日绝对误差</h3><div class="segmented">${['日期顺序','变差优先'].map((s,i)=>`<button class="segment ${!i?'active':''}" aria-pressed="${!i}" data-action="day-order" data-order="${i}">${s}</button>`).join('')}</div></div>
 <p>本次减起点，正值表示变差。日期为决策日 → 目标可见日。</p>
 <table class="day-table"><thead><tr><th>决策 → 目标</th><th>起点</th><th>本次</th><th>差值</th></tr></thead>
 <tbody>${days.map((d,i)=>`<tr data-index="${i}" data-delta="${d.delta}" class="${d.delta>0&&d===worst?'peak':''}"><td>${esc(d.decision)}<small> → ${esc(d.target)}</small></td><td>${readMAE(d.start)}</td><td>${readMAE(d.current)}</td><td class="${style(d.delta)}">${signedChange(d.delta)}<i style="width:${Math.abs(d.delta)*100/extent}%"></i></td></tr>`).join('')}</tbody></table>
 <p>批次 ${esc(res.campaign_id)} · ${esc(res.candidate_id)} 对 ${esc(res.reference_id)}</p></div>`;
}
