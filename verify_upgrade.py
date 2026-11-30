"""Check every release byte and its frozen source projection."""
import json
from build_upgrade import ROOT,OUT,evidence,render,sha
seals=json.loads((ROOT/'experiments/resource-bounds-v2/original-file-seals.json').read_text())
for row in seals['files']: assert sha((ROOT/row['path']).read_bytes())==row['sha256'],row['path']
manifest=json.loads((OUT/'manifest.json').read_text())['files']
assert set(manifest)=={str(p.relative_to(OUT)) for p in OUT.rglob('*') if p.is_file() and p.name!='manifest.json'}
for name,digest in manifest.items(): assert sha((OUT/name).read_bytes())==digest,name
raw=(OUT/'evidence.json').read_bytes()
assert json.loads(raw)==evidence()
assert (OUT/'index.html').read_text()==render(raw)
assert (OUT/'review.js').read_bytes()==(ROOT/'ui-src/review.js').read_bytes()
assert len(evidence()['scenarios'])==29
for scenario in evidence()['scenarios']:
    assert len(scenario['metrics'])==5
    for metric in scenario['metrics'].values():
        assert metric['deadline_misses']<=metric['requests']
        assert abs(metric['deadline_misses']/metric['requests']-metric['miss_rate'])<1e-12
        assert metric['computed_tokens']>=0 and metric['p95_latency_ms']>=0
print(f'Validated {len(manifest)+1} release files, 29 settings, 145 saved policy rows, {len(seals["files"])} original seals.')
