"""Independent scalar normal-equation reconstruction; no execution imports."""
import argparse,gzip,hashlib,json,math
from itertools import combinations
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def solve(x,y,weights=None):
 weights=weights or [1.0]*len(x);a=[[0.0]*5 for _ in range(4)]
 for (u,v),(s,t),w in zip(x,y,weights):
  for row,b in [([u,-v,1.,0.],s),([v,u,0.,1.],t)]:
   for i in range(4):
    for j in range(4):a[i][j]+=w*row[i]*row[j]
    a[i][4]+=w*row[i]*b
 for col in range(4):
  pivot=max(range(col,4),key=lambda i:abs(a[i][col]));a[col],a[pivot]=a[pivot],a[col]
  if abs(a[col][col])<1e-18:raise ValueError('singular')
  v=a[col][col];a[col]=[z/v for z in a[col]]
  for i in range(4):
   if i!=col:
    v=a[i][col];a[i]=[z-v*t for z,t in zip(a[i],a[col])]
 return [r[4] for r in a]
def predict(m,p):a,b,tx,ty=m;u,v=p;return [a*u-b*v+tx,b*u+a*v+ty]
def residual(m,x,y):return [sum((a-b)**2 for a,b in zip(predict(m,p),q)) for p,q in zip(x,y)]
def norm(r):
 x1,y1,x2,y2=r['box'];s=math.hypot(x2-x1,y2-y1)
 return {p:[(v[0]-(x1+x2)/2)/s,(v[1]-(y1+y2)/2)/s] for p,v in r['parts'].items()}
def close(a,b,tol=1e-8):assert math.isfinite(a) and math.isfinite(b) and abs(a-b)<=tol*(1+abs(a)+abs(b)),(a,b)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--out',default='results/first');args=ap.parse_args();out=ROOT/args.out
 complete=json.loads((out/'COMPLETE.json').read_text());inputs=json.loads((ROOT/'inputs/cases.json').read_text());assert len(inputs)==len(complete['cases']);checked=0;hypotheses=0
 for c,manifest in zip(inputs,complete['cases']):
  f=out/'cases'/f'{c["id"]}.json.gz';assert hashlib.sha256(f.read_bytes()).hexdigest()==manifest['sha256'];r=json.loads(gzip.decompress(f.read_bytes()));assert r['id']==c['id']
  source,target=norm(c['query']),norm(c['exemplar']);names=c['fit'];x=[source[p] for p in names]
  for condition in range(3):
   row=r['conditions'][str(condition)];observed={p:v.copy() for p,v in target.items()}
   for p in c['corruption_order'][:condition]:
    angle=c['directions'][p]*math.pi/4;observed[p][0]+=.5*math.cos(angle);observed[p][1]+=.5*math.sin(angle)
   for p,xy in observed.items():
    for a,b in zip(xy,row['observed_target'][p]):close(a,b)
   y=[observed[p] for p in names];h=math.ceil(.75*len(x))
   for method,saved in row['arms'].items():
    if saved['status']!='available':raise AssertionError(('unavailable requires separate review',c['id'],condition,method))
    m=solve(x,y)
    if method=='huber':
     for _ in range(20):
      w=[min(1.,.1/max(math.sqrt(e),1e-15)) for e in residual(m,x,y)];m=solve(x,y,w)
     for a,b in zip(w,saved['weights']):close(a,b)
    if method=='trimmed':
     i,j=[names.index(p) for p in saved['initial_hypothesis']];m=solve([x[i],x[j]],[y[i],y[j]])
     initial=sum(sorted(residual(m,x,y))[:h]);close(initial,saved['initial_trimmed_sum'])
     for i,j in combinations(range(len(x)),2):
      # Source-pair degeneracy criterion matches the mathematical variance gate.
      if sum((a-b)**2 for a,b in zip(x[i],x[j]))/2<=1e-18:continue
      try:trial=solve([x[i],x[j]],[y[i],y[j]])
      except ValueError:continue
      score=sum(sorted(residual(trial,x,y))[:h]);assert initial<=score+1e-8*(1+score);hypotheses+=1
     keep=sorted(range(len(x)),key=lambda k:(residual(m,x,y)[k],names[k]))[:h]
     for _ in range(3):
      m=solve([x[k] for k in keep],[y[k] for k in keep]);errs=residual(m,x,y);keep=sorted(range(len(x)),key=lambda k:(errs[k],names[k]))[:h]
     assert set(saved['retained'])=={names[k] for k in keep},(c['id'],condition,'retained')
    for a,b in zip(m,saved['coefficients']):close(a,b)
    errs={}
    for p in c['common']:
     pred=predict(m,source[p]);errs[p]=sum((a-b)**2 for a,b in zip(pred,target[p]))
     for a,b in zip(pred,saved['predictions'][p]):close(a,b)
     close(errs[p],saved['clean_squared_errors'][p])
    close(sum(errs[p] for p in c['heldout'])/2,saved['heldout_mse']);checked+=1
  if (inputs.index(c)+1)%250==0:print('Checked',inputs.index(c)+1,flush=True)
 report={'status':'passed','cases':len(inputs),'method_condition_records':checked,'independently_enumerated_hypotheses':hypotheses,'coefficient_relative_tolerance':1e-8,'imports_execution_kernel':False}
 (out/'independent-check.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':main()
