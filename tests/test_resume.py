"""按阶段和任务保存、本地中断恢复、跨工作树与交接内容保护。"""
import json
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import test_adep as base


class ResumeTests(unittest.TestCase):
    setUp = base.GateTests.setUp
    cmd = base.GateTests.cmd
    ok = base.GateTests.ok
    hook = base.GateTests.hook
    write_docs = base.GateTests.write_docs
    commit = base.GateTests.commit

    @property
    def cp(self):
        return self.repo/'.adep/runtime/checkpoint.json'

    @property
    def main(self):
        return self.repo/'.adep/state.json'

    def cli(self,*args,code=0,**fields):
        extra = ['--json',json.dumps(fields)] if fields else []
        p = self.cmd(sys.executable,str(base.SCRIPT),'state',*args,*extra)
        self.assertEqual(p.returncode,code,p.stdout+p.stderr)
        return p.stdout+p.stderr

    def start(self):
        self.cli('update',status='active',level='L1',stage='S4')

    def test_stage_and_task_restart(self):
        self.start()
        self.cli('update',stage='S6')
        self.cli('task','T1',agent_id='worker-a',owner='backend',scope='app.py',status='active')
        snap=json.loads(self.cp.read_bytes())
        self.assertEqual(snap['state'],json.loads(self.main.read_bytes()))
        self.assertEqual(snap['state']['stage'],'S6')
        p=self.hook('SessionStart',source='startup')
        for key in ('worker-a','存活未知','T1','S6'):
            self.assertIn(key,p.stdout)
        self.assertFalse(self.ok('git','status','--porcelain').strip())
        self.assertEqual(self.hook('Stop').returncode,2)

    def test_manual_and_auto_compact_snapshot(self):
        self.start()
        self.cli('note',decision='沿用现有表',next='先检查重试')
        self.cli('note',next='核实幂等键')
        for trigger in ('manual','auto'):
            p=self.hook('PreCompact',trigger=trigger)
            self.assertEqual(p.returncode,0,p.stderr)
            snap=json.loads(self.cp.read_bytes())
            self.assertEqual(snap['event'],'PreCompact')
            self.assertIn('沿用现有表',snap['brief'])
            self.assertIn('核实幂等键',snap['brief'])
            self.assertNotIn('先检查重试',snap['brief'])
        self.assertFalse(self.ok('git','status','--porcelain').strip())

    def test_corrupt_main_recovery_requires_review(self):
        self.start()
        self.cli('task','t',status='ready_for_review',owner='worker',scope='app.py',
                 result='检查输出',validation='运行输出为 1',remaining='无')
        self.cli('task','t',status='accepted')
        self.cli('note',next='核实上传回包')
        self.main.write_bytes(b'{broken')
        p=self.hook('SessionStart')
        self.assertIn('核实上传回包',p.stdout)
        self.assertEqual(self.main.read_bytes(),b'{broken')
        self.cli('recover','--checkpoint',code=2)
        self.cli('recover','--checkpoint','--confirm')
        s=json.loads(self.main.read_bytes())
        self.assertEqual(s['status'],'blocked')
        self.assertEqual(s['tasks']['t']['status'],'ready_for_review')
        self.assertTrue(list((self.repo/'.adep/runtime').glob('state.corrupt-*')))

    def test_missing_main_is_not_overwritten_by_init(self):
        self.start()
        self.main.unlink()
        p=self.cmd(sys.executable,str(base.BASE/'install.py'),'repo','.','--init')
        self.assertEqual(p.returncode,2)
        self.assertFalse(self.main.exists())
        self.cli('recover','--checkpoint','--confirm')
        self.assertEqual(json.loads(self.main.read_bytes())['status'],'blocked')

    def test_branch_drift(self):
        self.start()
        self.ok('git','switch','-c','other')
        self.assertIn('HEAD 已变化',self.hook('SessionStart').stdout)
        self.main.unlink()
        self.cli('recover','--checkpoint','--confirm',code=2)
        self.assertFalse(self.main.exists())

    def test_linked_tree_isolation(self):
        self.start()
        self.cli('note',next='主工作树专用记录')
        tree=self.base/'child'
        self.ok('git','worktree','add','-b','child',str(tree))
        script=Path(self.env['CLAUDE_CONFIG_DIR'])/'hooks/adep/install.py'
        child=base.run(tree,sys.executable,str(script),'repo','.','--init',env=self.env)
        self.assertEqual(child.returncode,0,child.stderr)
        self.assertFalse((tree/'.adep/runtime/checkpoint.json').exists())
        p=base.run(tree,sys.executable,str(base.SCRIPT),'state','brief',env=self.env)
        self.assertNotIn('主工作树专用记录',p.stdout)
        self.assertIn('主工作树专用记录',self.cli('brief'))

    def test_failed_delta_leaves_both_unchanged(self):
        self.start()
        old=self.main.read_bytes(),self.cp.read_bytes()
        self.cli('task','invalid',status='accepted',code=2)
        self.cli('note',next='多行\n注入',code=2)
        self.assertEqual(old,(self.main.read_bytes(),self.cp.read_bytes()))

    def test_handoff_sync_and_conflict(self):
        self.start()
        doc=self.repo/'.adep/HANDOFF.md'
        self.cli('note',next='先看差异',risk='实例待复核')
        self.cli('sync')
        first=doc.read_bytes()
        self.cli('sync')
        self.assertEqual(first,doc.read_bytes())
        self.cli('note',next='验证重试',risk=None)
        self.cli('sync')
        value=doc.read_text(encoding='utf-8')
        self.assertIn('验证重试',value)
        self.assertNotIn('先看差异',value)
        self.assertNotIn('实例待复核',value)
        self.assertIn('初始交付',value)
        self.assertEqual(value.count('<!-- ADEP-NOTES '),1)
        doc.write_text(value.replace('验证重试','人工补充'),encoding='utf-8')
        self.cli('sync',code=2)
        self.assertIn('人工补充',doc.read_text(encoding='utf-8'))

    def test_task_completed_does_not_auto_accept(self):
        self.start()
        self.cli('task','1',owner='qa',scope='app.py',status='ready_for_review',
                 result='检查输出',validation='命令输出为 1',remaining='复核')
        self.assertEqual(self.hook('TaskCompleted',task_id='1').returncode,0)
        saved=json.loads(self.cp.read_bytes())
        self.assertEqual(saved['event'],'TaskCompleted')
        self.assertEqual(saved['state']['tasks']['1']['status'],'ready_for_review')

    def test_corrupt_checkpoint_no_overwrite(self):
        self.start()
        self.cp.write_bytes(b'{}')
        self.assertIn('未更新',self.cli('update',stage='S5'))
        self.assertEqual(json.loads(self.main.read_bytes())['stage'],'S5')
        self.assertEqual(self.cp.read_bytes(),b'{}')
        self.assertEqual(self.hook('PreCompact',trigger='manual').returncode,2)
        self.assertEqual(self.hook('PreCompact',trigger='auto').returncode,0)
        self.main.unlink()
        self.cli('recover','--checkpoint','--confirm',code=2)

    def test_parallel_writers(self):
        self.start()
        def add(i):
            self.cli('task',str(i),owner='worker',status='active')
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(add,range(10)))
        snap=json.loads(self.cp.read_bytes())
        self.assertEqual(snap['state'],json.loads(self.main.read_bytes()))
        self.assertEqual(len(snap['state']['tasks']),10)
        self.assertIn('其余任务',snap['brief'])

    def test_idle_does_not_create_checkpoint(self):
        self.hook('SessionStart')
        self.hook('PreCompact',trigger='auto')
        self.assertFalse(self.cp.exists())


    def test_stamp_and_sync_preserve_exact_newlines(self):
        from hooks.adep import check_documents
        self.start()
        self.cli('note',next='验证中文',decision='保留原格式')
        doc=self.repo/'.adep/HANDOFF.md'
        original=doc.read_text(encoding='utf-8').encode('utf-8')
        for nl in (b'\r\n',b'\n'):
            for bom in (b'\xef\xbb\xbf',b''):
                with self.subTest(nl=nl,bom=bom):
                    raw=bom+original.replace(b'\n',nl)
                    doc.write_bytes(raw)
                    self.ok(sys.executable,str(base.SCRIPT),'stamp')
                    self.assertEqual(raw,doc.read_bytes())
                    self.cli('sync')
                    first=doc.read_bytes()
                    self.cli('sync')
                    self.ok(sys.executable,str(base.SCRIPT),'stamp')
                    self.assertEqual(first,doc.read_bytes())
                    self.assertTrue(first.startswith(bom+b'# HANDOFF'))
                    self.assertNotIn(b'\r\r\n',first)
                    self.assertNotIn(b'\n',first.replace(nl,b''))
                    check_documents((self.repo/'.adep/TODO.md').read_text(encoding='utf-8'),
                                    first.decode('utf-8-sig'))

    def test_sync_survives_git_line_conversion(self):
        self.start()
        doc=self.repo/'.adep/HANDOFF.md'
        self.cli('note',next='检查清单',decision='使用旧接口')
        self.cli('sync')
        doc.write_bytes(doc.read_text(encoding='utf-8').replace('\n','\r\n').encode())
        self.cli('note',next='验证新行为')
        self.cli('sync')
        self.assertIn('验证新行为',doc.read_text(encoding='utf-8'))
        self.assertNotIn(b'\r\r\n',doc.read_bytes())

    def test_repair_doubled_cr_in_stamp(self):
        doc=self.repo/'.adep/HANDOFF.md'
        text=doc.read_text(encoding='utf-8')
        doc.write_bytes(text.replace('\n','\r\r\n').encode())
        self.ok(sys.executable,str(base.SCRIPT),'stamp')
        self.assertEqual(doc.read_bytes(),text.replace('\n','\r\n').encode())

    def test_precompact_does_not_silently_rebase(self):
        self.start()
        self.ok('git','switch','-c','other')
        self.hook('PreCompact',trigger='auto')
        self.assertIn('HEAD 已变化',self.cli('brief'))
        self.cli('checkpoint')
        self.assertNotIn('HEAD 已变化',self.cli('brief'))
