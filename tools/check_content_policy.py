#!/usr/bin/env python3
"""Guard current producer instructions against known content-authoring conflicts.

This checks the distributed instruction contract, not arbitrary AI output.
Original teaching sources and versioned evidence are not producer instructions.
"""
from pathlib import Path
import json

FORBIDDEN = (
    '新增／AI 補寫內容須可追溯', '新增內容與待決事項',
    '新增／改寫的內容', '新增／改寫內容', '依據或無依據聲明',
    '由你先寫五項整合摘要', '用一句話重述目標與預期成果',
    '示範資料／假資料須明標', '文字／靜態替代',
)


def audit(root):
    root=Path(root)
    paths=[]
    for folder in ['03_AI指令','04_Skills','01_講解與流程','02_審核與清單','10_新專案工作區']:
        paths += [p for p in (root/folder).rglob('*') if p.suffix in ['.md','.txt']]
    paths += [root/p for p in ['README.md','團隊操作者手冊.md','一鍵啟動指令.md','一鍵啟動指令.txt',
              'tools/form-definitions.json','tools/plan-summary-schema.json','tools/operator.js',
              '05_共用網站母版/資料規格.md','13_送審與分離交付/README.md']]
    errors=[]
    for p in sorted(set(paths)):
        text=p.read_text()
        for term in FORBIDDEN:
            if term in text:errors.append(str(p.relative_to(root))+': legacy content-authoring instruction: '+term)
    schema=json.loads((root/'tools/plan-summary-schema.json').read_text())
    for f in schema['fields']:
        if '來源' not in f['help'] or '待' not in f['help']:
            errors.append('Summary help lost source/gap instructions: '+f['id'])
    forms=json.loads((root/'tools/form-definitions.json').read_text())
    r07=next(s for s in forms['book']['sections'] if s['id']=='R07')
    if r07['title']!='原文缺漏與待決事項' or '不填新內容' not in r07['fields'][0]['label']:
        errors.append('R07 must record source gaps, not invite authored content')
    for skill in (root/'04_Skills').glob('*/SKILL.md'):
        if not any(s in skill.read_text() for s in ['逐字摘錄','逐項摘錄','先逐字套入','顯示文字逐字','逐字查核']):
            errors.append('Skill lost operative source-only action: '+skill.parent.name)
    a=(root/'03_AI指令/A_一鍵規劃.txt').read_text()
    required=['先盤點原件','必須先用 grill me 逐題釐清並取得使用者確認','確認後才依原文整併五項摘要']
    if any(s not in a for s in required) or [a.find(s) for s in required]!=sorted(a.find(s) for s in required):errors.append('A must clarify and confirm before summaries')
    if schema.get('schema_version')!=2 or not schema.get('clarification_required'):errors.append('Missing mandatory clarification contract')
    return {'instruction_files_checked':len(set(paths)),'errors':errors}


if __name__=='__main__':
    import sys
    result=audit(Path(__file__).resolve().parents[1])
    print(json.dumps(result,ensure_ascii=False,indent=2))
    sys.exit(bool(result['errors']))
