"""Registered endpoints only; require independent validation before summarizing."""
import gzip,json,math,random
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];out=ROOT/'results/first'
assert json.loads((out/'independent-check.json').read_text())['status']=='passed'
cases=json.loads((ROOT/'inputs/cases.json').read_text());values=defaultdict(list);pairs=defaultdict(list);clusters=defaultdict(list)
for c in cases:
 r=json.loads(gzip.decompress((out/'cases'/f'{c["id"]}.json.gz').read_bytes()))
 for condition,row in r['conditions'].items():
  for method,a in row['arms'].items():
   if a['status']=='available':values[(condition,method)].append(a['heldout_mse'])
  for control in ['ordinary','huber']:
   a,b=row['arms']['trimmed'],row['arms'][control]
   if a['status']==b['status']=='available':
    delta=a['heldout_mse']-b['heldout_mse'];pairs[(condition,control)].append(delta)
    if condition=='2' and control=='huber':clusters[c['query']['species_id']].append(delta)
def percentile(x,p):
 x=sorted(x);idx=(len(x)-1)*p;l=int(idx);return x[l]+(idx-l)*(x[min(l+1,len(x)-1)]-x[l])
def summary(v):return {'n':len(v),'mean':sum(v)/len(v),'median':percentile(v,.5),'p95':percentile(v,.95)}
rows={str(k):summary(v) for k,v in values.items()};contrasts={str(k):{**summary(v),'wins':sum(x< -1e-12 for x in v),'ties':sum(abs(x)<=1e-12 for x in v),'losses':sum(x>1e-12 for x in v)} for k,v in pairs.items()}
rng=random.Random(171213);groups=[(sum(v),len(v)) for v in clusters.values()];boot=[]
for _ in range(2000):
 sample=[rng.choice(groups) for _ in groups];boot.append(sum(x for x,n in sample)/sum(n for x,n in sample))
result={'scope':'Actual Birdsnap part annotations; authored coordinate-error stresses; heldout pose prediction only','pairs':len(cases),'species':len(clusters),'arms':rows,'paired_trimmed_minus_control':contrasts,'primary':{'condition':'two authored corrupted fit points','control':'huber','delta':contrasts[str(('2','huber'))]['mean'],'species_cluster_95_interval':[percentile(boot,.025),percentile(boot,.975)],'bootstrap_replicates':2000,'seed':171213},'limits':['no classifier reproduction','same-species exemplars','no photographs or POOF features','no human learning outcome','authored errors not natural detector distribution','one fixed annotation cohort; hyperparameters not tuned']}
(out/'summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result['primary'],indent=2));print(contrasts[str(('2','huber'))])
