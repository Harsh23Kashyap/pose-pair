import gzip,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
cases=json.loads((ROOT/'inputs/cases.json').read_text());summary=json.loads((ROOT/'results/first/summary.json').read_text());dest=ROOT/'website';(dest/'data').mkdir(exist_ok=True)
index=[]
for start in range(0,len(cases),100):
 bundle={}
 for c in cases[start:start+100]:
  r=json.loads(gzip.decompress((ROOT/'results/first/cases'/f'{c["id"]}.json.gz').read_bytes()));bundle[c['id']]={'input':c,'result':r}
  index.append({'id':c['id'],'species':c['query']['species_id'],'name':c['query']['path'].split('/')[0].replace('_',' '),'path':c['query']['path'],'bundle':start//100})
 (dest/'data'/f'{start//100}.json.gz').write_bytes(gzip.compress((json.dumps(bundle,separators=(',',':'))+'\n').encode(),mtime=0))
(dest/'study.json').write_text(json.dumps({'cases':index,'summary':summary,'source_revision':'074efbe','scope':'Actual annotation geometry; authored coordinate errors; recorded fitting only'},separators=(',',':'))+'\n')
manifest={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(dest.rglob('*')) if p.is_file()}
(ROOT/'WEBSITE_RELEASE.json').write_text(json.dumps(manifest,indent=2)+'\n');print(len(manifest),'runtime files',sum(p.stat().st_size for p in dest.rglob('*') if p.is_file()),'bytes')
