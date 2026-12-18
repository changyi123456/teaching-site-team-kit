#!/usr/bin/env python3
"""Create a fresh teaching project. Never overwrite an existing project."""
import argparse
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--destination', required=True)
    p.add_argument('--name', required=True)
    p.add_argument('--example', action='store_true', help='Copy the current bundled example into input; never copy legacy examples')
    args = p.parse_args()
    target = Path(args.destination).expanduser()
    if target.is_symlink():
        p.error('Destination must not be a symbolic link.')
    target = target.resolve()
    if target == KIT or KIT in target.parents or target in KIT.parents:
        p.error('Choose a project outside the kit, not an ancestor of the kit.')
    if target.exists() and (not target.is_dir() or any(target.iterdir())):
        p.error('Destination is not empty. Resume the existing project instead.')
    scaffold = KIT / '10_新專案工作區'
    template = KIT / '05_共用網站母版'
    manifest = template / '公版來源版本.json'
    target.mkdir(parents=True, exist_ok=True)
    shutil.copytree(scaffold, target, dirs_exist_ok=True)
    shutil.copyfile(KIT / '02_審核與清單/教學網站規劃與審核書.md', target / 'review/教學網站規劃與審核書.md')
    for name in ['製作者checklist.md', '一致性與功能驗收表.md', '製作者送審摘要.md']:
        shutil.copyfile(KIT / '02_審核與清單' / name, target / 'review' / name)
    shutil.copyfile(template / 'site/downloads/素材清單.csv', target / 'work/規劃成果/素材清單.csv')
    shutil.copyfile(manifest, target / 'work/公版來源版本.json')
    state_file = target / 'work/專案狀態.json'
    state = json.loads(state_file.read_text())
    summary_file = target / 'work/規劃成果/A階段整合摘要.json'
    summary = json.loads(summary_file.read_text())
    summary.update(project=args.name, version=state['project_version'])
    summary['clarification'].update(project=args.name,version=state['project_version'])
    summary_file.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    if args.example:
        example = json.loads((KIT / '06_原始公版與範本/範例索引.json').read_text())
        dest = target / 'input/光的干涉與繞射'
        shutil.copytree(KIT / example['root'], dest)
        shutil.copyfile(KIT / '06_原始公版與範本/範例索引.json', target / 'work/規劃成果/範例來源索引.json')
        shutil.copyfile(KIT / '06_原始公版與範本/流水線文件對照.csv', target / 'work/規劃成果/流水線文件對照.csv')
        state['example_source'] = {'version': example['version'], 'input_root': 'input/光的干涉與繞射',
                                   'index': 'work/規劃成果/範例來源索引.json', 'note': 'Example input only; planning and all reviews remain pending.'}
    state.update(project_name=args.name, updated_at=datetime.now(timezone.utc).isoformat(),
                 template_manifest_sha256=hashlib.sha256(manifest.read_bytes()).hexdigest())
    state['outputs'] = ['work/規劃成果', 'review/教學網站規劃與審核書.md']
    state_file.write_text(json.dumps(state, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'project': str(target), 'stage': 'planning', 'active_segment': 'plan', 'template_id': state['template_id'],
                      'next_action': state['next_action'], 'approval': 'Plan, UI and site reviews pending; no UI generated'}, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
