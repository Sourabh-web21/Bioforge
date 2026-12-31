// Measured source-assay prediction and conditional flux are distinct tasks.
const root=document.querySelector('#production-workflow'),q=s=>root.querySelector(s);
const node=(tag,text)=>{const n=document.createElement(tag);n.textContent=text;return n;};
async function api(url,payload){const r=await fetch(url,payload?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)}:{});const body=await r.json();if(!r.ok)throw Error(body.error||'Request failed');return body;}
async function run(tool,args,button){
 const error=q('#production-error');error.hidden=true;button.disabled=true;
 try{
  const record=await api('/api/production-tool',{tool,arguments:args}),r=record.result,out=q('#production-output');out.replaceChildren();
  if(tool==='production_prediction'){
   out.append(node('h3',`${r.prediction.toFixed(2)} mg/L · source assay`),node('p',`Nominal 80% interval for profile mean: ${r.lower.toFixed(2)} to ${r.upper.toFixed(2)} mg/L.`),node('p',r.applicability));
   r.limitations.forEach(text=>out.append(node('p',text)));
  }else if(tool==='limonene_simulation'){
   out.append(node('h3',r.status==='optimal'?`${r.limonene_export.toFixed(5)} mmol/gDW/h`:`Solver status: ${r.status}`),node('p',r.scope));
   if(r.growth!==undefined)out.append(node('p',`Growth: ${r.growth.toFixed(5)} per hour. Numerical checks ${r.numerical_consistency.passed?'passed':'failed'}.`));
  }else if(tool==='retrieve_evidence'){
   out.append(node('h3','Retrieved evidence'),node('p',r.scope));
   if(!r.results.length)out.append(node('p','No matching evidence in the approved source index.'));
   r.results.forEach(item=>{const card=document.createElement('article');card.append(node('h4',item.title),node('p',item.text),node('p',item.semantic_scope),node('code',item.id));item.sources.forEach(source=>{if(source.url){const link=node('a',' Source');link.href=source.url;link.target='_blank';link.rel='noopener';card.append(link);}});out.append(card);});
  }else if(tool==='assess_claim'){
   out.append(node('h3',r.label.replaceAll('_',' ')),node('p',r.scope));
   r.matched_evidence.forEach(item=>out.append(node('p',`${item.id}: ${item.fact.predicate} = ${item.fact.value}. ${item.semantic_scope}`)));
  }else if(tool==='compare_routes'){
   out.append(node('h3','Routes at a common growth requirement'),node('p',`Every route retains at least ${r.common_growth_floor_per_h.toFixed(5)} growth per hour.`));
   r.route_conditions.forEach(item=>out.append(node('p',`${item.name}: ${item.status}${item.limonene_export_mmol_gDW_h===null?'':', export '+item.limonene_export_mmol_gDW_h.toFixed(5)+' mmol/gDW/h'}`)));
   out.append(node('p',r.independent_intervention_labels),node('p',r.FVA_scope));
  }else{
   out.append(node('h3','Source-backed limonene pathway'));
   const table=document.createElement('table');table.append(node('caption','Nine pathway functions with equations and evidence'));
   const head=document.createElement('thead'),header=document.createElement('tr');['Function','Equation','Evidence'].forEach(t=>header.append(node('th',t)));head.append(header);table.append(head);
   const body=document.createElement('tbody');r.records.forEach(row=>{const tr=document.createElement('tr');tr.append(node('td',row.enzyme),node('td',row.equation));const cell=document.createElement('td');row.sources.forEach(source=>{const link=node('a',source.role);link.href=source.url;link.target='_blank';link.rel='noopener';cell.append(link,document.createElement('br'));});tr.append(cell);body.append(tr);});table.append(body);out.append(table,node('p',r.scope),node('p',r.export_assumption));
  }
  const link=node('a','Download run and provenance');link.href='/api/download/'+record.id;link.className='secondary-button';out.append(link);out.dataset.runId=record.id;out.focus();document.dispatchEvent(new CustomEvent('bioforge:production-saved'));
 }catch(e){error.textContent=e.message;error.hidden=false;}finally{button.disabled=false;}
}
q('#production-form').addEventListener('submit',event=>{event.preventDefault();const values=Object.fromEntries([...q('#production-doses').querySelectorAll('select')].map(s=>[s.name,Number(s.value)]));values.model=q('#production-model').value;run('production_prediction',values,q('#production-predict'));});
q('#limonene-form').addEventListener('submit',event=>{event.preventDefault();if(!event.target.reportValidity())return;run('limonene_simulation',{glucose_cap:Number(q('#limonene-glucose').value),oxygen_cap:Number(q('#limonene-oxygen').value),growth_fraction:Number(q('#limonene-growth').value),parsimonious:true},q('#limonene-simulate'));});
q('#production-pathway').addEventListener('click',event=>run('pathway_evidence',{},event.currentTarget));
q('#evidence-search-form').addEventListener('submit',event=>{event.preventDefault();run('retrieve_evidence',{query:q('#evidence-query').value},q('#evidence-search'));});
q('#route-compare').addEventListener('click',event=>run('compare_routes',{},event.currentTarget));
q('#claim-check').addEventListener('click',event=>{
 const examples={
  cofactor:{subject:'BF_HMGR',predicate:'model_cofactor',value:'NADPH',citations:['rxn:BF_HMGR']},
  wrong_cofactor:{subject:'BF_HMGR',predicate:'model_cofactor',value:'NADH',citations:['rxn:BF_HMGR']},
  capacity:{subject:'calibration',predicate:'enzyme_capacity_mmol_gDW_h',value:100,citations:['limit:induction']}
 };run('assess_claim',examples[q('#claim-example').value],event.currentTarget);
});
api('/api/production').then(metadata=>{Object.entries(metadata.levels_uM).forEach(([name,levels])=>{const wrapper=document.createElement('div'),label=node('label',`${name} · µM`),select=document.createElement('select');select.id='production-'+name;select.name=name;label.htmlFor=select.id;levels.forEach(value=>{const option=node('option',String(value));option.value=value;select.append(option);});select.value=levels[1];wrapper.append(label,select);q('#production-doses').append(wrapper);});q('#production-predict').disabled=false;}).catch(e=>{q('#production-error').textContent=e.message;q('#production-error').hidden=false;});
