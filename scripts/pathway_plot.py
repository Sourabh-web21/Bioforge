"""A focused model-derived neighborhood, not a validated biosynthetic route."""
import json,pathlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=pathlib.Path(__file__).resolve().parents[1]
if __name__=='__main__':
    rows=json.loads((ROOT/'results/pathway.json').read_text()); ids=['r_1055','r_1219','r_1912']; selected=[next(r for r in rows if r['reaction']==x) for x in ids]
    fig,ax=plt.subplots(figsize=(11,4)); ax.set_xlim(-.6,3.6);ax.set_ylim(-1,1);ax.axis('off')
    labels=['Model precursors\n+ cofactors','Tryptophan\ncytoplasm','Tryptophan\nextracellular','Environment']
    for i,label in enumerate(labels):ax.text(i,0,label,ha='center',va='center',bbox=dict(boxstyle='round,pad=.7',fc='#e3f2f2',ec='#217c7e'))
    for i,r in enumerate(selected):
        ax.annotate('',xy=(i+.78,0),xytext=(i+.22,0),arrowprops=dict(arrowstyle='<->' if r['reaction']=='r_1219' else '->',color='#217c7e',lw=2));ax.text(i+.5,.5,f"{r['reaction']}\npFBA {r['pfba_flux']:.4g}",ha='center',fontsize=9)
    ax.text(1.5,-.7,'Model assertions only • flux mmol/gDW/h • thermodynamics and enzyme activity unverified\nArrows show selected route orientation; zero flux is not evidence of biological absence.',ha='center',fontsize=10)
    ax.set_title('Selected tryptophan model neighborhood (cofactors omitted visually)');fig.tight_layout();dest=ROOT/'results/figures';fig.savefig(dest/'pathway.png',dpi=170);fig.savefig(dest/'pathway.svg');plt.close(fig)
    cap=dict(figure='pathway',caption='Three selected model reactions in one generic supplied yeast network; zero biological validation samples. Arrows show a synthesis/transport/export neighborhood, not a discovered or validated full pathway. pFBA values come from saved pathway.json at optimal growth in the supplied medium. Cofactors and alternate compartments are omitted from this visual; full stoichiometry, reversibility and GPRs remain in pathway.json. Thermodynamics, enzyme activity and physical production are unassessed. No statistical error bars.')
    (dest/'pathway_caption.json').write_text(json.dumps(cap,indent=2))
