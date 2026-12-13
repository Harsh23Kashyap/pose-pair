"""Fixed similarity estimators. Cohort selection and scoring are separate."""
import math
from itertools import combinations

def normalize(record):
 x1,y1,x2,y2=record['box'];scale=math.hypot(x2-x1,y2-y1)
 return {p:complex((x-(x1+x2)/2)/scale,(y-(y1+y2)/2)/scale) for p,(x,y) in record['parts'].items()}

def fit(x,y,w=None):
 w=w or [1.0]*len(x);total=sum(w)
 mx=sum(a*b for a,b in zip(x,w))/total;my=sum(a*b for a,b in zip(y,w))/total
 den=sum(v*abs(z-mx)**2 for z,v in zip(x,w))
 if den<=1e-18:raise ValueError('degenerate source configuration')
 a=sum(v*(z-mx).conjugate()*(t-my) for z,t,v in zip(x,y,w))/den
 b=my-a*mx
 return a,b

def errors(model,x,y):
 a,b=model;return [abs(a*z+b-t)**2 for z,t in zip(x,y)]

def estimate(method,x,y,names):
 if method=='ordinary':return fit(x,y),{'retained':names}
 if method=='huber':
  m=fit(x,y)
  for _ in range(20):
   weights=[min(1.0,0.1/max(math.sqrt(e),1e-15)) for e in errors(m,x,y)]
   m=fit(x,y,weights)
  return m,{'weights':weights}
 h=math.ceil(.75*len(x));best=None
 def retained(m):return sorted(range(len(x)),key=lambda i:(errors(m,x,y)[i],names[i]))[:h]
 for i,j in combinations(range(len(x)),2):
  try:m=fit([x[i],x[j]],[y[i],y[j]])
  except ValueError:continue
  keep=retained(m);score=sum(errors(m,x,y)[k] for k in keep)
  key=(score,names[i],names[j])
  if best is None or key<best[0]:best=(key,m,keep,[names[i],names[j]])
 if best is None:raise ValueError('no nondegenerate two-point hypothesis')
 _,m,keep,hyp=best
 for _ in range(3):
  m=fit([x[k] for k in keep],[y[k] for k in keep]);keep=retained(m)
 return m,{'retained':[names[k] for k in keep],'initial_hypothesis':hyp,'initial_trimmed_sum':best[0][0]}

def run_case(c):
 src=normalize(c['query']);target=normalize(c['exemplar']);names=c['fit'];out={}
 for condition in range(3):
  observed=target.copy()
  for p in c['corruption_order'][:condition]:
   angle=c['directions'][p]*math.pi/4;observed[p]+=.5*complex(math.cos(angle),math.sin(angle))
  x=[src[p] for p in names];y=[observed[p] for p in names];arms={}
  for method in ['ordinary','huber','trimmed']:
   try:
    (a,b),detail=estimate(method,x,y,names)
    pred={p:a*src[p]+b for p in c['common']};err={p:abs(pred[p]-target[p])**2 for p in c['common']}
    arms[method]={'status':'available','coefficients':[a.real,a.imag,b.real,b.imag],'predictions':{p:[z.real,z.imag] for p,z in pred.items()},'clean_squared_errors':err,'heldout_mse':sum(err[p] for p in c['heldout'])/2,**detail}
   except ValueError as e:arms[method]={'status':'unavailable','reason':str(e)}
  out[str(condition)]={'observed_target':{p:[z.real,z.imag] for p,z in observed.items()},'arms':arms}
 return {'id':c['id'],'conditions':out}
