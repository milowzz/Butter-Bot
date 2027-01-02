import csv
import tempfile
from types import SimpleNamespace as N
from pathlib import Path
import ScoutExport as e

with (e.HERE / 'parts.csv').open() as fp:
    rows = list(csv.DictReader(fp))
components = {'REF Hardware': [], 'S01 M3 x 25': []}
for r in rows:
    mesh = bool(r['SourceStem'])
    if r['Qty'] == '1':
        components[r['Component']] = [N(meshBodies=N(count=int(mesh)),
            bRepBodies=N(count=int(not mesh), item=lambda i: N(isSolid=True)))]
jobs = e.plan(components)
assert len(jobs) == 69
assert sum(isinstance(x, Path) for _, x in jobs) == 12
assert sum(r['SuggestedMaterial'] == 'TPU 95A' for r, _ in jobs) == 2
for bad in ([], components['L Drive 10T'] * 2):
    try:
        e.plan(dict(components, **{'L Drive 10T': bad}))
    except ValueError as err:
        assert 'L Drive 10T' in str(err)
    else:
        raise AssertionError('invalid inventory accepted')

# Stand-in triangles exercise only file plumbing outside Fusion.
with tempfile.TemporaryDirectory() as d:
    out = e.export(jobs, d, lambda body, p: p.write_bytes(bytes(80) + e.struct.pack('<I',1) + bytes(50)))
    assert len(list(out.glob('*/*.stl'))) == 69
    with (out / 'PrintManifest.csv').open(encoding='utf-8-sig') as fp:
        printed = list(csv.DictReader(fp))
    assert sum(int(r['Print quantity']) for r in printed) == 62
    for row, src in jobs:
        if isinstance(src, Path):
            assert (out / row['File']).read_bytes() == src.read_bytes()
    try:
        e.export(jobs, d, lambda body, p: p.write_bytes(bytes(84)))
    except ValueError:
        assert len(list(Path(d).glob('*/INCOMPLETE.txt'))) == 1
    else:
        raise AssertionError('empty STL accepted')
print('ScoutExport inventory and file checks passed')
