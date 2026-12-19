#!/usr/bin/env python3
"""Materialize the existing A output contract from one complete template.

This synchronizes package artifacts; it never creates project answers or human
confirmation. Blank examples deliberately remain pending and cannot be submitted.
"""
import argparse,json,re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
START='【A 產出格式｜依既有 A 要求，完整欄位對照】'
END='【A 產出格式結束】'
REPORT_START='【A 待補事項逐項敘述規則】'
REPORT_END='【A 待補事項規則結束】'
MANUAL_START='【A 人工查核回報規則】'
MANUAL_END='【A 人工查核回報規則結束】'
REPORT_DOCS=[
    '04_Skills/grill-and-plan-zh-tw/SKILL.md',
    '04_Skills/teaching-material-intake/SKILL.md',
    '04_Skills/teaching-site-build/SKILL.md',
    '04_Skills/teaching-site-review/SKILL.md',
    '04_Skills/teaching-template-ui-designer/SKILL.md',
    '04_Skills/teaching-material-intake/references/工作約定.md',
    '04_Skills/teaching-site-build/references/工作約定.md',
    '04_Skills/teaching-site-review/references/工作約定.md',
    '04_Skills/teaching-template-ui-designer/references/工作約定.md',
    '01_講解與流程/11_一鍵工作流程與共同開發.md',
    '10_新專案工作區/專案規則.md',
    '10_新專案工作區/work/規劃成果/README.md',
    'tools/README.md',
]


def sync_block(text,start,end,block):
    if start in text:
        text,count=re.subn(re.escape(start)+r'.*?'+re.escape(end),lambda m:block,text,count=1,flags=re.S)
        assert count==1
        return text
    return text.rstrip()+'\n\n'+block+'\n'


def expected(root):
    schema=json.loads((root/'tools/plan-summary-schema.json').read_text())
    template=schema['output_template']
    assert template['schema_version']==schema['schema_version']==2
    assert template['kind']==schema['kind']
    assert list(template['summary'])==[f['id'] for f in schema['fields']+[schema['pending_field']]]
    assert template['clarification']['status']=='pending'
    assert list(template['clarification']['questions'][0])==['id','question','source_refs','answer_quote','answer_evidence']
    assert not any(template['clarification']['questions'][0].values())
    dump=lambda value:json.dumps(value,ensure_ascii=False,indent=2)+'\n'
    result={
      'tools/plan-summary-template.json':dump(template),
      '10_新專案工作區/work/規劃成果/A階段整合摘要.json':dump(template),
      '09_示範走讀/A階段整合摘要_示例.json':dump(template),
    }
    path=root/'03_AI指令/A_一鍵規劃.txt'
    # Keep the agreed workflow wording unchanged; append its exact output shape.
    body=path.read_text().split(START,1)[0].rstrip()
    note_contract=json.loads((root/'tools/producer-review-note-contract.json').read_text())
    note=note_contract['a_stage']
    manual=MANUAL_START+'\n'+note['rule']+'\n'+MANUAL_END
    body=sync_block(body,MANUAL_START,MANUAL_END,manual).rstrip()
    report=REPORT_START+'\n'+'\n'.join(str(i)+'. '+rule for i,rule in enumerate(schema['pending_field']['reporting_rules'],1))+'\n'+REPORT_END
    result['03_AI指令/A_一鍵規劃.txt']=body+'\n\n'+START+'\n'+'\n'.join(schema['output_notes'])+'\n\n'+report+'\n\n'+dump(template)+END+'\n'
    md=(root/'03_AI指令/A_一鍵規劃.md').read_text()
    md,count=re.subn(r'```text\n.*?\n```',lambda m:'```text\n'+result['03_AI指令/A_一鍵規劃.txt'].strip()+'\n```',md,count=1,flags=re.S)
    assert count==1
    result['03_AI指令/A_一鍵規劃.md']=md
    for name in REPORT_DOCS:
        text=(root/name).read_text()
        if REPORT_START in text:
            text,count=re.subn(re.escape(REPORT_START)+r'.*?'+re.escape(REPORT_END),lambda m:report,text,count=1,flags=re.S)
            assert count==1
        else:text=text.rstrip()+'\n\n'+report+'\n'
        result[name]=text
    shared_name='03_AI指令/13_打包送審與接收回覆'
    shared=sync_block((root/(shared_name+'.txt')).read_text(),MANUAL_START,MANUAL_END,manual)
    result[shared_name+'.txt']=shared
    shared_md=(root/(shared_name+'.md')).read_text()
    shared_md,count=re.subn(r'```text\n.*?\n```',lambda m:'```text\n'+shared.strip()+'\n```',shared_md,count=1,flags=re.S)
    assert count==1
    result[shared_name+'.md']=shared_md
    start=shared.index('以下空白區');end=shared.index('【製作者填寫區結束】',start)+len('【製作者填寫區結束】')
    a_packing=shared[:start]+note['fill_intro']+'\n'+note['fill_title']+'\n\n\n\n【製作者填寫區結束】'+shared[end:]
    from package_submission import REVIEW_BASE
    a_packing=a_packing.replace('〔段落〕','A').replace('〔工具階段〕','plan').replace('〔審核入口〕',REVIEW_BASE+'#review-plan').replace(note_contract['display_title'],note['display_title'])
    result['03_AI指令/A_打包送審.txt']=a_packing
    result['03_AI指令/A_打包送審.md']='# A階段打包送審與人工查核回報\n\n先查核事實並讀完待審事項，再自行填寫查核結果或意見；審核決定由審核者回覆。\n\n```text\n'+a_packing.strip()+'\n```\n'
    for name in note_contract['rule_documents']:
        if name.startswith('03_AI指令/'):continue
        text=result[name] if name in result else (root/name).read_text()
        result[name]=sync_block(text,MANUAL_START,MANUAL_END,manual)
    return result


def audit(root):
    errors=[]
    for name,text in expected(root).items():
        p=root/name
        if not p.is_file() or p.read_text()!=text:errors.append('A output contract differs: '+name)
    return errors


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    if not args.check:
        for name,text in expected(ROOT).items():(ROOT/name).write_text(text)
    errors=audit(ROOT)
    print(json.dumps({'A_output_schema':2,'contract_files':len(expected(ROOT)),'pending_report_documents':len(REPORT_DOCS)+2,'errors':errors},ensure_ascii=False,indent=2))
    raise SystemExit(bool(errors))


if __name__=='__main__':main()
