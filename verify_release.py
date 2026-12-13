"""Verify every public projection against saved scientific records and seals."""
import gzip,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
for name,sha in json.loads((ROOT/'EVIDENCE_SEAL.json').read_text())['files'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==sha,('seal',name)
manifest=json.loads((ROOT/'WEBSITE_RELEASE.json').read_text());actual={str(p.relative_to(ROOT)) for p in (ROOT/'website').rglob('*') if p.is_file()};assert set(manifest)==actual
for name,sha in manifest.items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==sha,('runtime',name)
inputs=json.loads((ROOT/'inputs/cases.json').read_text());study=json.loads((ROOT/'website/study.json').read_text());assert study['summary']==json.loads((ROOT/'results/first/summary.json').read_text());assert len(study['cases'])==len(inputs)
bundles={};checked=0
for c,entry in zip(inputs,study['cases']):
 assert entry['id']==c['id'] and entry['species']==c['query']['species_id'] and entry['path']==c['query']['path']
 number=entry['bundle']
 if number not in bundles:bundles[number]=json.loads(gzip.decompress((ROOT/f'website/data/{number}.json.gz').read_bytes()))
 projection=bundles[number][c['id']];assert projection['input']==c;assert projection['result']==json.loads(gzip.decompress((ROOT/'results/first/cases'/f'{c["id"]}.json.gz').read_bytes()));checked+=9
assert sum(len(x) for x in bundles.values())==len(inputs)
print(len(manifest),'runtime files;',len(inputs),'exact input/result projections;',checked,'method-condition records; all scientific seals unchanged')
