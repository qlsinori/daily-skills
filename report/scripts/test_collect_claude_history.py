import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from collect_work_history import deduplicate, render_json, read_session
from collect_claude_history import read_claude_file, REMOTE_SCRIPT

class ClaudeHistoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.a = datetime(2026,11,30,tzinfo=ZoneInfo('Asia/Singapore'))
        self.b = datetime(2026,12,6,23,59,59,tzinfo=self.a.tzinfo)
    def tearDown(self):
        self.tmp.cleanup()
    def record(self, text='done', stamp='2026-11-29T16:00:00Z', role='assistant', **kw):
        return dict(type=role, timestamp=stamp, sessionId='root', uuid=text, cwd='/project',
                    message=dict(content=[dict(type='text',text=text)],model='recorded-model'), **kw)
    def parse(self, records, path='root.jsonl', source='本地'):
        return read_claude_file(self.root/path,source,self.a,self.b,records)
    def test_timezone_and_missing_timestamps(self):
        records=[self.record('included'),self.record('old',stamp='2026-11-29T15:59:59Z'),self.record('next',stamp='2026-12-06T16:00:00Z'),self.record('undated',stamp='')]
        s=self.parse(records)
        self.assertEqual([m.text for m in s.messages],['included'])
        self.assertEqual(s.messages[0].timestamp,self.a)
    def test_text_only_and_model_per_message(self):
        r=self.record();r['message']['content'] += [dict(type='thinking',thinking='SECRET'),dict(type='tool_use',input='SECRET')]
        u=self.record('request',role='user');u['message']['content']='request'
        tool=self.record('tool',role='user');tool['message']['content']=[dict(type='tool_result',content='SECRET')]
        s=self.parse([u,r,tool,r])
        self.assertEqual(len(s.messages),2)
        self.assertEqual(s.messages[1].model,'recorded-model')
        self.assertEqual(s.messages[0].model,'')
        self.assertNotIn('SECRET',str(s))
    def test_compaction_is_not_request_or_completion(self):
        s=self.parse([self.record('old completion summary',role='user',isCompactSummary=True)])
        self.assertEqual(s.user_messages,[])
        self.assertEqual(s.final_messages,[])
    def test_branch_identity(self):
        a=self.parse([self.record()],path='root.jsonl')
        b=self.parse([self.record()],path='root/subagents/agent-1.jsonl')
        self.assertNotEqual(a.session_id,b.session_id)
        self.assertEqual(len(deduplicate([a,b])[0]),2)
    def test_mirrors_keep_source_labels_and_unique_tail(self):
        a=self.parse([self.record('one')])
        b=self.parse([self.record('one'),self.record('two')],source='server')
        merged,n=deduplicate([a,b])
        self.assertEqual((len(merged),n),(1,1))
        self.assertEqual(len(merged[0].messages),2)
        self.assertEqual(set(merged[0].source_labels),{'Claude Code·本地','Claude Code·server'})
    def test_remote_allowlist_matches_local(self):
        r=self.record();r['apiKey']='SECRET';r['message']['content'].append(dict(type='tool_result',content='SECRET'))
        path=self.root/'root.jsonl';path.write_text(json.dumps(r))
        p=subprocess.run([sys.executable,'-c',REMOTE_SCRIPT],input=json.dumps(dict(start=self.a.isoformat(),end=self.b.isoformat(),roots=[str(self.root)])),text=True,capture_output=True,check=True)
        self.assertNotIn('SECRET',p.stdout)
        remote=json.loads(p.stdout)
        self.assertEqual(self.parse(remote['records']).messages,self.parse([r]).messages)
    def test_codex_model_switch_and_no_analysis(self):
        records=[]
        for model in ['model-a','model-b']:
            records += [dict(type='turn_context',payload=dict(model=model)),dict(type='response_item',timestamp=self.a.isoformat(),payload=dict(type='message',role='assistant',phase='final_answer',content=[dict(type='text',text=model)]))]
        records.append(dict(type='response_item',timestamp=self.a.isoformat(),payload=dict(type='message',role='assistant',phase='analysis',content=[dict(type='text',text='private reasoning')])) )
        p=self.root/'codex.jsonl';p.write_text('\n'.join(map(json.dumps,records)))
        s=read_session(p,{},self.a,self.b)
        self.assertEqual([m.model for m in s.messages],['model-a','model-b'])

if __name__=='__main__':unittest.main()
