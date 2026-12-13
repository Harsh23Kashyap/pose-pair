import argparse,gzip,hashlib,json
from pathlib import Path
from kernel import run_case
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--out',default='results/first');args=p.parse_args();out=ROOT/args.out
if out.exists():raise SystemExit('Output already exists; refusing overwrite')
freeze=json.loads((ROOT/'INPUT_FREEZE.json').read_text())
for name,sha in freeze['files'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==sha,name
out.mkdir(parents=True);(out/'cases').mkdir();cases=json.loads((ROOT/'inputs/cases.json').read_text());done=[]
try:
 for case in cases:
  result=run_case(case);data=(json.dumps(result,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode();f=out/'cases'/f'{case["id"]}.json.gz';f.write_bytes(gzip.compress(data,mtime=0));done.append({'id':case['id'],'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
  if len(done)%250==0:print('Recorded',len(done),flush=True)
 (out/'COMPLETE.json').write_text(json.dumps({'cases':done,'status':'complete','input_sha256':freeze['files']['inputs/cases.json']},indent=2)+'\n');print('Terminal complete',len(done))
except Exception as e:
 (out/'FAILURE.json').write_text(json.dumps({'completed':len(done),'error':repr(e)},indent=2)+'\n');raise
