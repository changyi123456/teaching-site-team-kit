#!/usr/bin/env python3
"""TEST_ONLY integration: auto identities, frozen-kit compatibility, JS import and reply matching."""
import copy,hashlib,json,re,subprocess,sys,tempfile,unittest,zipfile
from pathlib import Path
from test_plan_gate import fixture
from plan_summary import content_hash,markdown
from verify_submission import verify
ROOT=Path(__file__).resolve().parents[1]
NODE=r'''
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const [root,review,artifact]=process.argv.slice(1);
const schema=JSON.parse(fs.readFileSync(root+'/tools/plan-summary-schema.json','utf8'));
const portal=fs.readFileSync(root+'/開始使用.html','utf8');
const forms=JSON.parse(portal.match(/<script id="forms-data" type="application\/json">([\s\S]*?)<\/script>/)[1]);
// Minimal parser for the fixed JSON script only. Real DOM/UI uploads are tested separately in the browser.
class Parser {parseFromString(html){return {querySelector(){const m=html.match(/<script id="submission-data" type="application\/json">([\s\S]*?)<\/script>/);return m?{textContent:m[1]}:null}}}}
const ctx={document:{getElementById:()=>({textContent:JSON.stringify(forms)})},crypto:require('crypto').webcrypto,TextEncoder,TextDecoder,Blob,DecompressionStream,DOMParser:Parser};
vm.createContext(ctx);
for(const name of ['plan-clarification.js','plan-contract.js','review-zip.js'])vm.runInContext(fs.readFileSync(root+'/tools/'+name,'utf8'),ctx);
(async()=>{const file=p=>Object.assign(new Blob([fs.readFileSync(p)]),{name:p});const data=await ctx.ReviewZip.review(file(review));
 const bytes=fs.readFileSync(artifact);assert.equal(await ctx.ReviewZip.sha(bytes),data.manifest.artifact.sha256);
 const files=await ctx.ReviewZip.unzip(file(artifact));assert.equal(files.size,data.manifest.artifact.files.length);
 for(const r of data.manifest.artifact.files){assert.equal(files.get(r.path).length,r.bytes);assert.equal(await ctx.ReviewZip.sha(files.get(r.path)),r.sha256)}
 console.log(JSON.stringify({valid:true,stage:data.manifest.stage,version:data.manifest.version}));
})().catch(e=>{console.error(e.message);process.exitCode=1});
'''

class SubmissionWorkflowTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory(prefix='TEST_ONLY-submission-')
  self.project=Path(self.temp.name)/'project'
  self.run_tool(ROOT,'init_project.py','--destination',self.project,'--name','TEST_ONLY')
  data=fixture();data['team_review']={'status':'checked','reviewer':'TEST_ONLY','reviewed_at':'2026-12-18','content_sha256':content_hash(data)}
  self.plan=data;base=self.project/'work/規劃成果'
  (base/'A階段整合摘要.json').write_text(json.dumps(data,ensure_ascii=False))
  (base/'規劃摘要.md').write_text(markdown(data))
  for name in ['來源盤點.md','缺口與決策.md']:(base/name).write_text('TEST_ONLY')
  ui=self.project/'work/UI預覽';ui.mkdir(exist_ok=True)
  (ui/'preview.html').write_text('<!doctype html><title>TEST_ONLY</title><p>TEST_ONLY</p>')
  (self.project/'work/UI對照與差異.md').write_text('TEST_ONLY')
  evidence=self.project/'work/UI驗證';evidence.mkdir(exist_ok=True);(evidence/'TEST_ONLY.txt').write_text('TEST_ONLY')
 def tearDown(self): self.temp.cleanup()
 def run_tool(self,root,name,*args):
  r=subprocess.run([sys.executable,str(root/'tools'/name),*map(str,args)],text=True,capture_output=True)
  self.assertEqual(r.returncode,0,r.stderr);return json.loads(r.stdout)
 def package(self,stage,root=ROOT,legacy=False,extra=()):
  args=['--project',self.project,'--stage',stage,'--submitter','TEST_ONLY']
  if legacy:args+=['--project-id','TEST_ONLY-legacy','--version',self.plan['version'] if stage=='plan' else 'ui-001','--output',Path(self.temp.name)/('legacy-'+stage)]
  args+=list(extra)
  result=self.run_tool(root,'package_submission.py',*args)
  out=Path(result['output']);return out/result['review_zip'],out/result['artifact_zip'],result
 def browser_contract(self,review,artifact,valid=True):
  r=subprocess.run(['node','-e',NODE,str(ROOT),str(review),str(artifact)],text=True,capture_output=True)
  if valid:self.assertEqual(r.returncode,0,r.stderr);return json.loads(r.stdout)
  self.assertNotEqual(r.returncode,0,r.stdout)
 def test_A_automatic_pack_preserves_checked_JSON_and_website_accepts(self):
  p=self.project/'work/規劃成果/A階段整合摘要.json';before=p.read_bytes()
  review,artifact,result=self.package('plan')
  self.assertEqual(p.read_bytes(),before)
  self.assertEqual(result['verified']['version'],self.plan['version'])
  self.assertTrue(result['review_url'].endswith('#review-plan'))
  self.assertEqual(self.browser_contract(review,artifact)['stage'],'plan')
 def test_B_automatic_versions_preserve_old_package_and_pair_replies(self):
  first,artifact,result=self.package('ui');before=hashlib.sha256(artifact.read_bytes()).hexdigest()
  second,artifact2,next_result=self.package('ui')
  self.assertEqual(result['verified']['version'],'ui-001');self.assertEqual(next_result['verified']['version'],'ui-002')
  self.assertEqual(before,hashlib.sha256(artifact.read_bytes()).hexdigest())
  self.assertTrue(result['review_url'].endswith('#form-submission-B'))
  self.assertEqual(self.browser_contract(second,artifact2)['version'],'ui-002')
  with zipfile.ZipFile(first) as z:reply=json.loads(z.read('審核回覆空白.json'))
  reply.update(reviewer='TEST_ONLY',reviewed_at='2026-12-18',decision='changes_requested',scope='TEST_ONLY',comments='TEST_ONLY')
  path=Path(self.temp.name)/'TEST_ONLY_reply.json';path.write_text(json.dumps(reply))
  self.assertEqual(verify(first,artifact,path)['reply_decision'],'changes_requested')
  with self.assertRaisesRegex(ValueError,'Reply mismatch'):verify(second,artifact2,path)
  with self.assertRaisesRegex(ValueError,'Matching approved'):verify(first,artifact,path,require_approved=True)
 def test_current_website_accepts_frozen_download_tools_A_and_B(self):
  archive=ROOT/'downloads/teaching-site-kit-v1.7.3.zip'
  if not archive.is_file():self.skipTest('Historical release is not included in the portable current bundle')
  dest=Path(self.temp.name)/'frozen'
  with zipfile.ZipFile(archive) as z:
   for n in z.namelist():
    parts=Path(n).parts
    if len(parts)>2 and parts[1]=='tools' and not n.endswith('/'):
     p=dest/Path(*parts[1:]);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(n))
  for stage in ('plan','ui'):
   with self.subTest(stage=stage):
    if stage=='plan':self.run_tool(dest,'plan_summary.py','--project',self.project)
    review,artifact,result=self.package(stage,root=dest,legacy=True)
    self.assertEqual(self.browser_contract(review,artifact)['stage'],stage)
 def test_A_pending_summary_and_producer_questions_are_readable_verbatim(self):
  name='送審補充_製作者待評估問題.md';target='審查文件/'+name
  text='TEST_ONLY：Q1 的原文是否與活動頁一致？\n請審核者評估；這是問題，尚無核定結論。\n'
  (self.project/'review'/name).write_text(text)
  p=self.project/'work/規劃成果/A階段整合摘要.json'
  data=fixture();p.write_text(json.dumps(data,ensure_ascii=False));before=p.read_bytes()
  (p.parent/'規劃摘要.md').write_text(markdown(data))
  for stage in ('plan','ui'):
   with self.subTest(stage=stage):
    review,artifact,_=self.package(stage,extra=['--producer-questions-file','review/'+name])
    with zipfile.ZipFile(review) as z:
     self.assertEqual(z.read(target).decode(),text)
     manifest=json.loads(z.read('送審資訊.json'));self.assertIn(target,manifest['review_documents'])
     integrity=json.loads(z.read('完整性清單.json'))
     self.assertIn(target,[r['path'] for r in integrity['files']])
     embedded=json.loads(re.search(r'<script id="submission-data" type="application/json">([\s\S]*?)</script>',z.read('開始審查.html').decode())[1])
     note=next(d for d in embedded['documents'] if d['path']==target)
     self.assertEqual(note['text'],text);self.assertTrue(note['primary'])
     self.assertEqual(note['title'],'製作者查核回報與待審事項意見' if stage=='plan' else '製作者提出：需審核者評估的問題')
     self.assertEqual(manifest['review_status'],'pending')
     if stage=='plan':self.assertEqual(manifest['plan_summary']['team_review']['status'],'pending')
    self.assertEqual(self.browser_contract(review,artifact)['stage'],stage)
    with zipfile.ZipFile(artifact) as z:self.assertNotIn(name,z.namelist())
  self.assertEqual(p.read_bytes(),before)
 def test_blank_prompt_does_not_reuse_old_producer_questions(self):
  name='送審補充_製作者待評估問題.md';target='審查文件/'+name
  (self.project/'review'/name).write_text('TEST_ONLY：上一版問題，不應自動沿用。')
  review,artifact,_=self.package('plan')
  with zipfile.ZipFile(review) as z:self.assertNotIn(target,z.namelist())
  self.assertEqual(self.browser_contract(review,artifact)['stage'],'plan')
 def test_empty_explicit_producer_questions_are_rejected(self):
  name='送審補充_製作者待評估問題.md';(self.project/'review'/name).write_text('  \n')
  r=subprocess.run([sys.executable,str(ROOT/'tools/package_submission.py'),'--project',str(self.project),'--stage','plan','--submitter','TEST_ONLY','--producer-questions-file','review/'+name],capture_output=True,text=True)
  self.assertNotEqual(r.returncode,0);self.assertIn('questions are empty',r.stderr)
 def test_B_extension_note_is_readable_in_review_zip_without_changing_A(self):
  text='TEST_ONLY 公版之外的可選擴充：知識卡。尚未實作，不是必備功能。\n'
  name='送審補充_可選擴充功能.md';target='審查文件/'+name
  (self.project/'review'/name).write_text(text)
  review,artifact,_=self.package('ui')
  with zipfile.ZipFile(review) as z:
   manifest=json.loads(z.read('送審資訊.json'))
   self.assertIn(target,manifest['review_documents'])
   self.assertEqual(z.read(target).decode(),text)
   data=json.loads(re.search(r'<script id="submission-data" type="application/json">([\s\S]*?)</script>',z.read('開始審查.html').decode())[1])
   note=next(d for d in data['documents'] if d['path']==target)
   self.assertTrue(note['primary'])
   self.assertEqual(note['text'],text)
  with zipfile.ZipFile(artifact) as z:self.assertNotIn(name,z.namelist())
  self.assertEqual(self.browser_contract(review,artifact)['stage'],'ui')
  plan,plan_artifact,_=self.package('plan')
  with zipfile.ZipFile(plan) as z:self.assertNotIn(target,json.loads(z.read('送審資訊.json'))['review_documents'])
  self.assertEqual(self.browser_contract(plan,plan_artifact)['stage'],'plan')
 def test_tampered_review_documents_are_rejected_by_JS_and_Python(self):
  review,artifact,_=self.package('ui');bad=Path(self.temp.name)/'bad.zip'
  with zipfile.ZipFile(review) as src,zipfile.ZipFile(bad,'w',zipfile.ZIP_DEFLATED) as dst:
   for name in src.namelist():dst.writestr(name,src.read(name)+(b'CHANGED' if name.startswith('審查文件/') else b''))
  with self.assertRaisesRegex(ValueError,'Review file changed'):verify(bad,artifact)
  self.browser_contract(bad,artifact,valid=False)

if __name__=='__main__':unittest.main()
