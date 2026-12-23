"""Prepare measured labels, preserve provenance, freeze a genotype-disjoint protocol."""
import json, re
import numpy as np
import pandas as pd
from .common import DATA,OUT,ROOT,CONFIG,sha,digest,write

def verify_raw():
    for r in json.loads((DATA/'acquisition.json').read_text()):
        if r['status']!='downloaded': continue
        path=DATA/'raw'/r['file']
        if path.is_file() and sha(path)==r['sha256']: continue
        # This publisher page is documentary evidence, separate from numerical inputs.
        if r['file']=='yeast_article.html' and not path.exists():
            record_path=DATA/'baseline_document_recovery.json'
            recovered=DATA/'raw/recovered/yeast_article.html'
            if record_path.is_file() and recovered.is_file():
                record=json.loads(record_path.read_text(encoding='utf-8'))
                if (record['file']==r['file'] and record['original_sha256']==r['sha256']
                        and record['original_source']==r['url']
                        and record['recovered_file']=='recovered/yeast_article.html'
                        and record['recovered_sha256']==sha(recovered)):
                    continue
        raise ValueError('Raw checksum mismatch or missing input: '+r['file'])

def disjoint(frame):
    if frame.groupby('genotype').split.nunique().max()!=1: raise ValueError('Genotype leakage')
    if frame.groupby('strain').split.nunique().max()!=1: raise ValueError('Strain leakage')
    if frame[['study','strain','replicate']].isna().any().any(): raise ValueError('Missing provenance')
    if frame.groupby(['study','strain','replicate']).split.nunique().max()!=1: raise ValueError('Replicate leakage')

def run():
    verify_raw()
    ice=pd.read_csv(DATA/'raw/yeast/ice.csv.zip',dtype=str)
    edd=pd.read_csv(DATA/'raw/yeast/edd.csv.zip')
    if ice.name.duplicated().any(): raise ValueError('Conflicting genotype records')
    key=['Line Name','Measurement Type','Hours']
    duplicates=int(edd.duplicated(key).sum())
    if duplicates: raise ValueError('Repeated assay/timepoint requires adjudication')
    if edd[['Value','Hours']].isna().any().any(): raise ValueError('Missing measurement')
    if sorted(edd['Measurement Type'].unique())!=['Enhanced Green Fluorescent Protein','Optical Density']: raise ValueError('Unexpected modalities')
    ice['plate']=ice.alias.str.split('_').str[0]
    reasons=[]
    for r in ice.itertuples():
        reason=[]
        if r.plate=='yp29': reason.append('control plate; conservative full exclusion')
        if not re.fullmatch(r'\d{2}(?:_\d{2}){4}',r.strainData): reason.append('unknown or failed promoter assembly')
        if 'Cured: y' not in r.shortDescription: reason.append('not confirmed cured')
        if 'Single_population: y' not in r.shortDescription: reason.append('not confirmed single population')
        reasons.append('; '.join(reason))
    ice['exclusion']=reasons
    ice.to_csv(DATA/'strain_decisions.csv',index=False)
    valid=ice[ice.exclusion==''].copy()
    gfp=edd[edd['Measurement Type']=='Enhanced Green Fluorescent Protein'].copy()
    gfp['strain']=gfp['Line Name'].str.split('-').str[0]
    gfp['replicate']=gfp['Line Name'].str.split('-').str[1]
    gfp['time_h']=gfp.Hours/60.0
    gfp=gfp.merge(valid,left_on='strain',right_on='name',validate='many_to_one')
    low,high=CONFIG['window_hours']
    records=[]
    for (strain,rep),g in gfp.groupby(['strain','replicate']):
        g=g[(g.time_h>=low)&(g.time_h<=high)].sort_values('time_h')
        if len(g)<10 or g.time_h.max()-g.time_h.min()<5: raise ValueError('Insufficient fixed-window timepoints')
        r=g.iloc[0]; x=g.time_h.to_numpy(); y=g.Value.to_numpy(); x=x-x.mean()
        slope=float(np.dot(x,y-y.mean())/np.dot(x,x))
        rec=dict(study='Zhang-Petersen-2020',strain=strain,replicate=rep,plate=r.plate,genotype=r.strainData,target=slope,points=len(g),time_min=float(g.time_h.min()),time_max=float(g.time_h.max()),raw_file='yeast/edd.csv.zip',raw_sha256=sha(DATA/'raw/yeast/edd.csv.zip'))
        rec.update(dict(zip(CONFIG['features'],r.strainData.split('_')))); records.append(rec)
    rows=pd.DataFrame(records).sort_values(['genotype','strain','replicate'])
    groups=sorted(rows.genotype.unique(),key=lambda x:digest([CONFIG['seed'],x]))
    n=len(groups); a=int(n*.70); b=int(n*.85)
    assignment={g:'development' if i<a else 'calibration' if i<b else 'final_test' for i,g in enumerate(groups)}
    rows['split']=rows.genotype.map(assignment)
    disjoint(rows)
    manifest=dict(config_hash=sha(ROOT/'config.json'),raw_hashes={f:sha(DATA/'raw/yeast'/f) for f in ['edd.csv.zip','ice.csv.zip']},assignment=assignment)
    write(DATA/'split_manifest.json',manifest,freeze=True)
    rows.to_csv(DATA/'derived_replicates.csv',index=False)
    # One label per design prevents replicate-rich genotypes dominating scores.
    grouped=rows.groupby(['genotype','split']+CONFIG['features'],as_index=False).agg(target=('target','mean'),replicates=('target','size'),target_sd=('target','std'),strains=('strain','nunique'))
    grouped.to_csv(DATA/'derived_genotypes.csv',index=False)
    for split in ['development','calibration','final_test']:
        sub=grouped[grouped.split==split]
        sub.drop(columns=['target','target_sd']).to_csv(DATA/f'{split}_features.csv',index=False)
        sub[['genotype','target']].to_csv(DATA/f'{split}_labels.csv',index=False)
    write(DATA/'derived_manifest.json',{p.name:sha(p) for p in sorted(DATA.glob('*_features.csv'))+sorted(DATA.glob('*_labels.csv'))},freeze=True)
    report=dict(status='passed applicable checks; unresolved provenance disclosed',raw_rows=len(edd),raw_strains=len(ice),excluded_strains=len(ice)-len(valid),eligible_strains=rows.strain.nunique(),replicate_rows=len(rows),genotypes=n,studies=1,duplicate_assay_timepoints=duplicates,replicate_count_distribution=grouped.replicates.value_counts().to_dict(),split_groups=grouped.split.value_counts().to_dict(),target_missing=0,raw_unit_field_missing=int(edd.Units.isna().sum()),unit_interpretation=CONFIG['units'],checks={'raw_checksums':'passed','genotype_strain_replicate_disjointness':'passed','provenance_completeness_selected_keys':'passed','known_assay_duplicates':'passed','features_available_before_cultivation':'passed by allowlist','batch_disjointness':'not required for within-study genotype claim; batch confounding unresolved','near_duplicate_designs':'one-promoter neighbors allowed by deployment claim; not novel-family generalization','GEM_curation_overlap':'not assessable; no measured GEM accuracy claim','pretraining_exposure':'not assessable','independent_biological_replicate_status':'not assessable from export; repeats are not counted as independent genotypes'})
    write(OUT/'data_audit.json',report)
    print(json.dumps(report,indent=2))
