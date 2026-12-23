"""使用隔离的实际安装、Git 仓库与独立 Hook 进程验证任务模式。"""
import json
from pathlib import Path
import sys
import unittest
import test_adep as base


class ModeTests(unittest.TestCase):
    setUp=base.GateTests.setUp
    ok=base.GateTests.ok
    cmd=base.GateTests.cmd
    write_docs=base.GateTests.write_docs
    commit=base.GateTests.commit
    set_state=base.GateTests.set_state

    def event(self, event, session='a', repo=None, code=0, **kw):
        cwd=repo or self.repo
        payload=dict(hook_event_name=event,cwd=str(cwd),session_id=session,**kw)
        script=Path(self.env['CLAUDE_CONFIG_DIR'])/'hooks/adep/adep.py'
        out=base.run(cwd,sys.executable,str(script),'claude',event,env=self.env,
                     payload=json.dumps(payload,ensure_ascii=False))
        self.assertEqual(out.returncode,code,out.stdout+out.stderr)
        return out.stdout+out.stderr

    def submit(self,prompt,**kw):
        return self.event('UserPromptSubmit',prompt=prompt,**kw)

    def test_full_by_default_and_after_temporary_off(self):
        self.set_state(stage='S6',level='L3')
        self.submit('做功能')
        self.event('Stop',code=2)
        self.assertIn('ADEP OFF',self.submit('本次开发不使用 ADEP 规范。帮我改文案'))
        self.event('Stop')
        self.assertIn('ADEP FULL',self.submit('另一个独立任务'))
        self.event('Stop',code=2)

    def test_switch_and_continue(self):
        self.set_state()
        for token in ('OFF','LITE'):
            self.assertIn('ADEP '+token,self.submit('[ADEP:'+token+'] 改一处'))
            self.event('Stop')
            self.assertIn('ADEP '+token,self.submit('[ADEP:CONTINUE] 再核对这处'))
            self.event('Stop')
            self.assertIn('ADEP FULL',self.submit('[ADEP:FULL]'))
            self.event('Stop',code=2)
        self.assertIn('ADEP FULL',self.submit('[ADEP:CONTINUE]'))

    def test_quote_question_and_incomplete_prefix_are_not_commands(self):
        self.set_state()
        for text in ('如果用户说本次不用 ADEP 开发规范可以吗？','本次不用 ADEP 开发规范吗？',
                     '“[ADEP:OFF]”','[ADEP:OFFLINE]','解释一下 [ADEP:LITE]','```\n[ADEP:OFF]\n```'):
            with self.subTest(text=text):
                self.assertNotIn('ADEP LITE',self.submit(text))
                if text.startswith('解释一下'):
                    self.event('Stop')
                    self.event('TaskCompleted',task_id='unregistered',code=2)
                else:
                    self.event('Stop',code=2)

    def test_session_isolation_restart_and_compact(self):
        self.set_state()
        self.submit('[ADEP:OFF]')
        self.event('Stop',session='b',code=2)
        self.assertIn('ADEP OFF',self.event('SessionStart',source='compact'))
        self.event('Stop')
        self.event('SessionStart',source='resume')
        self.event('Stop',code=2)

    def test_missing_id_full(self):
        self.set_state()
        self.assertIn('ADEP FULL',self.submit('[ADEP:OFF]',session=None))
        self.event('Stop',session=None,code=2)

    def test_no_init_or_user_prompt_storage(self):
        fresh=self.base/'fresh'
        fresh.mkdir()
        self.ok('git','-C',str(fresh),'init')
        for choice in ('LITE','OFF'):
            self.submit('[ADEP:'+choice+'] private-example-not-for-storage',repo=fresh)
            self.event('PreCompact',trigger='manual',repo=fresh)
            self.event('Stop',repo=fresh)
            self.assertFalse((fresh/'.adep').exists())
            self.assertFalse((fresh/'.git/hooks/pre-push').exists())
        folder=Path(self.env['CLAUDE_CONFIG_DIR'])/'hooks/adep/modes'
        for p in folder.iterdir():
            self.assertNotIn('private-example',p.read_text(encoding='utf-8'))

    def test_previous_task_unchanged(self):
        self.set_state(tasks={'t':dict(owner='worker',status='active')})
        folder=self.repo/'.adep'
        def snapshot():
            return {p:p.read_bytes() for p in folder.rglob('*') if p.is_file()}
        before=snapshot()
        for choice in ('OFF','LITE'):
            self.submit('[ADEP:'+choice+']')
            self.event('PreCompact',trigger='manual')
            self.event('TaskCompleted',task_id='t')
            self.event('SubagentStop',agent_type='worker')
            self.event('TeammateIdle',teammate_name='worker')
            self.event('Stop')
            self.assertEqual(before,snapshot())
        self.submit('回到原任务')
        self.event('TaskCompleted',task_id='t',code=2)

    def test_worktree_boundary(self):
        self.submit('[ADEP:OFF]')
        other=self.base/'other'
        self.ok('git','worktree','add','-b','second',str(other))
        (other/'.adep/state.json').write_text('{"status":"active","stage":"S6","tasks":{}}')
        self.event('Stop',repo=other,code=2)

    def test_push_protection(self):
        with (self.repo/'.adep/TODO.md').open('a',encoding='utf-8') as f:
            f.write('尚未提交\n')
        for choice in ('OFF','LITE','FULL'):
            self.submit('[ADEP:'+choice+']')
            for shell in ('Bash','PowerShell'):
                self.event('PreToolUse',tool_name=shell,tool_input={'command':'git push'},code=2)
            result=self.cmd('git','push','origin','main')
            self.assertNotEqual(result.returncode,0)
        self.assertFalse(self.ok('git','ls-remote','--heads','origin').strip())

    def test_lite_checks_diff_off_leaves_it_alone(self):
        self.set_state()
        app=self.repo/'app.py'
        app.write_bytes(b'print(2)   \n')
        self.submit('[ADEP:LITE]')
        self.assertIn('ADEP LITE',self.event('PostToolUse',tool_input={'file_path':str(app)}))
        self.submit('[ADEP:OFF]')
        self.assertEqual('',self.event('PostToolUse',tool_input={'file_path':str(app)}))

    def test_expired_or_corrupt_returns_full(self):
        self.set_state()
        for data in (b'{',b'{}',None):
            self.submit('[ADEP:OFF]')
            p=next((Path(self.env['CLAUDE_CONFIG_DIR'])/'hooks/adep/modes').glob('*.json'))
            if data is None:
                data=json.loads(p.read_bytes())
                data['until']=1
                data=json.dumps(data).encode()
            p.write_bytes(data)
            self.event('Stop',code=2)


    def test_stop_releases_temporary_exemption(self):
        self.set_state()
        self.submit('[ADEP:OFF]')
        self.event('Stop')
        self.event('TaskCompleted',task_id='unregistered',code=2)
        self.submit('[ADEP:CONTINUE] 继续同一项')
        self.event('TaskCompleted',task_id='unregistered')
        self.event('Stop')
        self.submit('下一项')
        self.event('Stop',code=2)

    def test_both_installation_entries(self):
        for args in (('--compact',),()):
            self.ok(sys.executable,str(base.BASE/'install.py'),'global',*args)
            config=Path(self.env['CLAUDE_CONFIG_DIR'])
            text=(config/'CLAUDE.md').read_text(encoding='utf-8')
            for name in ('FULL','LITE','OFF','CONTINUE'):
                self.assertIn('[ADEP:'+name+']',text)
            hooks=json.loads((config/'settings.json').read_bytes())['hooks']
            self.assertEqual(len(hooks),9)
            self.assertEqual(len(hooks['UserPromptSubmit']),1)
        for word in ('8.3 短路径','CRLF','PowerShell','进程锁','原子替换','有效断言'):
            self.assertIn(word,text)
