"""Explicit ATP screen for a legacy model lacking MEMOTE metabolite mappings."""
import json,pathlib
import cobra
ROOT=pathlib.Path(__file__).resolve().parents[1]
if __name__=='__main__':
    m=cobra.io.read_sbml_model(str(ROOT/'results/yeast_model.xml'));m.solver='glpk';m.solver.configuration.timeout=30
    names={'ATP [cytoplasm]':-1,'H2O [cytoplasm]':-1,'ADP [cytoplasm]':1,'phosphate [cytoplasm]':1,'H+ [cytoplasm]':1}; stoich={}
    for name,coefficient in names.items():
        candidates=[x for x in m.metabolites if x.name==name and x.compartment=='c']
        if len(candidates)!=1: raise ValueError('Missing/ambiguous ATP-screen identifier '+name)
        stoich[candidates[0]]=coefficient
    with m:
        closed=[]
        for r in m.boundary:r.bounds=(0,0);closed.append(r.id)
        atp=cobra.Reaction('BIOFORGE_ATP_HYDROLYSIS_SCREEN');atp.bounds=(0,1000);atp.add_metabolites(stoich);m.add_reactions([atp]);m.objective=atp
        sol=m.optimize(); value=sol.objective_value if sol.status=='optimal' else None
        report=dict(test='closed-boundary cytoplasmic ATP hydrolysis screen',status=sol.status,max_atp_hydrolysis_mmol_gDW_h=value,passed=(value<=1e-7 if value is not None else None),reaction=atp.reaction,mapping={x.name:x.id for x in stoich},closed_boundary_reactions=closed,interpretation='Positive hydrolysis permits energy generation without external resources; zero does not rule out every cofactor or compartment cycle.',scope='computational model consistency only; artificial hydrolysis reaction exists only in this test context')
    (ROOT/'results/explicit_energy_check.json').write_text(json.dumps(report,indent=2))
    print({k:v for k,v in report.items() if k!='closed_boundary_reactions'})
