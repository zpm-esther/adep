"""v1.9 integration tests use a local bare Git remote and an isolated profile."""
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import test_adep as base
import test_delivery as delivery
import install
from hooks import adep


class Reliability(unittest.TestCase):
    setUp=base.GateTests.setUp
    cmd=base.GateTests.cmd
    ok=base.GateTests.ok
    hook=base.GateTests.hook
    commit=base.GateTests.commit
    write_docs=base.GateTests.write_docs
    set_state=base.GateTests.set_state
    change=delivery.DeliveryTests.change
    evidence=dict(result='输出已核对',validation='python app.py 输出 1',remaining='无遗留')
    final=dict(status='completed',stage='S9',validation='python app.py 输出 1',
               review='逐行检查输出逻辑',handoff='.adep/HANDOFF.md')

    def event(self,name='Stop',sid='a',code=0,**payload):
        p=self.hook(name,session_id=sid,**payload)
        self.assertEqual(p.returncode,code,p.stdout+p.stderr)
        return p.stdout

    def prompt(self,msg,sid='a'):
        return self.event('UserPromptSubmit',sid,prompt=msg)

    def cli(self,*args,code=0):
        p=self.cmd(sys.executable,str(base.SCRIPT),'state',*args)
        self.assertEqual(p.returncode,code,p.stdout+p.stderr)
        return p.stdout

    def test_consultation_then_work(self):
        self.set_state()
        self.prompt('帮我解释一下架构')
        self.event()
        self.prompt('继续开发')
        self.event(code=2)

    def test_write_restores_gate(self):
        self.set_state()
        self.prompt('[ADEP:ASK] 只读')
        self.event('PostToolUse',tool_name='Edit',tool_input={'file_path':'app.py'})
        self.event(code=2)

    def test_report_saves_without_completing(self):
        self.set_state()
        self.prompt('[ADEP:REPORT] 进度')
        self.event()
        # 检查点绑定规范化后的工作树路径，避免 Windows 8.3 短路径或 macOS /var 符号链接不一致。
        self.assertEqual(adep.read_checkpoint(self.repo.resolve())['event'],'report')
        self.assertEqual(adep.state(self.repo)['status'],'active')

    def test_sticky_and_reset(self):
        self.set_state()
        for mode in ('LITE','OFF'):
            self.prompt('[ADEP:SESSION:'+mode+']')
            self.event()
            self.assertIn('ADEP '+mode,self.prompt('继续'))
            self.event()
            self.event(sid='b',code=2)
            self.prompt('[ADEP:FULL]')
            self.event(code=2)

    def test_new_session_and_compaction(self):
        self.set_state()
        self.prompt('[ADEP:SESSION:OFF]')
        self.event('SessionStart',source='compact')
        self.event()
        self.event('SessionStart',source='startup')
        self.prompt('继续开发')
        self.event(code=2)

    def test_claim_isolation(self):
        self.set_state()
        self.cli('claim','--session','a')
        self.cli('claim','--session','b',code=2)
        self.cli('update','--json','{"stage":"S7"}',code=2)
        self.event(sid='b')
        self.event(code=2)

    def test_takeover_precondition(self):
        self.set_state()
        self.cli('claim','--session','a')
        args=['claim','--session','b','--takeover','--reason','已核实原进程终止','--previous']
        self.cli(*args,'wrong',code=2)
        self.cli(*args,adep.state(self.repo)['leader'])
        self.cli('claim','--session','a',code=2)

    def test_late_result(self):
        self.set_state()
        self.change('task','x',owner='one',scope='app',status='active')
        self.change('task','x',owner='two',status='active')
        for p in ({},{'attempt':'1'}):
            self.change('task','x',status='ready_for_review',expected=2,**self.evidence,**p)
        self.change('task','x',status='ready_for_review',attempt='2',**self.evidence)

    def complete(self):
        self.set_state(level='L1')
        self.change('task','x',owner='one',scope='app',status='ready_for_review',**self.evidence)
        self.change('task','x',status='accepted')
        self.change('update',**self.final)
        self.event()

    def test_reopen_invalidates(self):
        self.complete()
        self.cli('reopen','--stage','S6','--reason','复现边界错误')
        task=adep.state(self.repo)['tasks']['x']
        self.assertNotEqual(task['status'],'accepted')
        self.assertNotIn('validation',task)
        self.change('update',expected=2,**self.final)

    def test_stale_completion(self):
        self.complete()
        (self.repo/'app.py').write_text('print(2)\n')
        self.event(code=2)
        self.change('update',expected=2,**self.final)

    def test_untracked(self):
        self.complete()
        (self.repo/'other.py').write_text('x=1\n')
        self.event(code=2)

    def test_staged_only(self):
        self.complete()
        p=self.repo/'app.py'
        old=p.read_bytes()
        p.write_text('print(3)\n')
        self.ok('git','add','app.py')
        p.write_bytes(old)
        self.event(code=2)

    def test_git_words(self):
        for cmd in ('git stash push','git log --grep=push','git -C . log --grep push'):
            self.assertIsNone(adep.push_command(cmd,self.repo))
        for cmd in ('git push --no-verify','git log --grep=push && git push','git -c core.hooksPath=/tmp push'):
            with self.assertRaises(adep.GateError):
                adep.push_command(cmd,self.repo)

    def test_doctor(self):
        self.ok(sys.executable,str(base.BASE/'install.py'),'doctor')
        path=Path(self.env['CLAUDE_CONFIG_DIR'])/'settings.json'
        settings=json.loads(path.read_bytes())
        settings['hooks']['Stop']*=2
        path.write_text(json.dumps(settings))
        self.assertEqual(self.cmd(sys.executable,str(base.BASE/'install.py'),'doctor').returncode,2)

    def test_install_rollback(self):
        a,b,c=[self.base/n for n in 'abc']
        a.write_bytes(b'old')
        def fail(path,data):
            if path==c:
                raise OSError('injected')
            adep.atomic_write(path,data)
        with patch.object(install,'atomic_write',fail),self.assertRaises(OSError):
            install.apply_install([(a,b'new'),(b,b'new'),(c,b'new')])
        self.assertEqual(a.read_bytes(),b'old')
        self.assertFalse(b.exists())

    def test_outdated_checkpoint_rejected(self):
        self.set_state(level='L1')
        self.change('update',stage='S7')
        cp=self.repo/adep.CHECKPOINT
        earlier=cp.read_bytes()
        self.change('update',stage='S8')
        cp.write_bytes(earlier)
        (self.repo/adep.STATE).write_bytes(b'{')
        self.cli('recover','--checkpoint','--confirm',code=2)
        self.assertEqual((self.repo/adep.STATE).read_bytes(),b'{')

    def test_shell_edit_after_ask(self):
        self.set_state()
        self.prompt('[ADEP:ASK] 解释当前任务')
        (self.repo/'app.py').write_text('print(4)')
        self.event(code=2)

    def test_legacy_completed_requires_review(self):
        self.set_state(level='L1',**self.final)
        self.event(code=2)
        self.cli('reopen','--reason','历史结项缺少快照','--stage','S7')

    def test_other_worktree_preserves_preference(self):
        self.set_state()
        self.prompt('[ADEP:SESSION:OFF]')
        other=self.base/'other'
        self.ok('git','worktree','add','-b','second',str(other))
        p=self.hook('UserPromptSubmit',cwd=str(other),session_id='a',prompt='读取')
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertNotIn('ADEP OFF',p.stdout)
        self.assertIn('ADEP OFF',self.prompt('继续'))

    def test_repeated_submission_cannot_change_owner(self):
        self.set_state()
        self.change('task','t',owner='a',scope='app',status='active')
        self.change('task','t',owner='b',scope='app',status='ready_for_review',
                    expected=2,**self.evidence)

    def test_push_guard_with_sticky_off(self):
        self.prompt('[ADEP:SESSION:OFF]')
        self.event('PreToolUse',tool_name='Bash',tool_input={'command':'git push --no-verify'},code=2)

    def test_mixed_request_is_work(self):
        self.set_state()
        self.prompt('解释当前行为然后修复错误')
        self.event(code=2)

    def test_ask_cannot_hide_transition(self):
        self.set_state(level='L1')
        self.prompt('[ADEP:ASK] 进展')
        self.change('update',stage='S7')
        self.event(code=2)

    def test_file_replaced_with_directory(self):
        self.complete()
        p=self.repo/'app.py'
        p.unlink()
        p.mkdir()
        self.event(code=2)
