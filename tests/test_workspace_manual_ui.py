"""Only saved, synthetic projections exercise the component's read and submit boundaries."""
import shutil
import subprocess
from pathlib import Path

import pytest


def test_workspace_manual_ui_projection():
    node = shutil.which("node")
    if not node:
        pytest.skip("Node is required for this JS contract test")
    cwd = Path(__file__).resolve().parents[1] / "apps" / "workspace_frontend"
    script = r"""
const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
global.document={addEventListener(){}};
global.window={addEventListener(){},parent:{postMessage(){}}};
for(const file of ['core','views','forms','actions'])
  vm.runInThisContext(fs.readFileSync(file+'.js','utf8'));
const form={project_id:'',project_dir:'/project',raw_path:'p',source_metadata:'s',data_consent:true};
assert.equal(formPayload().manual_experiment,undefined);
for (const candidate of ['504',true,0,504.5,252,undefined])
  assert.throws(()=>formPayload({...form,sessions:candidate}));
const spec={v:1,axis:'training_window',sessions:504};
assert.deepEqual(formPayload({...form,sessions:504,mode:'live',extra:1}),{...form,manual_experiment:spec});
assert.equal(formPayload().manual_experiment,undefined);
let calls=0;
global.rpc=()=>{calls++;throw new Error('unexpected request')};
const a={id:'base',role:'fixed_control',candidate:{model_family:'ridge_regression',training_policy:{mode:'expanding'}},metrics:{mae:0.010}};
const b={...a,id:'fixed',metrics:{mae:0.0088}};
const r={...a,id:'child',status:'completed',role:'research_candidate',metrics:{mae:0.009},
         candidate:{...a.candidate,parent_candidate_id:'base',training_policy:{mode:'rolling',sessions:504}}};
const comp={candidate_id:'child',comparable:true,reference_candidate_id:'base',relative_mae_improvement:0.1,
 fold_metrics_complete:true,fold_deltas:[-.002,-.002,.001,-.001].map((d,i)=>({fold_id:i,reference_mae:.01,current_mae:.01+d,mae_delta_current_minus_reference:d}))};
const rel={candidate_id:'child',selection_reference_id:'fixed',comparisons:[comp]};
const rec={selection_policy:{min_relative_mae_improvement:.0025},selection_action:'retain_start',
  selected_recommendation:{candidate_id:'base'},execution_status:'completed',selection_reason:'research_candidate_did_not_qualify_to_replace_start'};
const c={link:{project_id:'pid',mission_id:'m'},task:{status:'completed'},request:{advisor_mode:'deterministic',options:{manual_experiment:spec}},
 candidates:[a,b,r],candidate_comparisons:{child:rel},selected_candidate_id:'base',delivery:{recommendation_id:'base'},
 payload:{campaign:{campaign_id:'first',dataset:{exposure:'simulation_only'},research_options:{manual_experiment:spec}},
   research_start_candidate_id:'base',best_baseline_candidate_id:'fixed',execution_status:'completed',
   rounds:[{round_index:1,items:[{candidate:{...r.candidate,candidate_id:'child'},result:{metrics:r.metrics}}]}],
   diagnostic_research:{recommendation:rec}},summary:{}};
S.snapshot={current:c,projects:[],campaigns:[{campaign_id:'first',project_id:'pid',manual_experiment:spec,status:'completed'},
  {campaign_id:'other',project_id:'unrelated',manual_experiment:spec,status:'completed'}]};
function check(strings,absent=[]){
 const html=manualResult(c);
 for(const t of strings)assert(html.includes(t),t+' missing in '+html);
 for(const t of absent)assert(!html.includes(t),t+' should be absent');
}
check(['误差下降','10.00%','保留起点','0.0088','第 3 折变差','+0.0010','data-action="manual-table"'],['data-campaign="other"']);
spec.sessions=756;
comp.fold_deltas.forEach((f,i)=>{const d=[0,.001,.002,.001][i]; f.current_mae=.01+d;f.mae_delta_current_minus_reference=d});
comp.relative_mae_improvement=-.1;
check(['误差上升','10.00%','+0.0020'],['误差下降']);
comp.relative_mae_improvement=null;
comp.fold_metrics_complete=false;
comp.fold_deltas[2].mae_delta_current_minus_reference=null;
comp.fold_deltas[2].current_mae=null;
check(['缺失'],['10.00%','没有折变差']);
comp.comparable=false;
comp.reason='<img src=x onerror=alert(0)>';
comp.relative_mae_improvement=.8;
rec.selection_action='select_research_candidate';
check(['无法比较'],['80.00%','推荐研究候选','<img']);
assert.equal(c.selected_candidate_id,'base');
assert.equal(calls,0);
"""
    result = subprocess.run([node, "-e", script], cwd=cwd, capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stderr
