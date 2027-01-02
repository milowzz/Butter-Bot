"""Butter Bot Rev 14. Only names in parts.csv are eligible."""
import csv
import shutil
import struct
import tempfile
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent


def plan(components, here=HERE):
    with (here / 'parts.csv').open(encoding='utf-8-sig', newline='') as fp:
        rows = list(csv.DictReader(fp))
    jobs, seen, names, issues = [], set(), set(), []
    for row in rows:
        path, name = row['File'], row['Component']
        if (path.lower() in seen or name in names or len(Path(path).parts) != 2
                or '..' in path or ':' in path or Path(path).is_absolute()
                or not path.endswith('.stl')):
            raise ValueError('Invalid or duplicate entry: ' + path)
        seen.add(path.lower())
        names.add(name)
        optional = row['Qty'] == '0'
        source = row['SourceStem']
        obj = None
        if not optional:
            matches = components.get(name, [])
            if len(matches) != 1:
                issues.append(f'{name}: found {len(matches)}, expected 1')
                continue
            comp = matches[0]
            if source:
                if comp.meshBodies.count != 1 or comp.bRepBodies.count:
                    issues.append(name + ': unexpected mesh layout')
            elif (comp.bRepBodies.count != 1 or comp.meshBodies.count
                  or not comp.bRepBodies.item(0).isSolid):
                issues.append(name + ': expected one solid')
            else:
                obj = comp.bRepBodies.item(0)
        if source:
            folder = here.parents[1] / 'STL' / '09_Tolerance_Tests' if optional else here.parent / 'ScoutRoute'
            if optional and not folder.is_dir():
                folder = folder.parent  # Original flat layout
            obj = folder / (source + '.stl')
            if not obj.is_file():
                issues.append('Missing ' + str(obj))
        jobs.append((row, obj))
    if issues:
        raise ValueError('\n'.join(issues[:12]))
    if len(jobs) != 69 or sum(int(r['Qty']) for r, _ in jobs) != 62:
        raise ValueError('Incomplete Rev 14 inventory')
    return jobs


def export(jobs, parent, write_body):
    out = Path(tempfile.mkdtemp(prefix='ButterBot_R14_', dir=str(parent)))
    try:
        for row, obj in jobs:
            dest = out / row['File']
            dest.parent.mkdir(exist_ok=True)
            if isinstance(obj, Path):
                shutil.copyfile(obj, dest)
            else:
                write_body(obj, dest)
            with dest.open('rb') as fp:
                fp.seek(80)
                count, = struct.unpack('<I', fp.read(4))
            if not count or dest.stat().st_size != 84 + 50 * count:
                raise ValueError('Invalid binary STL: ' + dest.name)
        with (out / 'PrintManifest.csv').open('w', encoding='utf-8-sig', newline='') as fp:
            writer = csv.writer(fp)
            writer.writerow(['File','Component','Suggested material','Print quantity','Source'])
            for row, obj in jobs:
                writer.writerow([row['File'], row['Component'], row['SuggestedMaterial'],
                                 row['Qty'], obj.name if isinstance(obj, Path) else 'Fusion solid'])
    except Exception:
        (out / 'INCOMPLETE.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
    return out


def run(context):
    import adsk.core as c
    import adsk.fusion as f
    app = c.Application.get()
    ui = app.userInterface
    try:
        design = f.Design.cast(app.activeProduct)
        if not design:
            raise ValueError('Open the Rev 14 ScoutRoute design first.')
        components = {}
        for occ in design.rootComponent.occurrences:
            components.setdefault(occ.component.name, []).append(occ.component)
        here = HERE
        if not ((here / 'parts.csv').is_file()
                and (here.parent / 'ScoutRoute' / 'N20Tray.stl').is_file()
                and (here.parents[1] / 'STL').is_dir()):
            ui.messageBox('ScoutExport needs parts.csv and the original STL inputs.\n'
                          'Choose the extracted Rev 14 project folder containing CAD and STL.')
            source = ui.createFolderDialog()
            source.title = 'Choose the project root containing CAD and STL'
            if source.showDialog() != c.DialogResults.DialogOK:
                return
            here = Path(source.folder) / 'CAD' / 'ScoutExport'
            if not (here / 'parts.csv').is_file():
                ui.messageBox('Missing CAD/ScoutExport/parts.csv. Extract the full '
                              'Butter Bot repository ZIP and select its root folder.')
                return
        jobs = plan(components, here)
        picker = ui.createFolderDialog()
        picker.title = 'Choose parent folder for a new Butter Bot print set'
        if picker.showDialog() != c.DialogResults.DialogOK:
            return
        manager = design.exportManager

        def write_body(body, path):
            options = manager.createSTLExportOptions(body, str(path))
            options.isBinaryFormat = True
            options.sendToPrintUtility = False
            options.meshRefinement = f.MeshRefinementSettings.MeshRefinementHigh
            if not manager.execute(options):
                raise RuntimeError('Fusion failed to export ' + str(path))
            # Fusion geometry is in cm. Reject exports scaled away from mm.
            box = body.boundingBox
            expected = max(b - a for a, b in zip(box.minPoint.asArray(), box.maxPoint.asArray())) * 10
            with path.open('rb') as fp:
                fp.seek(84)
                triangles = struct.iter_unpack('<12fH', fp.read())
                xyz = [t[i:i+3] for t in triangles for i in (3, 6, 9)]
            actual = max(max(axis)-min(axis) for axis in zip(*xyz))
            if not 0.8 * expected < actual < 1.2 * expected:
                raise ValueError('Check STL units for ' + path.name)

        out = export(jobs, picker.folder, write_body)
        ui.messageBox('62 robot pieces and 7 optional files.\nOpen PrintManifest.csv in:\n' + str(out))
    except Exception:
        ui.messageBox('Export stopped. Discard incomplete output.\n' + traceback.format_exc())
