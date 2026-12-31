"""Typed scientific tools for the local interface. No training or final-label access."""
from __future__ import annotations
import datetime,hashlib,importlib.metadata,json,math,pathlib,platform,threading,time,uuid
from typing import Literal
import cobra
import joblib
import numpy as np
import pandas as pd
from cobra.flux_analysis import pfba,flux_variability_analysis
from cobra.util.array import create_stoichiometric_matrix
from cobra.util.solver import linear_reaction_coefficients
from pydantic import BaseModel,ConfigDict,Field,model_validator

ROOT=pathlib.Path(__file__).resolve().parents[1]
RESULTS=ROOT/'results'
RUNS=ROOT/'runs/ui'
FEATURES=['p1','p2','p3','p4','p5']
MODEL_LOCK=threading.RLock()

def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def source_hash():return hashlib.sha256(b''.join(p.read_bytes() for p in sorted(pathlib.Path(__file__).parent.glob('*.py')))).hexdigest()

class SimulationInput(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)
    glucose:float=Field(default=1,ge=0,le=20,allow_inf_nan=False)
    oxygen:float=Field(default=10,ge=0,le=1000,allow_inf_nan=False)
    growth_fraction:float=Field(default=.5,ge=0,le=1,allow_inf_nan=False)
    objective:Literal['growth','tryptophan']='tryptophan'
    gene_knockouts:list[str]=Field(default_factory=list,max_length=5)
    include_fva:bool=False
    @model_validator(mode='after')
    def unique_genes(self):
        if len(set(self.gene_knockouts))!=len(self.gene_knockouts):raise ValueError('Duplicate knockout genes')
        return self

class PredictionInput(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)
    p1:str; p2:str; p3:str; p4:str; p5:str
    model:Literal['trees','ridge','mean']='trees'

class Workbench:
    def production_metadata(self):
        from bioforge.workflow import LEVELS
        return dict(organism='E. coli MG1655-derived Marionette',product='Limonene',levels_uM=LEVELS,
                    models=['trees','ridge','mean'],selected_model='trees',
                    concentration_scope='Source assay concentration at 48 h; profile means, one construct and one study.',
                    simulation_scope='Conditional parent-derived flux; not experimentally calibrated.',
                    blocked=['Mechanistic concentration accuracy','Hybrid validation','Independent-study and prospective production validation'])
    def production_tool(self,payload):
        from bioforge.m5 import execute
        with MODEL_LOCK:
            executed=execute(payload)
            result=dict(executed['result'],tool=executed['tool'],claims=executed['claims'],verification_scope=executed['verification_scope'],implementation_hashes=executed.get('implementation_hashes'))
            return self.save('production_tool',{'tool':executed['tool'],'arguments':executed['arguments']},result)
    def __init__(self,run_directory=None):
        self.run_directory=pathlib.Path(run_directory) if run_directory else RUNS
        self.run_directory.mkdir(parents=True,exist_ok=True)
        self._base=None;self._estimators={};self._model_sha=None
    def model(self):
        if self._base is None:
            path=RESULTS/'yeast_model.xml';expected=read(RESULTS/'artifact_manifest.json').get('results/yeast_model.xml')
            self._model_sha=sha(path)
            if not expected or self._model_sha!=expected:raise ValueError('Metabolic model differs from its recorded artifact hash')
            self._base=cobra.io.read_sbml_model(str(path));self._base.solver='glpk';self._base.solver.configuration.timeout=10
        elif sha(RESULTS/'yeast_model.xml')!=self._model_sha:raise ValueError('Metabolic model changed during this session')
        return self._base
    def estimator(self,kind):
        if kind not in ['trees','ridge','mean']:raise ValueError('Unknown predictor')
        frozen=read(RESULTS/'frozen_training.json');path=RESULTS/'checkpoints'/f'{kind}.joblib'
        if sha(path)!=frozen['checkpoint_hashes'][path.name]:raise ValueError('Checkpoint hash mismatch')
        if kind not in self._estimators:self._estimators[kind]=joblib.load(path)
        return self._estimators[kind]
    def save(self,kind,inputs,result):
        run_id=uuid.uuid4().hex
        record=dict(id=run_id,kind=kind,created_utc=utc(),inputs=inputs,result=result,ui_source_sha256=source_hash(),scientific_status='computational result; no physical experiment',software={k:importlib.metadata.version(k) for k in ['cobra','numpy','scikit-learn','pandas']},python=platform.python_version())
        body=json.dumps(record,indent=2,allow_nan=False)
        with (self.run_directory/f'{run_id}.json').open('x',encoding='utf-8') as handle:handle.write(body)
        return record
    def history(self):
        records=[]
        for path in self.run_directory.glob('*.json'):
            r=read(path);records.append(dict(id=r['id'],kind=r['kind'],created_utc=r['created_utc'],inputs=r['inputs'],status=r['result'].get('status','unknown'),sha256=sha(path)))
        return sorted(records,key=lambda x:x['created_utc'],reverse=True)[:100]
    def get_run(self,run_id):
        if len(run_id)!=32 or any(c not in '0123456789abcdef' for c in run_id):raise ValueError('Invalid run identifier')
        path=self.run_directory/f'{run_id}.json'
        if not path.exists():raise FileNotFoundError('Run not found')
        return read(path)
    def metadata(self):
        with MODEL_LOCK:
            m=self.model();e=self.estimator('trees')
            options={f:list(e['encode'].categories_[i]) for i,f in enumerate(FEATURES)}
            selected={'YKR097W':'PCK1','YLR354C':'TAL1','YPR074C':'TKL1','YAL038W':'CDC19','YGR240C':'PFK1'}
            genes=[dict(id=g,name=selected[g],reactions=len(m.genes.get_by_id(g).reactions)) for g in selected if g in m.genes]
            return dict(organism='Saccharomyces cerevisiae',model='Study-supplied yeast 7.6',reactions=len(m.reactions),metabolites=len(m.metabolites),genes=len(m.genes),model_sha256=self._model_sha,promoter_options=options,promoter_genes=dict(zip(FEATURES,['PCK1','TAL1','TKL1','CDC19','PFK1'])),knockout_options=genes,selected_predictor=read(RESULTS/'frozen_training.json')['winner'],limits={'glucose':[0,20],'oxygen':[0,1000],'growth_fraction':[0,1]},default_inputs=SimulationInput().model_dump(),claim='Metabolic calculations and reporter predictions are separate tasks. The E. coli limonene predictor is available in its separate study-specific workflow.')
    def simulation(self,payload):
        inputs=SimulationInput.model_validate(payload);start=time.perf_counter()
        with MODEL_LOCK:
            base=self.model();allowed={g['id'] for g in self.metadata()['knockout_options']}
            if not set(inputs.gene_knockouts)<=allowed:raise ValueError('Knockout gene is not in the supported study-gene allowlist')
            initial_bounds=[r.bounds for r in base.reactions]
            m=base.copy();m.solver.configuration.timeout=10
            m.reactions.get_by_id('r_1714').lower_bound=-inputs.glucose
            m.reactions.get_by_id('r_1992').lower_bound=-inputs.oxygen
            for gene in inputs.gene_knockouts:m.genes.get_by_id(gene).knock_out()
            weights={r.id:float(c) for r,c in linear_reaction_coefficients(m).items()};growth_expression=m.objective.expression
            best=m.optimize(); result={'status':best.status,'model_sha256':self._model_sha,'units':{'growth':'1/h','flux':'mmol/gDW/h'},'evidence':'model-supported prediction','model_limitations':['Generic yeast reconstruction and supplied medium; not matched to a specific experimental clone.','Known blocked reactions, balance discrepancies and incomplete chemical annotations remain.','The steady-state calculation does not determine fermentation titer.']}
            if best.status=='optimal':
                max_growth=float(best.objective_value)
                with m:
                    if inputs.objective=='tryptophan':
                        m.add_cons_vars(m.problem.Constraint(growth_expression,lb=max_growth*inputs.growth_fraction,name='UI_minimum_growth'))
                        m.objective=m.reactions.get_by_id('r_1912')
                    primary=m.optimize()
                    result['status']=primary.status
                    if primary.status=='optimal':
                        # Do not report pFBA's secondary objective as product or growth.
                        solution=pfba(m)
                        flux=solution.fluxes
                        growth=float(sum(c*flux[r] for r,c in weights.items()))
                        residual=float(np.abs(create_stoichiometric_matrix(m)@flux.reindex([r.id for r in m.reactions]).to_numpy()).max())
                        bound_excess=float(max(max(r.lower_bound-flux[r.id],flux[r.id]-r.upper_bound,0) for r in m.reactions))
                        result.update(growth=growth,max_growth=max_growth,tryptophan_export=float(flux['r_1912']),glucose_uptake=float(-flux['r_1714']),oxygen_uptake=float(-flux['r_1992']),minimum_growth=max_growth*inputs.growth_fraction if inputs.objective=='tryptophan' else None,numerical_check=dict(max_abs_Sv=residual,max_bound_exceedance=bound_excess,tolerance=1e-7,passed=residual<=1e-7 and bound_excess<=1e-7),graph=graph(m,flux),fluxes=[dict(id=r.id,name=r.name,flux=float(flux[r.id]),lower=r.lower_bound,upper=r.upper_bound,gpr=r.gene_reaction_rule) for r in m.reactions])
                        if inputs.include_fva:
                            try:
                                ranges=flux_variability_analysis(m,reaction_list=['r_1912','r_1714','r_1992'],fraction_of_optimum=.99,processes=1)
                                result['fva']=[dict(reaction=i,minimum=float(row.minimum),maximum=float(row.maximum)) for i,row in ranges.iterrows()]
                            except Exception as error:result['fva_error']=type(error).__name__+': '+str(error)
                envelope=[]
                for fraction in np.linspace(0,1,9):
                    with m:
                        m.add_cons_vars(m.problem.Constraint(growth_expression,lb=max_growth*float(fraction)))
                        m.objective=m.reactions.get_by_id('r_1912');s=m.optimize()
                        envelope.append(dict(minimum_growth=max_growth*float(fraction),product_flux=float(s.objective_value) if s.status=='optimal' else None,status=s.status))
                result['envelope']=envelope
                if result['status']=='optimal':
                    result['explanation']=f"At a glucose uptake cap of {inputs.glucose:g} and oxygen cap of {inputs.oxygen:g} mmol/gDW/h, this model supports growth of {result['growth']:.5f} per hour and tryptophan export of {result['tryptophan_export']:.5f} mmol/gDW/h under the selected objective. These are calculated steady-state rates."
                    result['claim_fields']={'growth':'result.growth','tryptophan_export':'result.tryptophan_export','limits':'inputs','evidence':'model-supported prediction'}
            if initial_bounds!=[r.bounds for r in base.reactions]:raise RuntimeError('Shared model was mutated')
            result['seconds']=time.perf_counter()-start
            if result['status']!='optimal':result['explanation']='The solver did not return an optimal feasible solution. No numerical production claim is reported.'
            return self.save('simulation',inputs.model_dump(),result)
    def prediction(self,payload):
        inputs=PredictionInput.model_validate(payload);model=self.estimator(inputs.model);values=inputs.model_dump(exclude={'model'})
        options=self.metadata()['promoter_options']
        for key,value in values.items():
            if value not in options[key]:raise ValueError(f'Unseen promoter identity for {key}; choose an available training-library identity')
        frame=pd.DataFrame([values],columns=FEATURES);prediction=float(model.predict(frame)[0]);cal=read(RESULTS/'calibration.json')
        if sha(RESULTS/'calibration.json')!=read(RESULTS/'frozen_training.json')['calibration_hash']:raise ValueError('Calibration hash mismatch')
        radius=cal['radii'][inputs.model]
        record=dict(status='predicted',model=inputs.model,prediction=prediction,lower=prediction-radius,upper=prediction+radius,nominal_coverage=cal['nominal_coverage'],units='AU/h',target='Whole-well GFP reporter slope over 6–12 h',checkpoint_sha256=sha(RESULTS/'checkpoints'/f'{inputs.model}.joblib'),evidence='statistical prediction',explanation=None)
        record['explanation']=f"The frozen {inputs.model} estimator predicts {prediction:.2f} AU/h for this promoter combination. Its nominal 80% prediction interval is {prediction-radius:.2f} to {prediction+radius:.2f} AU/h, under the original calibration assumptions. Fluorescence depends on the reporter and growth; it is not a product concentration."
        record['claim_fields']={'prediction':'result.prediction','interval':['result.lower','result.upper']}
        return self.save('prediction',inputs.model_dump(),record)

def graph(model,flux):
    wanted=['r_1714','r_1912','r_1055','r_1219','r_1057','r_0694']
    patterns=['hexokinase','phosphofructokinase','pyruvate kinase','transketolase','transaldolase','phosphoenolpyruvate carboxykinase','chorismate synthase','anthranilate synthase','enolase','phosphoglycerate kinase']
    for pattern in patterns:
        candidates=[r for r in model.reactions if pattern in r.name.lower()]
        wanted.extend(r.id for r in sorted(candidates,key=lambda r:(-abs(flux[r.id]),r.id))[:2])
    reactions=[model.reactions.get_by_id(x) for x in dict.fromkeys(wanted) if x in model.reactions]
    currency={'ATP','ADP','AMP','H+','H2O','phosphate','diphosphate','NAD+','NADH','NADP+','NADPH','oxygen','carbon dioxide'}
    nodes={};edges=[];details=[]
    for r in reactions:
        category='product' if 'tryptophan' in r.name.lower() or 'anthranilate' in r.name.lower() or 'chorismate' in r.name.lower() else 'carbon'
        nodes['r:'+r.id]=dict(id='r:'+r.id,label=r.name,short=r.id,kind='reaction',category=category,flux=float(flux[r.id]),gpr=r.gene_reaction_rule,equation=r.reaction,lower=r.lower_bound,upper=r.upper_bound)
        for metabolite,coefficient in r.metabolites.items():
            clean=metabolite.name.split(' [')[0]
            if clean in currency:continue
            key='m:'+metabolite.id
            nodes[key]=dict(id=key,label=metabolite.name,short=clean,kind='metabolite',category='external' if metabolite.compartment=='e' else category,compartment=metabolite.compartment)
            direction=coefficient*(-1 if flux[r.id]<-1e-9 else 1)
            source,target=(key,'r:'+r.id) if direction<0 else ('r:'+r.id,key)
            edges.append(dict(source=source,target=target,reaction=r.id,flux=float(flux[r.id]),active=bool(abs(flux[r.id])>1e-7),coefficient=float(coefficient)))
        details.append(dict(id=r.id,name=r.name,equation=r.reaction,gpr=r.gene_reaction_rule,flux=float(flux[r.id])))
    return dict(nodes=list(nodes.values()),edges=edges,reactions=details,layout='Schematic force-directed layout; positions do not encode physical cell structure.',omitted='Currency cofactors omitted visually; full reaction equations retained. Selected network neighborhood only.',flux_units='mmol/gDW/h',evidence='Model assertions and executed flux predictions; enzyme activity and thermodynamics unverified.')

def evidence():
    names={'audit':'data_audit.json','metrics':'final_metrics.json','development':'development_metrics.json','quality':'metabolic_baseline.json','balance':'balance_summary.json','memote':'memote_summary.json','energy':'explicit_energy_check.json','replay':'replay_summary.json','reasoning':'reasoning_run.json'}
    data={key:read(RESULTS/name) for key,name in names.items()}
    data['datasets']=read(ROOT/'data/dataset_decisions.json')
    data['roadmap']=[
        dict(title='Audited reporter benchmark',status='executed',detail='250 distinct promoter combinations in one study; frozen grouped evaluation.'),
        dict(title='Metabolic scenario tools',status='executed with qualified QC',detail='FBA, pFBA, selected FVA, production envelope and knockouts. Model consistency failures remain visible.'),
        dict(title='Interactive scientific workbench',status='implemented',detail='Bounded inputs, live solver execution, 3D reaction map, verified checkpoints and immutable local runs.'),
        dict(title='Measured-pool iterative selection',status='executed',detail='Equal-budget development-pool replay; uncertainty selection did not outperform predicted-mean selection.'),
        dict(title='Three-source disagreement hypothesis',status='blocked by evidence',detail='Aligned independent production, pathway and flux labels are not established. Reporter and flux quantities cannot form a valid residual target.'),
        dict(title='E. coli production prediction',status='evaluated within one study',detail='Mean, Ridge and Extra Trees evaluated on 12 held-out profiles. Hybrid prediction remains blocked on matched mechanistic constraints and assay interpretation.'),
        dict(title='Thermodynamic and enzyme constraints',status='not evaluated',detail='Condition-matched concentration, kinetic and enzyme-activity evidence is missing.'),
        dict(title='Independent AI reasoning and route benchmark',status='not evaluated',detail='Typed deterministic numerical verification works; independently rated biological claim and pathway labels are absent.'),
        dict(title='Prospective laboratory validation',status='not performed',detail='No physical experiment has been executed by this platform.'),
    ]
    return data
