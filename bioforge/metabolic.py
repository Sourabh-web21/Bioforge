"""Study-compatible yeast network; all outputs are model predictions."""
import json,re,warnings
import cobra
import numpy as np
import pandas as pd
from scipy.io import loadmat,savemat
from cobra.flux_analysis import pfba,flux_variability_analysis,find_blocked_reactions
from cobra.util.array import create_stoichiometric_matrix
from .common import *

def load_model():
    raw=DATA/'raw/yeast_7.6_cobra.mat'
    d=loadmat(raw,simplify_cells=True)['model']
    # The supplied MATLAB model stores compartments only in metabolite names.
    names=[]
    for name in d['metNames']:
        match=re.search(r'\[([^\]]+)\]$',str(name))
        if not match: raise ValueError('Unresolved compartment: '+str(name))
        names.append(match.group(1))
    comps=sorted(set(names)); ids={n:('e' if n=='extracellular' else 'c' if n=='cytoplasm' else f'org{i}') for i,n in enumerate(comps)}
    d['comps']=np.array([ids[n] for n in comps],dtype=object)
    d['compNames']=np.array(comps,dtype=object)
    d['metComps']=np.array([comps.index(n)+1 for n in names])
    # MATLAB Boolean syntax differs from COBRApy; preserve the same GPR logic.
    changed=sum(bool(re.search(r'\b(?:AND|OR)\b',str(x))) for x in d['grRules'])
    def normalize_rule(x):
        if not isinstance(x,str):
            if np.size(x)!=0: raise ValueError('Unexpected non-string GPR')
            return ''
        return re.sub(r'\bAND\b','and',re.sub(r'\bOR\b','or',x))
    d['grRules']=np.array([normalize_rule(x) for x in d['grRules']],dtype=object)
    savemat(DATA/'prepared_yeast.mat',{'model':d},oned_as='column')
    m=cobra.io.load_matlab_model(str(DATA/'prepared_yeast.mat')); m.solver='glpk'; m.solver.configuration.timeout=60
    write(DATA/'compartment_mapping.json',dict(source_sha256=sha(raw),rule='parse exact terminal bracket from metNames; no guessed missing compartments',mapping=ids,metabolites=len(names),uppercase_boolean_rules_normalized=changed))
    return m

def by_name(m,name):
    matches=[r for r in m.reactions if r.name.lower()==name.lower()]
    if len(matches)!=1: raise ValueError(f'Ambiguous or missing reaction: {name}, {[r.id for r in matches]}')
    return matches[0]

def consistency(m,sol):
    if sol.status!='optimal': return dict(status=sol.status)
    v=sol.fluxes.reindex([r.id for r in m.reactions]).to_numpy()
    residual=create_stoichiometric_matrix(m)@v
    violation=max([max(r.lower_bound-v[i],v[i]-r.upper_bound,0) for i,r in enumerate(m.reactions)])
    return dict(status=sol.status,max_abs_Sv=float(np.abs(residual).max()),max_bound_exceedance=float(violation),tolerance=1e-7,passed=bool(np.abs(residual).max()<1e-7 and violation<1e-7))

def balance(reaction):
    try: return reaction.check_mass_balance()
    except ValueError as e: return {'not_assessable':str(e)}

def run():
    m=load_model(); original=cobra.io.to_json(m)
    s=m.optimize()
    print('Loaded yeast model',len(m.reactions),'growth',s.status,s.objective_value)
    if s.status!='optimal' or s.objective_value<=0: raise ValueError('Baseline is not viable')
    growth=m.objective.expression
    product=by_name(m,'L-tryptophan exchange'); glucose=by_name(m,'D-glucose exchange'); oxygen=by_name(m,'oxygen exchange')
    write(OUT/'medium.json',dict(exchanges={r.id:dict(name=r.name,lower=r.lower_bound,upper=r.upper_bound) for r in m.exchanges},growth_objective=str(growth),note='model-supplied medium; computational scenario, not matched experimental deep-well medium',units='exchange mmol/gDW/h; growth 1/h'))
    p=pfba(m); p.fluxes.to_csv(OUT/'pfba_fluxes.csv',header=['flux'])
    fva=flux_variability_analysis(m,reaction_list=[product,glucose,oxygen],fraction_of_optimum=.9,processes=1)
    fva.to_csv(OUT/'fva.csv')
    balances={r.id:balance(r) for r in m.reactions if balance(r)}
    blocked=find_blocked_reactions(m,processes=1)
    write(OUT/'model_quality_details.json',dict(unbalanced_including_pseudoreactions=balances,blocked_in_supplied_medium=blocked,formula_missing=[x.id for x in m.metabolites if not x.formula],gpr_missing=[r.id for r in m.reactions if not r.gene_reaction_rule]))
    envelope=[]
    for fraction in np.linspace(0,1,11):
        with m:
            m.add_cons_vars(m.problem.Constraint(growth,lb=float(s.objective_value*fraction)))
            m.objective=product
            sol=m.optimize()
            envelope.append(dict(min_growth_fraction=fraction,min_growth_per_h=s.objective_value*fraction,product_flux=sol.objective_value if sol.status=='optimal' else None,status=sol.status))
    pd.DataFrame(envelope).to_csv(OUT/'production_envelope.csv',index=False)
    sensitivities=[]
    for uptake in [2,5,10]:
        for o2 in [0,2,10,1000]:
            with m:
                glucose.lower_bound=-uptake; oxygen.lower_bound=-o2
                sol=m.optimize()
                sensitivities.append(dict(glucose_uptake_cap=uptake,oxygen_uptake_cap=o2,growth=sol.objective_value if sol.status=='optimal' else None,status=sol.status))
    pd.DataFrame(sensitivities).to_csv(OUT/'sensitivity.csv',index=False)
    perturb=[]
    for rid in ['r_0694','r_0887']:
        with m:
            m.reactions.get_by_id(rid).knock_out(); sol=m.optimize()
            perturb.append(dict(reaction=rid,name=m.reactions.get_by_id(rid).name,growth=sol.objective_value,status=sol.status,interpretation='reaction knockout, not promoter effect'))
    # Exact gene knockout checks use the native gene-protein-reaction logic.
    for gene in ['YAL038W','YGR192C']:
        if gene in m.genes:
            with m:
                m.genes.get_by_id(gene).knock_out(); sol=m.optimize()
                perturb.append(dict(gene=gene,growth=sol.objective_value,status=sol.status,interpretation='in silico full knockout; not overexpression or knockdown'))
    write(OUT/'perturbations.json',perturb)
    with m:
        for r in m.exchanges: r.lower_bound=0
        starvation=m.optimize()
        no_uptake_growth=starvation.objective_value if starvation.status=='optimal' else None
        # Maximize ATP hydrolysis under closed uptake, if uniquely annotated.
        atp=[r for r in m.reactions if 'maintenance' in r.name.lower() and 'ATP' in r.name]
        energy=[]
        for r in atp:
            with m:
                m.objective=r; sol=m.optimize(); energy.append(dict(reaction=r.id,name=r.name,status=sol.status,flux=sol.objective_value if sol.status=='optimal' else None))
    pathway=[]
    for r in m.reactions:
        if any('tryptophan' in x.name.lower() for x in r.metabolites):
            pathway.append(dict(reaction=r.id,name=r.name,equation=r.reaction,compounds=[dict(id=x.id,name=x.name,compartment=x.compartment,coefficient=v) for x,v in r.metabolites.items()],bounds=r.bounds,gpr=r.gene_reaction_rule,annotation=r.annotation,pfba_flux=float(p.fluxes[r.id]),mass_imbalance=balance(r),source_model_sha256=sha(DATA/'raw/yeast_7.6_cobra.mat'),evidence='model-supported prediction; enzyme annotations are model assertions',thermodynamics='not assessed; concentration and standard-energy evidence absent'))
    write(OUT/'pathway.json',pathway)
    if original!=cobra.io.to_json(m): raise ValueError('Model mutation escaped experiment context')
    cobra.io.write_sbml_model(m,str(OUT/'yeast_model.xml'))
    report=dict(model='study-supplied yeast 7.6, metadata-only compartment repair',source_hash=sha(DATA/'raw/yeast_7.6_cobra.mat'),reactions=len(m.reactions),metabolites=len(m.metabolites),genes=len(m.genes),solver='GLPK',fba_growth_per_h=s.objective_value,fba_consistency=consistency(m,s),pfba_consistency=consistency(m,p),unbalanced_reactions_including_pseudoreactions=len(balances),blocked_in_supplied_medium=len(blocked),no_uptake_growth_per_h=no_uptake_growth,no_uptake_status=starvation.status,atp_maintenance_cycle_screen=energy,energy_screen_scope='ATP maintenance screen only; does not exclude every energy-generating cycle',model_mutation_check='passed',measured_accuracy='not evaluated; model medium and engineered strain not matched',optknock='not implemented; no aligned genotype-to-flux production benchmark',optforce='not evaluated; compatible measured reference flux constraints absent',thermodynamics='not evaluated')
    write(OUT/'metabolic_baseline.json',report); print(json.dumps(report,indent=2))
    write(OUT/'balance_summary.json',dict(imbalanced_assessable=sum('not_assessable' not in x for x in balances.values()),unassessable=sum('not_assessable' in x for x in balances.values()),note='Boundary and biomass pseudoreactions included; unknown formula is not a balance pass'))
