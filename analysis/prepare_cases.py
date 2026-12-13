"""Freeze pairs by identifiers and availability only; never fit methods here."""
import csv,hashlib,io,json,tarfile
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def record(r,parts):
 return {'path':r['path'],'species_id':int(r['species_id']),'box':[float(r[k]) for k in ['bb_x1','bb_y1','bb_x2','bb_y2']], 'parts':{p:[float(r[p+'_x']),float(r[p+'_y'])] for p in parts if r[p+'_x']!='null' and r[p+'_y']!='null'}}
def valid(r):return r['box'][2]>r['box'][0] and r['box'][3]>r['box'][1]
def main():
 archive=ROOT/'sources/annotations.tar.gz'
 assert hashlib.sha256(archive.read_bytes()).hexdigest()=='0274ecaa3630c3ff0cac3d304befa1d25f54b5e11ba5f6a8b814502ec68395ef'
 with tarfile.open(archive) as t:
  rows=list(csv.DictReader(io.StringIO(t.extractfile('images.txt').read().decode()),delimiter='\t'))
  test=set(t.extractfile('test_images.txt').read().decode().splitlines()[1:])
 parts=[k[:-2] for k in rows[0] if k.endswith('_x')]
 records={r['path']:record(r,parts) for r in rows};train=defaultdict(list)
 for path,r in records.items():
  if path not in test and valid(r):train[r['species_id']].append(r)
 cases=[];excluded=[]
 for path in sorted(test):
  q=records[path]
  if not valid(q):excluded.append({'query':path,'reason':'invalid query box'});continue
  candidates=sorted(train[q['species_id']],key=lambda r:digest('pose-pair-v1|'+path+'|'+r['path']))
  accepted=None
  for e in candidates:
   common=sorted(set(q['parts'])&set(e['parts']))
   if len(common)>=10:accepted=e;break
  if accepted is None:excluded.append({'query':path,'reason':'no same-species non-test exemplar with10commonparts'});continue
  held=sorted(common,key=lambda p:digest('holdout|'+path+'|'+p))[:2]
  fit=sorted(set(common)-set(held));order=sorted(fit,key=lambda p:digest('corrupt|'+path+'|'+p))
  directions={p:int(digest('corrupt|'+path+'|'+p)[-2:],16)%8 for p in order[:2]}
  cases.append({'id':f'pair-{len(cases):04d}','query':q,'exemplar':accepted,'common':common,'fit':fit,'heldout':held,'corruption_order':order[:2],'directions':directions})
 out=ROOT/'inputs/cases.json';out.parent.mkdir(exist_ok=True);out.write_text(json.dumps(cases,separators=(',',':'))+'\n')
 (ROOT/'inputs/excluded.json').write_text(json.dumps(excluded,indent=2)+'\n')
 meta={'eligible_pairs':len(cases),'excluded_queries':len(excluded),'official_test_queries':len(test),'species':len(set(c['query']['species_id'] for c in cases)),'selection':'identifier hashes and coordinate availability only, no fit/scoring','files':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [out,ROOT/'inputs/excluded.json',ROOT/'PROTOCOL.md',Path(__file__)]}}
 (ROOT/'INPUT_FREEZE.json').write_text(json.dumps(meta,indent=2)+'\n');print({k:v for k,v in meta.items() if k!='files'})
if __name__=='__main__':main()
