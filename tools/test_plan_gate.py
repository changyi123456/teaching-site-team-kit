#!/usr/bin/env python3
"""Synthetic workflow tests only. No real user confirmation is asserted."""
import copy,json,subprocess,sys,tempfile,unittest,zipfile
from pathlib import Path
from plan_summary import SCHEMA,FIELDS,normalize,markdown,content_hash
from verify_submission import verify

ROOT=Path(__file__).resolve().parents[1]


def fixture():
    """Explicit TEST_ONLY record, never an example of actual human approval."""
    data={'schema_version':2,'kind':SCHEMA['kind'],'project':'TEST_ONLY','version':'plan-test-001','owner':'TEST_ONLY',
      'clarification':{'skill':'grill-and-plan-zh-tw','status':'confirmed','project':'TEST_ONLY','version':'plan-test-001',
        'questions':[{'id':'CL01','question':'TEST_ONLY：缺少原文時是否只保留待補？','source_refs':'TEST_ONLY／缺口紀錄',
          'answer_quote':'TEST_ONLY：確認缺漏保留待補，不補寫。','answer_evidence':'TEST_ONLY／模擬回答01'}],
        'confirmed_by':'TEST_ONLY','confirmed_at':'2026-12-18','confirmation_quote':'TEST_ONLY：釐清結果已確認，可以整併五項摘要。',
        'confirmation_evidence':'TEST_ONLY／模擬確認02'},
      'summary':{f['id']:'待補：TEST_ONLY，不作教材內容。' for f in FIELDS},
      'team_review':{'status':'pending','reviewer':'','reviewed_at':'','content_sha256':''}}
    return data


class PlanGateTests(unittest.TestCase):
    def test_missing_pending_and_name_only_do_not_pass(self):
        for record in [None,{}, {'skill':'grill-and-plan-zh-tw','status':'pending'},
                       {'skill':'grill-and-plan-zh-tw','status':'confirmed'}]:
            with self.subTest(record=record):
                data=fixture();data['clarification']=record
                with self.assertRaises(ValueError):normalize(data)

    def test_each_reply_confirmation_and_matching_version_required(self):
        for key in ['question','source_refs','answer_quote','answer_evidence']:
            data=fixture();data['clarification']['questions'][0][key]=''
            with self.subTest(key=key),self.assertRaises(ValueError):normalize(data)
        for key in ['confirmed_by','confirmed_at','confirmation_quote','confirmation_evidence']:
            data=fixture();data['clarification'][key]=''
            with self.subTest(key=key),self.assertRaises(ValueError):normalize(data)
        data=fixture();data['clarification']['version']='older'
        with self.assertRaises(ValueError):normalize(data)
        data=fixture();data['schema_version']=1
        with self.assertRaisesRegex(ValueError,'舊摘要'):normalize(data)

    def test_confirmed_record_preserved_and_changes_invalidate_team_check(self):
        data=fixture();self.assertEqual(normalize(data)['clarification'],data['clarification'])
        data['team_review']={'status':'checked','reviewer':'TEST_ONLY','reviewed_at':'2026-12-18','content_sha256':content_hash(data)}
        self.assertEqual(normalize(data,require_review=True)['team_review']['status'],'checked')
        data['clarification']['questions'][0]['answer_quote']+=' CHANGED'
        with self.assertRaisesRegex(ValueError,'內容已變更'):normalize(data,require_review=True)

    def test_placeholder_owner_cannot_be_formally_submitted(self):
        data=fixture();data['owner']='待補：製作者未提供'
        with self.assertRaisesRegex(ValueError,'owner'):normalize(data)

    def test_browser_import_aliases_preserve_text_and_do_not_infer_confirmation(self):
        script=r"""
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const schema=JSON.parse(fs.readFileSync(process.argv[1],'utf8'));
const data=JSON.parse(fs.readFileSync(0,'utf8'));
const ctx={document:{getElementById:()=>({textContent:JSON.stringify({plan_summary:schema})})}};
vm.createContext(ctx);vm.runInContext(fs.readFileSync(process.argv[2],'utf8'),ctx);
const P=ctx.PlanClarification;
assert.deepStrictEqual(JSON.parse(JSON.stringify(P.validate(data.clarification,data.project,data.version))),data.clarification);
const raw=JSON.parse(JSON.stringify(data.clarification));
const q=raw.questions[0];q.source_location=q.source_refs;delete q.source_refs;q.answer=q.answer_quote;delete q.answer_quote;
raw.confirmation_text=raw.confirmation_quote;delete raw.confirmation_quote;
delete raw.confirmed_by;delete raw.confirmed_at;
const before=JSON.stringify(raw),result=P.inspect(raw,data.project,data.version);
assert.strictEqual(JSON.stringify(raw),before);
assert.strictEqual(result.record.questions[0].source_refs,q.source_location);
assert.strictEqual(result.record.questions[0].answer_quote,q.answer);
assert.strictEqual(result.record.confirmation_quote,raw.confirmation_text);
assert.ok(!result.record.confirmed_by&&!result.record.confirmed_at);
assert.ok(result.issues.some(x=>x.includes('確認人'))&&result.issues.some(x=>x.includes('確認日期')));
assert.throws(()=>P.validate(raw,data.project,data.version));
const conflict=JSON.parse(JSON.stringify(data.clarification));conflict.questions[0].answer='TEST_ONLY DIFFERENT';
assert.throws(()=>P.validate(conflict,data.project,data.version));
console.log('alias draft preserved; missing confirmation and conflicts rejected for formal submission');
"""
        result=subprocess.run(['node','-e',script,str(ROOT/'tools/plan-summary-schema.json'),str(ROOT/'tools/plan-clarification.js')],input=json.dumps(fixture(),ensure_ascii=False),text=True,capture_output=True)
        self.assertEqual(result.returncode,0,result.stderr)

    def test_package_templates_and_prompt_use_the_A_output_shape(self):
        from sync_plan_contract import audit,START,END
        self.assertEqual(audit(ROOT),[])
        template=SCHEMA['output_template']
        for rel in ['tools/plan-summary-template.json',
                    '10_新專案工作區/work/規劃成果/A階段整合摘要.json',
                    '09_示範走讀/A階段整合摘要_示例.json']:
            self.assertEqual(json.loads((ROOT/rel).read_text()),template)
        text=(ROOT/'03_AI指令/A_一鍵規劃.txt').read_text().split(START)[1].split(END)[0]
        self.assertEqual(json.loads(text[text.index('{'):]),template)
        sample=fixture()
        self.assertEqual(set(sample),set(template))
        self.assertEqual(set(sample['clarification']),set(template['clarification']))
        self.assertEqual(set(sample['clarification']['questions'][0]),set(template['clarification']['questions'][0]))
        self.assertEqual(normalize(sample)['summary'],sample['summary'])

    def test_producer_can_check_v2_without_rewriting_or_web_completion(self):
        with tempfile.TemporaryDirectory(prefix='plan-contract-test-') as tmp:
            project=Path(tmp)/'project'
            self.run_tool('init_project.py','--destination',str(project),'--name','TEST_ONLY')
            base=project/'work/規劃成果';path=base/SCHEMA['filename']
            raw=(json.dumps(fixture(),ensure_ascii=False,indent=4)+'\n').encode()
            path.write_bytes(raw)
            result=self.run_tool('plan_summary.py','--project',str(project),'--check-only')
            self.assertFalse(json.loads(result.stdout)['wrote_files'])
            self.assertEqual(path.read_bytes(),raw)
            self.assertFalse((base/'規劃摘要.md').exists())

    def test_cli_writer_fingerprint_and_packager_cannot_skip_clarification(self):
        with tempfile.TemporaryDirectory(prefix='plan-gate-test-') as tmp:
            project=Path(tmp)/'project'
            self.run_tool('init_project.py','--destination',str(project),'--name','TEST_ONLY')
            base=project/'work/規劃成果'
            data=fixture();data['clarification']['status']='pending'
            (base/SCHEMA['filename']).write_text(json.dumps(data,ensure_ascii=False))
            # A stale or hand-written Markdown must not bypass the JSON gate.
            for name in ['來源盤點.md','缺口與決策.md','規劃摘要.md']:(base/name).write_text('TEST_ONLY')
            before=(base/'規劃摘要.md').read_bytes()
            result=self.run_tool('plan_summary.py','--project',str(project),ok=False)
            self.assertIn('grill me',result.stderr);self.assertEqual((base/'規劃摘要.md').read_bytes(),before)
            freeze=project/'review/submissions/negative'
            result=self.run_tool('fingerprint_project.py','--project',str(project),'--stage','plan','--version',data['version'],'--output',str(freeze),ok=False)
            self.assertIn('grill me',result.stderr);self.assertFalse(freeze.exists())
            delivery=project/'review/transfers/negative'
            result=self.run_tool('package_submission.py','--project',str(project),'--project-id','test-only','--stage','plan','--version',data['version'],'--submitter','TEST_ONLY','--output',str(delivery),ok=False)
            self.assertIn('grill me',result.stderr);self.assertFalse(delivery.exists())

            # With a complete synthetic confirmation, ordinary team review still applies.
            data=fixture();(base/SCHEMA['filename']).write_text(json.dumps(data,ensure_ascii=False))
            self.run_tool('plan_summary.py','--project',str(project))
            self.assertEqual((base/'規劃摘要.md').read_text(),markdown(data))
            self.run_tool('package_submission.py','--project',str(project),'--project-id','test-only','--stage','plan','--version',data['version'],'--submitter','TEST_ONLY','--output',str(delivery),ok=False)
            self.assertFalse(delivery.exists())
            data['team_review']={'status':'checked','reviewer':'TEST_ONLY','reviewed_at':'2026-12-18','content_sha256':content_hash(data)}
            (base/SCHEMA['filename']).write_text(json.dumps(data,ensure_ascii=False))
            self.run_tool('plan_summary.py','--project',str(project))
            self.run_tool('fingerprint_project.py','--project',str(project),'--stage','plan','--version',data['version'],'--output',str(project/'review/submissions/positive'))
            self.run_tool('package_submission.py','--project',str(project),'--project-id','test-only','--stage','plan','--version',data['version'],'--submitter','TEST_ONLY','--output',str(project/'review/transfers/positive'))
            files=list((project/'review/transfers/positive').glob('*.zip'))
            review=next(p for p in files if '審核資料' in p.name);artifact=next(p for p in files if p!=review)
            self.assertTrue(verify(review,artifact)['valid'])
            with zipfile.ZipFile(review) as z:
                html=z.read('開始審查.html').decode()
                self.assertIn('clarification_text',html);self.assertIn('TEST_ONLY',html)
                self.assertIn('grill me 逐題釐清與使用者確認',z.read('審查文件/A階段教材整合摘要.md').decode())

    def run_tool(self,script,*args,ok=True):
        result=subprocess.run([sys.executable,str(ROOT/'tools'/script),*args],capture_output=True,text=True)
        if ok:self.assertEqual(result.returncode,0,result.stderr)
        else:self.assertNotEqual(result.returncode,0,result.stdout)
        return result


if __name__=='__main__':unittest.main()
