#!/usr/bin/env python3
"""Snapshot and hash a plan, UI preview or site. No approval or publication."""
import argparse
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from plan_summary import validate_snapshot

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def contained(project, relative):
    p = (project / relative).resolve()
    if project not in p.parents:
        raise ValueError('Path outside project: ' + str(relative))
    return p

def files(base):
    result = []
    if base.is_symlink():
        raise ValueError('Symlinks are not supported: ' + str(base))
    if base.is_file():
        return [base]
    for p in sorted(base.rglob('*')):
        if p.is_symlink():
            raise ValueError('Symlinks are not supported: ' + str(p))
        if p.is_file() and p.name != '.DS_Store':
            result.append(p)
    return result

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--project', required=True)
    ap.add_argument('--stage', choices=['plan', 'ui', 'site'])
    ap.add_argument('--version')
    ap.add_argument('--output', help='New directory inside project/review, relative to project or absolute')
    ap.add_argument('--verify', help='Existing manifest path, relative to project or absolute')
    a = ap.parse_args()
    project = Path(a.project).expanduser().resolve()
    try:
        if a.verify:
            mf = contained(project, a.verify)
            data = json.loads(mf.read_text())
            base = contained(project, data['content_root'])
            if data['content_root'] not in ['work/規劃成果', 'work/UI預覽', 'work/規劃預覽', 'site']:
                raise ValueError('Unexpected content root')
            roots=data.get('tracked_roots',[data['content_root']])
            allowed_roots={'work/規劃成果','work/UI預覽','work/規劃預覽','site','work/UI對照與差異.md','work/UI驗證','work/成品驗證'}
            if not roots or any(r not in allowed_roots for r in roots):
                raise ValueError('Unexpected tracked roots')
            expected = {r['path'] for r in data['files'] if any(r['path']==q or r['path'].startswith(q+'/') for q in roots)}
            actual = {p.relative_to(project).as_posix() for q in roots for p in files(contained(project,q))}
            errors = ['Content file set changed'] if actual != expected else []
            for r in data['files']:
                p = contained(project, r['path'])
                if not p.is_file() or digest(p) != r['sha256']:
                    errors.append('Changed/missing: ' + r['path'])
                if r.get('snapshot_path'):
                    snap=contained(project,r['snapshot_path'])
                    if not snap.is_file() or digest(snap)!=r['sha256']:
                        errors.append('Snapshot changed/missing: '+r['snapshot_path'])
            print(json.dumps({'version': data['version'], 'valid': not errors, 'errors': errors,
                              'note': 'Integrity only; human review evidence is still required.'}, ensure_ascii=False, indent=2))
            raise SystemExit(bool(errors))
        if not all([a.stage, a.version, a.output]):
            ap.error('Creation requires --stage, --version and --output.')
        root_name={'plan':'work/規劃成果','ui':'work/UI預覽','site':'site'}[a.stage]
        base = project / root_name
        content = files(base)
        if a.stage=='plan':
            required=['來源盤點.md','缺口與決策.md','課程結構.json','素材清單.csv','規劃摘要.md']
            if any(not (base/name).is_file() or not (base/name).stat().st_size for name in required):
                raise ValueError('Required planning outputs are missing or empty.')
            validate_snapshot(base, version=a.version)
        elif not content or not any(p.suffix == '.html' for p in content):
            raise ValueError('No HTML content to submit.')
        roots=[root_name]
        for sidecar in ({'plan':[], 'ui':['work/UI對照與差異.md','work/UI驗證'], 'site':['work/成品驗證']}[a.stage]):
            if (project/sidecar).exists():
                roots.append(sidecar);content.extend(files(project/sidecar))
        book = project / 'review/教學網站規劃與審核書.md'
        if not book.is_file():
            raise ValueError('Review document missing.')
        output = contained(project, a.output)
        if (project / 'review').resolve() not in output.parents or output.exists():
            raise ValueError('Output must be a new directory inside project/review.')
        output.mkdir(parents=True)
        snapshot = output / '審核書.md'
        shutil.copyfile(book, snapshot)
        records=[]
        for p in content:
            rel=p.relative_to(project)
            frozen=output/'files'/rel;frozen.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,frozen)
            records.append({'path':rel.as_posix(),'snapshot_path':frozen.relative_to(project).as_posix(),'sha256':digest(p),'bytes':p.stat().st_size})
        records.append({'path':snapshot.relative_to(project).as_posix(),'sha256':digest(snapshot),'bytes':snapshot.stat().st_size})
        data = {'schema_version': 2, 'stage': a.stage, 'version': a.version,
                'created_at': datetime.now(timezone.utc).isoformat(),
                'content_root': base.relative_to(project).as_posix(),
                'tracked_roots':roots,
                'note': 'File integrity, not approval. Current content and frozen snapshots are both checked; the working review document may evolve.',
                'files': records}
        mf = output / 'manifest.json'
        mf.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print(json.dumps({'manifest': str(mf), 'version': a.version, 'files': len(data['files'])}, ensure_ascii=False, indent=2))
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as e:
        ap.error(str(e))

if __name__ == '__main__':
    main()
