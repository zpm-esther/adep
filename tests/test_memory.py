"""Real CLI and isolated repositories. No user profile is touched."""
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import test_adep as base
from hooks import adep, adep_memory as mem


class KnowledgeTests(unittest.TestCase):
    setUp=base.GateTests.setUp
    cmd=base.GateTests.cmd
    ok=base.GateTests.ok
    commit=base.GateTests.commit
    write_docs=base.GateTests.write_docs
    hook=base.GateTests.hook
    set_state=base.GateTests.set_state

    def memory(self,*args,code=0):
        installed=Path(self.env['CLAUDE_CONFIG_DIR'])/'hooks/adep/adep.py'
        p=self.cmd(sys.executable,str(installed),'memory',*args)
        self.assertEqual(p.returncode,code,p.stderr)
        return p.stdout

    @property
    def folder(self):
        return self.repo/'.adep'

    def put(self,n,text):
        p=self.folder/n
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(text.encode())
        return p

    def reset(self,code=0):
        p=self.cmd(sys.executable,str(base.SCRIPT),'state','reset','--confirm')
        self.assertEqual(p.returncode,code,p.stderr)

    def test_canonical_alias(self):
        self.set_state()
        alias=self.repo/'sub'/'..'
        (self.repo/'sub').mkdir()
        adep.save_checkpoint(alias,adep.state(self.repo),'manual')
        self.assertEqual(adep.read_checkpoint(self.repo.resolve())['event'],'manual')
        self.assertEqual(adep.read_checkpoint(alias)['event'],'manual')

    def test_real_link_alias(self):
        self.set_state()
        link=self.base/'alias'
        try:
            link.symlink_to(self.repo,target_is_directory=True)
        except OSError:
            self.skipTest('symlink unavailable')
        adep.save_checkpoint(link,adep.state(self.repo),'report')
        self.assertEqual(adep.read_checkpoint(self.repo.resolve()),adep.read_checkpoint(link))

    def test_wrong_worktree(self):
        self.set_state()
        adep.save_checkpoint(self.repo,adep.state(self.repo),'manual')
        other=self.base/'other'
        self.ok('git','worktree','add','-b','second',str(other))
        p=other/adep.CHECKPOINT
        p.parent.mkdir(exist_ok=True)
        p.write_bytes((self.repo/adep.CHECKPOINT).read_bytes())
        with self.assertRaises(adep.GateError):
            adep.read_checkpoint(other)

    def test_init_preserves_manual(self):
        p=self.put('CONSTRAINTS.md','原始约束')
        self.memory('init')
        self.memory('init')
        self.assertEqual(p.read_bytes(),'原始约束'.encode())
        self.assertTrue((self.folder/'INDEX.md').exists())

    def test_long_session_and_pages(self):
        self.set_state(tasks={str(i):{'owner':'x'*500} for i in range(1000)})
        self.put('CONSTRAINTS.md','强制约束'+'长'*50000)
        self.put('HANDOFF.md','首'*30000+'关键结论')
        out=self.hook('SessionStart').stdout
        self.assertLessEqual(len(out),12000)
        self.assertIn('强制约束',out)
        self.assertIn('关键结论',self.memory('page','HANDOFF.md','--offset','30000'))
        self.assertLessEqual(len(self.memory('tasks','--budget','300')),300)
        self.assertIn('999 ',self.memory('tasks','--offset','999'))
        self.assertIn('下一页',self.memory('tasks','999','--budget','256'))

    def test_graph_role_and_cycle(self):
        self.put('modules/a.md','Module: a\nDepends: b\n上传')
        self.put('modules/b.md','Module: b\nDepends: a\nRole: backend\n存储')
        self.put('modules/c.md','Module: c\n无关')
        out=self.memory('context','--module','a','--role','adep-backend')
        self.assertNotIn('无关',out)
        self.assertLess(out.index('存储'),out.index('上传'))

    def test_audit(self):
        self.put('decisions/a.md','Decision: X\nValid-Until: 2001-01-01\nModule: a\nDepends: missing')
        self.put('decisions/b.md','Decision: X')
        out=self.memory('audit')
        for word in ('过期','重复','missing'):
            self.assertIn(word,out)

    def test_superseded_search(self):
        self.put('decisions/a.md','Decision: X\n旧约定')
        self.put('decisions/b.md','Decision: Y\nSupersedes: X\n新约定')
        self.assertNotIn('旧约定',self.memory('context'))
        self.assertIn('已替代',self.memory('search','旧约定'))

    def test_refresh_and_rebuild(self):
        p=self.put('modules/long.md','甲'*1799+'跨界关键字')
        self.assertIn('跨界关键字',self.memory('search','跨界关键字'))
        cache=self.repo/'.adep/runtime/memory-v2.sqlite'
        cache.write_bytes(b'broken database')
        self.assertIn('跨界关键字',self.memory('search','跨界关键字'))
        p.write_bytes(b'new-data')
        self.assertIn('new-data',self.memory('search','new-data'))
        p.unlink()
        self.assertNotIn('new-data',self.memory('search','new-data'))

    def test_no_private_access(self):
        for name in ('state.json','runtime/checkpoint.json','modules/../../outside.md','/etc/passwd'):
            self.memory('page',name,code=2)

    def test_archive_after_completion(self):
        self.set_state(status='completed',stage='S9',reason='never-share')
        p=self.folder/'TODO.md'
        raw=b'\xef\xbb\xbf'+p.read_bytes().replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')
        raw+=(mem.BEGIN+'\r\n- [x] 完成记录\r\n'+mem.END+'\r\n').encode()
        p.write_bytes(raw)
        self.memory('preview')
        self.assertFalse((self.folder/'archive').exists())
        self.reset()
        self.assertEqual(next((self.folder/'archive').rglob('TODO.md')).read_bytes(),raw)
        self.assertNotIn('完成记录',p.read_text(encoding='utf8'))
        self.assertTrue(p.read_bytes().startswith(b'\xef\xbb\xbf'))
        self.assertIn('完成记录',self.memory('search','完成记录'))
        self.assertNotIn('never-share',self.memory('search','never-share'))
        self.assertTrue(list((self.repo/'.adep/runtime/history').glob('*.json')))
        self.assertEqual(adep.state(self.repo)['status'],'idle')

    def test_manual_history_preserved(self):
        self.set_state(status='completed',stage='S9')
        p=self.put('TODO-FIN.md','自定义历史'*5000)
        old=p.read_bytes()
        self.reset()
        self.assertEqual(p.read_bytes(),old)

    def test_unfinished_or_active_refused(self):
        self.set_state()
        self.reset(2)
        self.set_state(status='completed',stage='S9')
        self.put('TODO-FIN.md',mem.BEGIN+'\n- [ ] 未完成\n'+mem.END)
        self.reset(2)
        self.assertEqual(adep.state(self.repo)['status'],'completed')

    def test_failure_preserves_original(self):
        self.set_state(status='completed',stage='S9')
        p=self.put('TODO-FIN.md',mem.BEGIN+'\n旧任务\n'+mem.END)
        old=p.read_bytes()
        def fail(path,data):
            if path.name=='manifest.json':
                raise OSError('disk full')
            adep.atomic_write(path,data)
        with self.assertRaises(OSError):
            mem.archive(self.folder,self.repo/'.adep/runtime',adep.state(self.repo),fail,adep.check_documents)
        self.assertEqual(p.read_bytes(),old)

    def test_no_index_in_worktree(self):
        self.memory('reindex')
        self.assertEqual(self.ok('git','status','--porcelain').strip(),'')

    def test_verify_and_detect_archive_corruption(self):
        self.set_state(status='completed',stage='S9')
        self.reset()
        self.assertIn('1 份',self.memory('verify'))
        next((self.folder/'archive').rglob('HANDOFF.md')).write_bytes(b'changed')
        self.memory('verify',code=2)

    def test_history_rotation_and_private_records(self):
        for i in range(3):
            self.set_state(status='completed',stage='S9',reason=str(i))
            self.write_docs(f'交接轮次{i}')
            self.reset()
        self.assertIn('3 份',self.memory('verify'))
        self.assertEqual((self.folder/'TODO-FIN.md').read_bytes().count(b'archive/'),1)
        self.assertIn('交接轮次0',self.memory('search','交接轮次0'))
        self.assertEqual(len(list((self.repo/'.adep/runtime/history').glob('*.json'))),3)

    def test_archive_markers_in_example(self):
        self.set_state(status='completed',stage='S9')
        p=self.put('TODO-FIN.md','```md\n'+mem.BEGIN+'\nexample\n'+mem.END+'\n```')
        raw=p.read_bytes()
        self.reset(2)
        self.assertEqual(raw,p.read_bytes())

    def test_active_task_summary(self):
        self.set_state(tasks={str(i):{'owner':'worker'} for i in range(10000)})
        out=self.ok(sys.executable,str(base.SCRIPT),'state','show','--summary')
        self.assertLess(len(out),5000)
        self.assertIn('10000',out)
        self.assertIn('9999 ',self.memory('tasks','--offset','9999'))

    def test_role_priority_budget(self):
        self.put('modules/z.md','Module: z\nRole: frontend\nUI_RENDER')
        self.put('modules/a.md','Module: a\nRole: backend\nDB_INSERT')
        s=self.memory('context','--role','frontend','--limit','1','--budget','512')
        self.assertIn('UI_RENDER',s)
        self.assertNotIn('DB_INSERT',s)
        self.assertLessEqual(len(s),512)
