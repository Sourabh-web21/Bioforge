const $=selector=>document.querySelector(selector);
const state={metadata:null,evidence:null,network:null,lastRun:null,lastPrediction:null,history:[]};
const fmt=(x,d=4)=>x===null||x===undefined||!Number.isFinite(x)?'—':Number(x).toFixed(d);
const element=(tag,className,text)=>{const e=document.createElement(tag);if(className)e.className=className;if(text!==undefined)e.textContent=text;return e};
async function api(path,payload){const response=await fetch(path,payload===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});const data=await response.json();if(!response.ok)throw new Error(data.error||`Request failed (${response.status})`);return data}
function toast(message){const node=$('#toast');node.textContent=message;node.hidden=false;clearTimeout(toast.timer);toast.timer=setTimeout(()=>node.hidden=true,4000)}
function errorBox(id,error){const node=$(id);node.hidden=!error;node.textContent=error?.message||String(error||'')}
function downloadLink(id,run,format){const a=$(id);a.href=`/api/download/${run.id}${format?'?format='+format:''}`;a.classList.remove('disabled');a.setAttribute('aria-disabled','false')}
function navigate(){const requested=location.hash.slice(1)||'home';const page=['home','lab','team'].includes(requested)?requested:'home';document.querySelectorAll('.page').forEach(n=>n.classList.toggle('active',n.id==='page-'+page));document.querySelectorAll('.nav-item').forEach(n=>n.classList.toggle('active',n.dataset.page===page));document.querySelectorAll('.nav-item').forEach(n=>{if(n.dataset.page===page)n.setAttribute('aria-current','page');else n.removeAttribute('aria-current')});if(page==='lab'){requestAnimationFrame(()=>state.network?.resize());refreshHistory()}window.scrollTo({top:0,behavior:'instant'})}
window.addEventListener('hashchange',navigate);navigate();

function inspect(node){const panel=$('#node-inspector');panel.hidden=false;$('#node-kind').textContent=node.kind==='reaction'?'REACTION · MODEL ANNOTATION':'METABOLITE · MODEL STRUCTURE';$('#node-title').textContent=node.label;const content=$('#node-info');content.replaceChildren();if(node.kind==='reaction'){content.append(element('p',null,`${node.short} · Flux ${fmt(node.flux,6)} mmol/gDW/h`),element('p',null,`Bounds: ${node.lower} to ${node.upper}`),element('p',null,`Gene rule: ${node.gpr||'No annotated gene rule'}`),element('code',null,node.equation),element('p',null,'Model-supported prediction; enzyme activity is unverified.'))}else{content.append(element('p',null,`Identifier: ${node.id.slice(2)}`),element('p',null,`Compartment: ${node.compartment}`),element('p',null,'Presence in the network does not establish a measured concentration.'))}}
$('#close-inspector').addEventListener('click',()=>$('#node-inspector').hidden=true);
$('#reset-camera').addEventListener('click',()=>state.network?.reset());
$('#zoom-in').addEventListener('click',()=>state.network?.zoom(.8));
$('#zoom-out').addEventListener('click',()=>state.network?.zoom(1.25));
$('#toggle-motion').addEventListener('click',()=>{if(!state.network)return;state.network.running=!state.network.running;$('#toggle-motion').textContent=state.network.running?'Ⅱ':'▶';$('#toggle-motion').setAttribute('aria-label',state.network.running?'Pause visual animation':'Resume visual animation')});
$('#network-color').addEventListener('change',e=>state.network?.setColor(e.target.value));

function fillMetadata(metadata){state.metadata=metadata;$('#model-reactions').textContent=metadata.reactions.toLocaleString();$('#model-genes').textContent=metadata.genes.toLocaleString();const options=$('#knockout-options');metadata.knockout_options.forEach(g=>{const label=element('label','check-row');const input=document.createElement('input');input.type='checkbox';input.value=g.id;input.name='knockout';input.addEventListener('change',updateKnockoutCount);label.append(input,element('span',null,`${g.name} · ${g.id}`));options.append(label)});const container=$('#promoter-fields');Object.entries(metadata.promoter_options).forEach(([feature,choices],i)=>{const card=element('div','promoter-field');const label=element('label',null,metadata.promoter_genes[feature]);label.htmlFor=feature;label.append(element('small',null,`Slot ${i+1}`));const select=document.createElement('select');select.id=feature;select.name=feature;choices.forEach(choice=>{const option=document.createElement('option');option.value=choice;option.textContent='Promoter '+choice;select.append(option)});card.append(label,select);container.append(card)});$('#predictor-model').value=metadata.selected_predictor;updatePredictionPresentation();$('#run-prediction').disabled=false}
function updateKnockoutCount(){const n=document.querySelectorAll('input[name=knockout]:checked').length;$('#knockout-count').textContent=n?`${n} switched off`:'None switched off'; const count=n+Number($('#include-fva').checked);  updateSimulationPresentation()}
function syncEnvironment(){const oxygen=Number($('#oxygen').value);document.querySelectorAll('[data-oxygen]').forEach(b=>b.classList.toggle('selected',Number(b.dataset.oxygen)===oxygen));$('#glucose-range').value=$('#glucose').value;$('#growth-output').textContent=$('#growth-fraction').value+'%';const growthOnly=$('input[name=objective]:checked').value==='growth';$('#growth-fraction').disabled=growthOnly;$('#growth-fraction').style.opacity=growthOnly?'.4':'1';$('#growth-output').textContent=growthOnly?'Maximum':$('#growth-fraction').value+'%';
  $('#retention-control').hidden=growthOnly;
  $('#objective-explainer').textContent=growthOnly?'Find the maximum feasible biomass growth rate.':'Maximize tryptophan export while retaining a minimum fraction of maximum growth.';
  document.querySelectorAll('[data-oxygen]').forEach(b=>b.setAttribute('aria-pressed',String(b.classList.contains('selected'))));
  updateSimulationPresentation();
}
$('#glucose-range').addEventListener('input',e=>{$('#glucose').value=e.target.value;syncEnvironment()});$('#glucose').addEventListener('input',syncEnvironment);$('#oxygen').addEventListener('input',syncEnvironment);$('#growth-fraction').addEventListener('input',syncEnvironment);document.querySelectorAll('input[name=objective]').forEach(n=>n.addEventListener('change',syncEnvironment));document.querySelectorAll('[data-oxygen]').forEach(b=>b.addEventListener('click',()=>{$('#oxygen').value=b.dataset.oxygen;syncEnvironment()}));$('#reset-inputs').addEventListener('click',()=>{$('#simulation-form').reset();syncEnvironment();updateKnockoutCount();toast('Inputs reset. Run experiment to calculate the new scenario.')});
function simulationInputs(){return{glucose:Number($('#glucose').value),oxygen:Number($('#oxygen').value),growth_fraction:Number($('#growth-fraction').value)/100,objective:$('input[name=objective]:checked').value,gene_knockouts:[...document.querySelectorAll('input[name=knockout]:checked')].map(n=>n.value),include_fva:$('#include-fva').checked}}
function restoreInputs(inputs){$('#glucose').value=inputs.glucose;$('#oxygen').value=inputs.oxygen;$('#growth-fraction').value=inputs.growth_fraction*100;$(`input[name=objective][value=${inputs.objective}]`).checked=true;document.querySelectorAll('input[name=knockout]').forEach(n=>n.checked=inputs.gene_knockouts.includes(n.value));$('#include-fva').checked=inputs.include_fva;syncEnvironment();updateKnockoutCount()}
function simulationBusy(busy){const button=$('#run-simulation');button.disabled=busy;button.querySelector('span').textContent=busy?'Calculating your scenario…':'Run experiment';$('#run-status').textContent=busy?'Executing local model…':$('#run-status').textContent;$('#run-status').classList.toggle('running',busy);$('#network-status').textContent=busy?'Solving the selected conditions':$('#network-status').textContent}
async function simulate(){errorBox('#simulation-error',null);simulationBusy(true);try{const run=await api('/api/simulate',simulationInputs());showSimulation(run,true);await refreshHistory();toast(run.result.status==='optimal'?'Analysis saved to your notebook.':'Solver status saved. Review the result.')}catch(error){errorBox('#simulation-error',error);$('#run-status').textContent='Calculation failed';$('#network-status').textContent='Previous view retained · calculation failed';$('#network-empty').hidden=!!state.network?.graph}finally{simulationBusy(false)}}
$('#simulation-form').addEventListener('submit',e=>{e.preventDefault();if($('#simulation-form').reportValidity())simulate()});
function showSimulation(run,compare=false){const previous=state.lastRun;state.lastRun=run;const r=run.result;state.drift?.reflect({pace:0.4+Math.min((r.growth||0)/0.4,1)*1.8});const success=r.status==='optimal'&&r.growth!==undefined;$('#run-status').textContent=success?`Executed · ${fmt(r.seconds,2)} s · ${run.id.slice(0,8)}`:`Solver: ${r.status} · ${run.id.slice(0,8)}`;$('#growth-result').textContent=success?fmt(r.growth):'—';$('#product-result').textContent=success?fmt(r.tryptophan_export):'—';$('#uptake-result').textContent=success?fmt(r.glucose_uptake,2):'—';$('#growth-meter').style.width=success?`${Math.min(100,Math.max(0,100*r.growth/Math.max(r.max_growth,1e-9)))}%`:'0';$('#product-meter').style.width=success?`${Math.min(100,Math.max(0,100*r.tryptophan_export/Math.max(...r.envelope.map(x=>x.product_flux||0),1e-9)))}%`:'0';$('#uptake-meter').style.width=success?`${Math.min(100,100*r.glucose_uptake/Math.max(run.inputs.glucose,1e-9))}%`:'0';$('#scenario-explanation').textContent=r.explanation;const quality=$('#numeric-quality');quality.textContent=r.numerical_check?(r.numerical_check.passed?'Numerical constraints satisfied':'Numerical tolerance exceeded · inspect run record')+` · max residual ${r.numerical_check.max_abs_Sv.toExponential(1)}`:'No optimal solution · no numerical production claim';quality.classList.toggle('warning',!r.numerical_check?.passed);downloadLink('#download-run',run);if(success)downloadLink('#download-fluxes',run,'csv');else{$('#download-fluxes').removeAttribute('href');$('#download-fluxes').classList.add('disabled')}
  if(r.graph&&state.network){state.network.update(r.graph);$('#network-empty').hidden=true;$('#network-status').textContent=`Executed pFBA · ${r.graph.nodes.length} visible nodes · schematic layout`}else if(r.graph){$('#network-status').textContent=`Executed pFBA · 3D unavailable, results below`;$('#network-empty strong').textContent='3D is unavailable in this browser';$('#network-empty span').textContent='Your calculated results and full flux CSV are still available.'}else{$('#network-status').textContent=`No optimal solution · previous network is not current`;state.network?.disposeGraph();$('#network-empty').hidden=false;$('#network-empty strong').textContent='No optimal solution';$('#network-empty span').textContent='Review your conditions or try a different scenario.'}$('#node-inspector').hidden=true;drawEnvelope(r.envelope||[]);showFva(r);fillReactionPicker(r.graph);presentSimulation(run,compare?previous:null);updateSimulationPresentation();if(run.inputs.include_fva)$('#analysis-details').open=true}
function drawEnvelope(rows){
  const root=$('#envelope-chart');
  root.replaceChildren();
  const body=$('#envelope-values');
  body.replaceChildren();
  rows.forEach(row=>{
    const tr=element('tr');
    tr.append(element('td',null,fmt(row.minimum_growth,5)),element('td',null,fmt(row.product_flux,5)),element('td',null,row.status));
    body.append(tr);
  });
  const valid=rows.filter(row=>row.status==='optimal'&&row.product_flux!==null);
  if(!valid.length){root.textContent='No optimal production envelope is available for these conditions.';return}
  const ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg');
  svg.setAttribute('viewBox','0 0 560 245');
  svg.setAttribute('role','img');
  svg.setAttribute('aria-label','Calculated production envelope: minimum growth versus maximum tryptophan export. Exact values are available below.');
  const make=(tag,attrs,text)=>{
    const node=document.createElementNS(ns,tag);
    Object.entries(attrs).forEach(([key,value])=>node.setAttribute(key,value));
    if(text!==undefined)node.textContent=text;
    svg.append(node);
    return node;
  };
  const W=470,H=173,L=62,T=26;
  const xmax=Math.max(...rows.map(row=>row.minimum_growth),.00001);
  const ymax=Math.max(...valid.map(row=>row.product_flux),.00001)*1.1;
  const x=value=>L+W*value/xmax,y=value=>T+H-H*value/ymax;
  for(let i=0;i<=4;i++){
    const yy=T+H*i/4,xx=L+W*i/4;
    make('line',{x1:L,y1:yy,x2:L+W,y2:yy,stroke:'#cedbcb','stroke-dasharray':'3 4'});
    make('text',{x:L-10,y:yy+4,'text-anchor':'end'},fmt(ymax*(1-i/4),3));
    make('text',{x:xx,y:T+H+18,'text-anchor':'middle'},fmt(xmax*i/4,3));
  }
  make('text',{x:L,y:13},'Tryptophan export (mmol/gDW/h)');
  make('text',{x:L+W/2,y:238,'text-anchor':'middle'},'Minimum growth retained (1/h)');
  // Draw consecutive optimal segments only, so failed points create visible gaps.
  let segment=[];
  function drawSegment(){
    if(segment.length>1){
      const points=segment.map(row=>`${x(row.minimum_growth)},${y(row.product_flux)}`).join(' ');
      make('polyline',{points,stroke:'#426d49','stroke-width':'2.5',fill:'none','stroke-linejoin':'round'});
    }
    segment=[];
  }
  rows.forEach(row=>{
    if(row.status==='optimal'&&row.product_flux!==null)segment.push(row);
    else drawSegment();
  });
  drawSegment();
  valid.forEach(row=>{
    const circle=make('circle',{cx:x(row.minimum_growth),cy:y(row.product_flux),r:4,fill:'#426d49',stroke:'#fff','stroke-width':1.5});
    const title=document.createElementNS(ns,'title');
    title.textContent=`Growth >= ${row.minimum_growth.toFixed(5)} 1/h; export ${row.product_flux.toFixed(5)} mmol/gDW/h`;
    circle.append(title);
  });
  root.append(svg);
  if(valid.length<rows.length)root.append(element('p','chart-footnote',`${rows.length-valid.length} nonoptimal or infeasible point(s). See the exact values for solver status.`));
}

$('#prediction-form').addEventListener('submit',async e=>{e.preventDefault();errorBox('#prediction-error',null);if(!state.metadata)return;const button=$('#run-prediction');button.disabled=true;button.querySelector('span').textContent='Reading the frozen predictor…';try{const payload={model:$('#predictor-model').value};Object.keys(state.metadata.promoter_options).forEach(k=>payload[k]=$('#'+k).value);const run=await api('/api/predict',payload);showPrediction(run);await refreshHistory();toast('Prediction saved. Experimental validation remains pending.')}catch(error){errorBox('#prediction-error',error)}finally{button.disabled=false;button.querySelector('span').textContent='Predict the signal'}});
function showPrediction(run){state.lastPrediction=run;state.drift?.reflect({glow:Math.min((run.result.prediction||0)/260,1)});updatePredictionPresentation();const r=run.result;$('#prediction-result').textContent=fmt(r.prediction,2);const root=$('#prediction-interval');root.replaceChildren(element('span',null,'80% prediction interval (nominal)'));const visual=element('div','interval-visual');visual.append(element('div','interval-band'),element('div','interval-point'));const labels=element('div','interval-labels');labels.append(element('span',null,`${fmt(r.lower,2)} AU/h`),element('span',null,`${fmt(r.upper,2)} AU/h`));root.append(visual,labels);$('#prediction-explanation').textContent=r.explanation;downloadLink('#download-prediction',run)}

function fillEvidence(data){state.evidence=data;const stats=$('#evidence-stats');[[data.audit.genotypes,'distinct promoter designs'],[data.audit.split_groups.development,'development groups'],[data.audit.split_groups.calibration,'calibration groups'],[data.audit.split_groups.final_test,'final-test groups']].forEach(([v,label])=>{const card=element('div','evidence-stat');card.append(element('strong',null,v),element('span',null,label));stats.append(card)});const body=$('#metrics-body');Object.entries(data.metrics.results).forEach(([name,r])=>{const row=document.createElement('tr');const nameCell=element('td',null,name==='trees'?'Tree ensemble':name==='ridge'?'Ridge regression':'Mean baseline');if(name===data.metrics.selected_before_scoring)nameCell.append(element('small',null,'Development-selected'));row.append(nameCell,element('td',null,fmt(r.mae,2)),element('td',null,fmt(r.rmse,2)),element('td',null,fmt(r.coverage*100,1)+'%'));body.append(row)});const findings=$('#quality-findings');[[data.quality.blocked_in_supplied_medium,'Blocked reactions in supplied medium'],[data.balance.imbalanced_assessable,'Balance discrepancies, including pseudoreactions'],[data.balance.unassessable,'Reactions with unassessable formulas'],[`${data.memote.counts.passed} / ${data.memote.counts.failed}`,'Selected MEMOTE checks passed / failed'],['0.0','ATP generation in the explicit closed-boundary screen']].forEach(([v,label])=>{const row=element('div','quality-row');row.append(element('span',null,label),element('strong',null,v));findings.append(row)});const datasetBody=$('#dataset-body');const ordered=[...data.datasets].sort((a,b)=>Number(b.dataset_id==='ZP-RAW')-Number(a.dataset_id==='ZP-RAW')||Number(b.dataset_id==='YEAST76')-Number(a.dataset_id==='YEAST76')||Number(b.dataset_id==='ZP-TITER6')-Number(a.dataset_id==='ZP-TITER6'));ordered.forEach(d=>{const row=document.createElement('tr');const name=element('td',null,d.dataset_id);name.append(element('small',null,d.exact_title));const reason=element('td');reason.append(element('strong',null,d.decision),document.createTextNode(d.reason||''));row.append(name,element('td',null,d.role||'Unassigned'),reason);datasetBody.append(row)});const expand=element('button','expand-datasets',`Show all ${ordered.length} resource decisions ↓`);expand.addEventListener('click',()=>{const t=$('.dataset-table');t.classList.toggle('expanded');expand.textContent=t.classList.contains('expanded')?'Show fewer decisions ↑':`Show all ${ordered.length} resource decisions ↓`});$('.dataset-table').parentElement.after(expand)}

async function refreshHistory(){try{const runs=await api('/api/history');state.history=runs;const total=$('#notebook-total');if(total)total.textContent=runs.length+' saved';const list=$('#history-list');list.replaceChildren();if(!runs.length){const empty=element('div','empty-state');empty.append(element('strong',null,'An open page, ready for discovery.'),element('p',null,'Run a metabolic analysis or a reporter prediction to start your notebook.'));list.append(empty)}runs.forEach(run=>{const b=element('button','history-item');const icon=document.createElementNS('http://www.w3.org/2000/svg','svg');const use=document.createElementNS('http://www.w3.org/2000/svg','use');use.setAttribute('href',run.kind==='simulation'?'#i-flask':'#i-spark');icon.append(use);const info=element('div');const title=run.kind==='simulation'?`${run.inputs.objective==='growth'?'Growth':'Product'} · glucose ${run.inputs.glucose} · oxygen ${run.inputs.oxygen}`:run.kind==='prediction'?`Reporter · ${run.inputs.model} · ${run.inputs.p1}_${run.inputs.p2}_${run.inputs.p3}_${run.inputs.p4}_${run.inputs.p5}`:run.kind==='production_tool'?`E. coli - ${run.inputs.tool.replaceAll('_',' ')}`:'Failed scientific tool';info.append(element('strong',null,title),element('small',null,`${new Date(run.created_utc).toLocaleString()} · ${run.id.slice(0,8)}`));b.append(icon,info,element('span','history-status',run.status));b.addEventListener('click',()=>{document.querySelectorAll('.history-item').forEach(n=>n.classList.remove('selected'));b.classList.add('selected');loadHistoryDetail(run.id)});list.append(b)});return runs}catch(error){toast('Notebook could not be loaded: '+error.message);return[]}}
$('#refresh-history').addEventListener('click',refreshHistory);
async function loadHistoryDetail(id){try{const run=await api('/api/run/'+id);const panel=$('#history-detail');panel.replaceChildren();if(run.kind==='production_tool'){panel.append(element('h3',null,'E. coli - '+run.inputs.tool.replaceAll('_',' ')),element('p',null,run.result.scope||run.result.applicability||'Executed source-backed pathway tool'));const details=element('pre');details.textContent=JSON.stringify({inputs:run.inputs,claims:run.result.claims,verification_scope:run.result.verification_scope},null,2);details.style.whiteSpace='pre-wrap';details.style.overflowWrap='anywhere';panel.append(details);const link=element('a','secondary-button','Download JSON and provenance');link.href='/api/download/'+id;panel.append(link);return;}panel.append(element('h3',null,run.kind==='simulation'?'Metabolic scenario':run.kind==='prediction'?'Reporter prediction':'Failed tool'),element('p',null,run.result.explanation||run.result.error));const grid=element('div','detail-data');const cells=run.kind==='simulation'?[[run.inputs.glucose,'Glucose cap · mmol/gDW/h'],[run.inputs.oxygen,'Oxygen cap · mmol/gDW/h'],[fmt(run.result.growth),'Growth · 1/h'],[fmt(run.result.tryptophan_export),'Tryptophan export · mmol/gDW/h']]:[[run.inputs.model||'—','Frozen predictor'],[fmt(run.result.prediction,2),'Reporter slope · AU/h'],[fmt(run.result.lower,2),'80% interval lower · AU/h'],[fmt(run.result.upper,2),'80% interval upper · AU/h']];cells.forEach(([value,label])=>{const cell=element('div');cell.append(element('span',null,label),element('strong',null,value));grid.append(cell)});panel.append(grid,element('p',null,`Scientific status: ${run.scientific_status}`));const provenance=element('details','detail-panel');provenance.dataset.detailPanel='';provenance.open=document.body.dataset.view==='detailed';provenance.append(element('summary',null,'Technical record and hashes'),element('p',null,'Model or checkpoint SHA-256'),element('code','hash-code',run.result.model_sha256||run.result.checkpoint_sha256||'Not applicable'),element('p',null,'Application source SHA-256'),element('code','hash-code',run.ui_source_sha256));panel.append(provenance);const actions=element('div','run-detail-actions');const download=element('a','secondary-button','Download JSON');download.href='/api/download/'+id;actions.append(download);if(['simulation','prediction'].includes(run.kind)){const load=element('button','secondary-button','Open this exploration →');load.addEventListener('click',()=>{location.hash='lab';$(run.kind==='simulation'?'#page-lab':'#page-predictor').scrollIntoView({block:'start'});if(run.kind==='simulation'){restoreInputs(run.inputs);document.dispatchEvent(new CustomEvent('bioforge:steps-filled'));showSimulation(run)}else{Object.keys(state.metadata.promoter_options).forEach(k=>$('#'+k).value=run.inputs[k]);$('#predictor-model').value=run.inputs.model;showPrediction(run)}toast('Loaded recorded results. No new calculation was run.')});actions.append(load)}panel.append(actions)}catch(error){toast(error.message)}}

async function boot(){try{const networkModule=import('/network.js').then(({NetworkView})=>{try{state.network=new NetworkView($('#network-canvas'),inspect)}catch(error){console.warn('3D unavailable:',error.message);toast('3D graphics unavailable; scientific tools remain usable.')}}).catch(error=>console.warn(error));const [metadata,data]=await Promise.all([api('/api/metadata'),api('/api/evidence')]);fillMetadata(metadata);fillEvidence(data);await networkModule;const runs=await refreshHistory();const previous=runs.find(r=>r.kind==='simulation'&&r.status==='optimal');if(previous){const run=await api('/api/run/'+previous.id);restoreInputs(run.inputs);showSimulation(run)}else await simulate();$('#run-simulation').disabled=false;syncEnvironment();window.bioforgeReady=true}catch(error){toast('Something went wrong reaching the local tools. Reload the page to try again.');errorBox('#simulation-error',error);$('#network-empty strong').textContent='Workspace could not finish loading';$('#network-empty span').textContent='Check that the local server and saved model artifacts are available.'}}
boot();

function showFva(result){
 const root=$('#fva-result');root.replaceChildren();root.hidden=!result.fva&&!result.fva_error;
 if(result.fva_error){root.append(element('p',null,'FVA did not complete: '+result.fva_error));return}
 if(!result.fva)return;
 root.append(element('h3',null,'Alternative feasible exchange rates'));
 const table=document.createElement('table');const head=document.createElement('thead');const titles=document.createElement('tr');['Exchange','Minimum','Maximum'].forEach(t=>titles.append(element('th',null,t)));head.append(titles);const body=document.createElement('tbody');const labels={r_1912:'Tryptophan',r_1714:'Glucose',r_1992:'Oxygen'};
 result.fva.forEach(r=>{const row=document.createElement('tr');row.append(element('td',null,labels[r.reaction]||r.reaction),element('td',null,fmt(r.minimum,5)),element('td',null,fmt(r.maximum,5)));body.append(row)});table.append(head,body);root.append(table,element('p',null,'mmol/gDW/h · Negative exchange means uptake. Ranges retain 99% of the objective and are not statistical confidence intervals.'));
}

function fillReactionPicker(graph){
 const picker=$('#reaction-inspector');picker.replaceChildren();const placeholder=document.createElement('option');placeholder.value='';placeholder.textContent='Inspect a reaction…';picker.append(placeholder);picker.disabled=!graph;
 if(graph)graph.nodes.filter(n=>n.kind==='reaction').forEach(n=>{const option=document.createElement('option');option.value=n.id;option.textContent=n.short+' · '+n.label;picker.append(option)});
}
$('#reaction-inspector').addEventListener('change',event=>{const node=state.lastRun?.result.graph?.nodes.find(n=>n.id===event.target.value);if(node)inspect(node)});
document.addEventListener('bioforge:example',()=>{location.hash='lab';restoreInputs({glucose:1,oxygen:10,growth_fraction:.5,objective:'tryptophan',gene_knockouts:[],include_fva:false});document.dispatchEvent(new CustomEvent('bioforge:steps-filled'));toast('Settings loaded. Run it when you are ready.')});

const defaultScenario={glucose:1,oxygen:10,growth_fraction:.5,objective:'tryptophan',gene_knockouts:[],include_fva:false};
const exampleScenarios={
  balanced:defaultScenario,
  'more-sugar':{...defaultScenario,glucose:2},
  growth:{...defaultScenario,objective:'growth'}
};
function sameInputs(first,second){
  if(!first||!second)return false;
  return Object.entries(first).every(([key,value])=>{
    const other=second[key];
    return Array.isArray(value)?Array.isArray(other)&&JSON.stringify([...value].sort())===JSON.stringify([...other].sort()):value===other;
  });
}
function updateSimulationPresentation(){
  const inputs=simulationInputs();
  const valid=$('#simulation-form').checkValidity();
  const stale=Boolean(state.lastRun&&(!valid||!sameInputs(inputs,state.lastRun.inputs)));
  $('#simulation-stale').hidden=!stale;
  document.querySelectorAll('[data-example]').forEach(button=>{
    button.setAttribute('aria-pressed',String(valid&&sameInputs(inputs,exampleScenarios[button.dataset.example])));
  });
}
function presentSimulation(run,previous){
  const result=run.result;
  const success=result.status==='optimal'&&Number.isFinite(result.growth);
  const comparison=$('#scenario-comparison');
  comparison.hidden=true;
  const conditions=$('#result-conditions');
  conditions.hidden=false;
  const inputs=run.inputs;
  conditions.textContent=`Run settings: glucose cap ${inputs.glucose}, oxygen cap ${inputs.oxygen} mmol/gDW/h · ${inputs.objective==='growth'?'maximum growth':fmt(inputs.growth_fraction*100,0)+'% minimum growth'} · ${inputs.gene_knockouts.length} knockout(s)`;
  if(!success){
    $('#plain-result-title').textContent='No optimal solution for these settings';
    $('#plain-result-summary').textContent=result.explanation||'Review the model constraints and try another set of conditions.';
    $('#growth-description').textContent='Calculated biomass growth rate.';
    $('#product-description').textContent='Steady-state export rate of the amino acid.';
    $('#uptake-description').textContent='Calculated glucose uptake rate.';
    return;
  }
  const growthPercent=result.max_growth>1e-9?100*result.growth/result.max_growth:null;
  $('#plain-result-title').textContent=run.inputs.objective==='growth'?'Maximum growth calculated':'Production and growth calculated';
  $('#plain-result-summary').textContent=run.inputs.objective==='growth'
    ?'The model found the highest feasible growth rate under the selected conditions. Tryptophan export is the rate in that solution.'
    :'The model maximized tryptophan export while meeting your minimum growth requirement.';
  $('#growth-description').textContent=growthPercent===null?'Calculated biomass growth rate.':`${fmt(growthPercent,1)}% of maximum feasible growth under these conditions.`;
  const maxExport=Math.max(...(result.envelope||[]).filter(row=>row.status==='optimal').map(row=>row.product_flux),0);
  $('#product-description').textContent=maxExport>1e-9?`${fmt(100*result.tryptophan_export/maxExport,1)}% of the highest export rate in the calculated envelope.`:'Steady-state export rate of the amino acid.';
  $('#uptake-description').textContent=`Calculated uptake out of the ${run.inputs.glucose} mmol/gDW/h permitted.`;
  if(previous?.result.status==='optimal'&&!sameInputs(run.inputs,previous.inputs)){
    const delta=(value,digits)=>`${value>0?'+':''}${fmt(value,digits)}`;
    comparison.replaceChildren(element('strong',null,'Change from the previous simulation'),element('p',null,`Growth ${delta(result.growth-previous.result.growth,4)} 1/h · Tryptophan export ${delta(result.tryptophan_export-previous.result.tryptophan_export,4)} mmol/gDW/h`),element('p',null,`Previous run ${previous.id.slice(0,8)}; compare the saved settings in the notebook.`));
    comparison.hidden=false;
  }
}

function openSection(id){
  const section=document.getElementById(id);
  if(section instanceof HTMLDetailsElement)section.open=true;
  section.scrollIntoView({block:'start',behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});
}
document.querySelectorAll('[data-example]').forEach(button=>button.addEventListener('click',()=>{
  restoreInputs(exampleScenarios[button.dataset.example]);
  document.dispatchEvent(new CustomEvent('bioforge:steps-filled'));
  toast('Settings loaded. Run it when you are ready.');
}));
document.querySelectorAll('[data-open-section]').forEach(button=>button.addEventListener('click',()=>openSection(button.dataset.openSection)));
$('#show-network').addEventListener('click',()=>openSection('reaction-map'));
$('#show-analysis-details').addEventListener('click',()=>openSection('analysis-details'));
$('#include-fva').addEventListener('change',updateKnockoutCount);

function updatePredictionPresentation(){
  const model=$('#predictor-model');
  $('#selected-model-label').textContent=model.options[model.selectedIndex]?.textContent.split(' · ')[0]||'Select model';
  if(!state.metadata)return;
  const inputs={model:model.value};
  Object.keys(state.metadata.promoter_options).forEach(key=>inputs[key]=$('#'+key).value);
  $('#prediction-stale').hidden=!state.lastPrediction||sameInputs(inputs,state.lastPrediction.inputs);
}
$('#prediction-form').addEventListener('change',updatePredictionPresentation);
$('#prediction-example').addEventListener('click',()=>{
  if(!state.metadata)return;
  Object.keys(state.metadata.promoter_options).forEach(key=>$('#'+key).selectedIndex=0);
  $('#predictor-model').value=state.metadata.selected_predictor;
  updatePredictionPresentation();
  toast('Example design loaded. Predict the signal when ready.');
});
$('#prediction-change-one').addEventListener('click',()=>{
  if(!state.metadata)return;
  const select=$('#'+Object.keys(state.metadata.promoter_options)[0]);
  select.selectedIndex=(select.selectedIndex+1)%select.options.length;
  updatePredictionPresentation();
  select.focus();
});
// One layout for everyone now that the Lab walks through its own steps.
document.body.dataset.view='detailed';

// The cell behind the Home story, and the network in the footer. Both are decoration:
// if WebGL is missing the page keeps every word and control it had.
const cellTip=$('#cell-tip');
function showPartTip(part,x,y){
  if(!cellTip)return;
  if(!part){cellTip.hidden=true;return}
  cellTip.replaceChildren(element('strong',null,part.name),element('span',null,part.tip));
  cellTip.hidden=false;
  const box=cellTip.getBoundingClientRect();
  cellTip.style.left=Math.min(Math.max(x+16,12),innerWidth-box.width-12)+'px';
  cellTip.style.top=Math.min(y+16,innerHeight-box.height-12)+'px';
}
if($('#cell-canvas')){
  import('/home3d.js').then(({CellScene})=>{state.cell=new CellScene($('#cell-canvas'),showPartTip)})
    .catch(error=>console.warn('Home 3D unavailable:',error.message));
}
if($('#footer-web')){
  import('/footer3d.js').then(({FooterWeb})=>{state.footerWeb=new FooterWeb($('#footer-web'))})
    .catch(error=>console.warn('Footer 3D unavailable:',error.message));
}

// Home scenes run edge to edge, so they cancel whatever padding the layout gives <main>.
const mainRegion=$('#main-content');
function syncBleed(){
  const box=getComputedStyle(mainRegion);
  document.documentElement.style.setProperty('--bleed',box.paddingLeft);
  document.documentElement.style.setProperty('--bleed-top',box.paddingTop);
}
syncBleed();addEventListener('resize',syncBleed,{passive:true});

// Scroll position drives --p (0 to 1) on each Home scene; the CSS decides what moves.
const scenes=[...document.querySelectorAll('[data-scene]')];
const reveals=[...document.querySelectorAll('.reveal')];
const stillMotion=matchMedia('(prefers-reduced-motion: reduce)');

const homePage=$('#page-home');
function paintScenes(){
  for(const scene of scenes){
    const box=scene.getBoundingClientRect();
    if(box.bottom<0||box.top>innerHeight*1.4){continue}
    const progress=Math.min(Math.max(1-box.top/Math.max(innerHeight,1),0),1);
    scene.style.setProperty('--p',progress.toFixed(3));
  }
  if(state.cell&&homePage?.classList.contains('active')){
    // How far the reader has come through the whole story, 0 to 1.
    const box=homePage.getBoundingClientRect();
    const travelled=-box.top/Math.max(box.height-innerHeight,1);
    state.cell.setProgress(Math.min(travelled*2.4,1));
  }
}
function showNearby(){
  for(const node of reveals){
    if(node.closest('.page.active')&&node.getBoundingClientRect().top<innerHeight)node.classList.add('shown');
  }
}

if(stillMotion.matches||!('IntersectionObserver' in window)){
  scenes.forEach(scene=>scene.style.setProperty('--p','1'));
  reveals.forEach(node=>node.classList.add('shown'));
}else{
  let pending=false;
  const schedule=()=>{if(pending)return;pending=true;requestAnimationFrame(()=>{pending=false;paintScenes()})};
  addEventListener('scroll',schedule,{passive:true});
  addEventListener('resize',schedule,{passive:true});
  const observer=new IntersectionObserver(entries=>entries.forEach(entry=>{if(entry.isIntersecting){entry.target.classList.add('shown');observer.unobserve(entry.target)}}),{rootMargin:'0px 0px -8% 0px',threshold:.05});
  reveals.forEach(node=>observer.observe(node));
  // A page that was display:none has no layout, so re-measure once it becomes visible.
  addEventListener('hashchange',()=>setTimeout(()=>{paintScenes();showNearby()},60));
  paintScenes();showNearby();
}

// The Lab asks for one thing at a time; every control and API call is unchanged.
const steps=[...document.querySelectorAll('.wizard-step')];
if(steps.length){
  const rail=[...document.querySelectorAll('[data-rail]')];
  const back=$('#wizard-back'),next=$('#wizard-next'),summary=$('#wizard-summary');
  let at=0;
  function describeChoices(){
    const objective=$('input[name="objective"]:checked')?.value==='growth'?'grow as fast as it can':'make as much tryptophan as it can';
    const off=document.querySelectorAll('#knockout-options input:checked').length;
    summary.textContent=`Sugar ${$('#glucose').value}, oxygen ${$('#oxygen').value}. The cell should ${objective}`
      +(off?`, with ${off} gene${off>1?'s':''} switched off.`:'.');
  }
  function showStep(index){
    at=Math.min(Math.max(index,0),steps.length-1);
    steps.forEach((step,i)=>{step.hidden=i!==at;step.classList.toggle('current',i===at)});
    rail.forEach((item,i)=>{item.classList.toggle('at',i===at);item.classList.toggle('done',i<at)});
    back.disabled=at===0;
    next.hidden=at===steps.length-1;
    if(at===steps.length-1)describeChoices();
  }
  back.addEventListener('click',()=>showStep(at-1));
  next.addEventListener('click',()=>showStep(at+1));
  // An example or a saved run fills every step, so jump to the end.
  document.addEventListener('bioforge:steps-filled',()=>showStep(steps.length-1));
  showStep(0);
}

// The cells drifting behind the Lab and the Team.
if($('#drift-canvas')){
  import('/drift3d.js').then(({DriftScene})=>{state.drift=new DriftScene($('#drift-canvas'))})
    .catch(error=>console.warn('Background 3D unavailable:',error.message));
}

document.addEventListener("bioforge:production-saved",()=>refreshHistory());
