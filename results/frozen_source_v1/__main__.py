import argparse
from . import audit,metabolic,predict,iteration,reasoning,figures

def main():
    parser=argparse.ArgumentParser(description='Bioforge reproducible computational baseline')
    parser.add_argument('stage',choices=['audit','metabolic','train','infer','score','replay','reason','plot','all'])
    args=parser.parse_args()
    stages={'audit':audit.run,'metabolic':metabolic.run,'train':predict.fit,'infer':predict.infer,'score':predict.score,'replay':iteration.run,'reason':reasoning.run,'plot':figures.run}
    if args.stage=='all':
        for name,fn in stages.items(): print('Stage:',name); fn()
    else: stages[args.stage]()

if __name__=='__main__': main()
