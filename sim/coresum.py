"""coresum.py name ... : one-line summary of result sets of final.py"""
import json,sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for n in sys.argv[1:]:
    R=json.load(open(ROOT+'/sim/results/%s.json'%n)); g=lambda k:[r['stat'].get(k,0) for r in R]; hi=lambda k: sorted(g(k),reverse=True)[:3]
    print(n,'runs',len(R),'turns',sum(r['turns'] for r in R),'with errors',[(r['cfg'],r['bad']) for r in R if r['bad']]); print('   push N',hi('Fpush'),'lift N',sorted(g('Flift'))[:3],'torque',hi('torque'),'star drums',hi('Tdrum'),'levers disturbed mm',max(g('dist')),'left over deg',max(g('resid')),'miss depth',max([r['miss'][1] for r in R if r['miss']] or [0]),'tape step',min([r['move'][0] for r in R if r['move']] or [0]),max([r['move'][1] for r in R if r['move']] or [0]),'bar roll deg',hi('roll'),'tooth on arm N',hi('ta'))
