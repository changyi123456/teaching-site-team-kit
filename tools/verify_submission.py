#!/usr/bin/env python3
"""Verify portable review + artifact ZIPs without the original project. No extraction."""
import argparse, hashlib, json, stat, zipfile
from datetime import date
from pathlib import Path, PurePosixPath


def sha(data): return hashlib.sha256(data).hexdigest()


def entries(z):
    result = {}
    for item in z.infolist():
        name = item.filename
        p = PurePosixPath(name)
        if '\\' in name or p.is_absolute() or '..' in p.parts or not p.parts or ':' in p.parts[0]:
            raise ValueError('Unsafe ZIP path: ' + name)
        if stat.S_ISLNK(item.external_attr >> 16): raise ValueError('Symlink in ZIP: ' + name)
        if item.is_dir(): continue
        if name in result: raise ValueError('Duplicate ZIP path: ' + name)
        result[name] = item
    return result


def verify(review, artifact, reply=None, require_approved=False):
    with zipfile.ZipFile(review) as rz, zipfile.ZipFile(artifact) as az:
        rf, af = entries(rz), entries(az)
        integrity = json.loads(rz.read('完整性清單.json'))
        expected = integrity['files']
        if len({r['path'] for r in expected}) != len(expected): raise ValueError('Duplicate integrity records')
        if set(rf) != {r['path'] for r in expected} | {'完整性清單.json'}:
            raise ValueError('Review ZIP file set differs from its manifest')
        for r in expected:
            if sha(rz.read(r['path'])) != r['sha256']: raise ValueError('Review file changed: ' + r['path'])
        m = json.loads(rz.read('送審資訊.json'))
        if m.get('schema_version') != 1 or m.get('stage') not in ('plan', 'ui', 'site'):
            raise ValueError('Unsupported submission schema/stage')
        payload_paths=[n for n in rf if n.startswith(('審查文件/','規劃閱讀副本/','驗證證據/','補充附件/'))]
        payload_fingerprint=sha(json.dumps({n:sha(rz.read(n)) for n in sorted(payload_paths)},ensure_ascii=False,sort_keys=True).encode())
        if payload_fingerprint != m['review_snapshot_sha256']: raise ValueError('Review document snapshot mismatch')
        if sha(Path(artifact).read_bytes()) != m['artifact']['sha256']:
            raise ValueError('Artifact ZIP does not match this submission')
        records = m['artifact']['files']
        if len({r['path'] for r in records}) != len(records) or set(af) != {r['path'] for r in records}:
            raise ValueError('Artifact file set differs from its manifest')
        for r in records:
            if sha(az.read(r['path'])) != r['sha256']: raise ValueError('Artifact file changed: ' + r['path'])
        decision = None
        if reply:
            decision = json.loads(Path(reply).read_text(encoding='utf-8'))
            required = {'submission_id': m['submission_id'], 'stage': m['stage'], 'version': m['version'],
                        'artifact_sha256': m['artifact']['sha256'], 'review_snapshot_sha256':m['review_snapshot_sha256']}
            if decision.get('schema_version') != 1: raise ValueError('Unsupported reply schema')
            for key, value in required.items():
                if decision.get(key) != value: raise ValueError('Reply mismatch: ' + key)
            if decision.get('decision') not in ('pending', 'changes_requested', 'approved'):
                raise ValueError('Invalid review decision')
            if not str(decision.get('reviewer', '')).strip() or not str(decision.get('reviewed_at', '')).strip():
                raise ValueError('Reply is missing reviewer/date')
            date.fromisoformat(decision['reviewed_at'])
            allowed_next = ['none'] if m['stage']=='site' else ['none', 'start_ui' if m['stage']=='plan' else 'start_site']
            if decision.get('next_action') not in allowed_next or decision['decision']!='approved' and decision['next_action']!='none':
                raise ValueError('Reply next action conflicts with stage/decision')
            if decision['decision']!='pending' and not str(decision.get('scope', '')).strip():
                raise ValueError('Decision scope/reason required')
            if decision['decision']=='changes_requested' and not str(decision.get('comments','')).strip():
                raise ValueError('Change requests require comments')
        if require_approved and (not decision or decision['decision'] != 'approved'):
            raise ValueError('Matching approved reply required')
        return {'valid': True, 'submission_id': m['submission_id'], 'stage': m['stage'],
                'version': m['version'], 'artifact_sha256': m['artifact']['sha256'],
                'artifact_files': len(af), 'review_files': len(rf),
                'reply_decision': decision['decision'] if decision else None,
                'note': 'Integrity and version matching only; reviewer identity and publication authorization must be confirmed separately.'}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--review', required=True); ap.add_argument('--artifact', required=True)
    ap.add_argument('--reply'); ap.add_argument('--require-approved', action='store_true')
    a = ap.parse_args()
    try: print(json.dumps(verify(a.review, a.artifact, a.reply, a.require_approved), ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile) as e:
        print(json.dumps({'valid': False, 'error': str(e)}, ensure_ascii=False, indent=2)); raise SystemExit(1)


if __name__ == '__main__': main()
