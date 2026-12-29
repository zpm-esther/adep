"""Full installed CLI, isolated Git fixtures and small, explicit read budgets."""
from pathlib import Path
import json
import re
import sqlite3
import sys
import unittest

import test_adep as base
import test_delivery as delivery
import test_memory as knowledge
from hooks import adep, adep_memory as mem


class Progressive(unittest.TestCase):
    setUp=base.GateTests.setUp
    ok=base.GateTests.ok
    cmd=base.GateTests.cmd
    hook=base.GateTests.hook
    write_docs=base.GateTests.write_docs
    commit=base.GateTests.commit
    set_state=base.GateTests.set_state
    change=delivery.DeliveryTests.change
    folder=knowledge.KnowledgeTests.folder
    put=knowledge.KnowledgeTests.put
    memory=knowledge.KnowledgeTests.memory
    reset=knowledge.KnowledgeTests.reset

    def pages(self,*args):
        offset=0
        while True:
            data=self.memory(*args,'--budget','256','--limit','50','--offset',str(offset))
            self.assertLessEqual(len(data),256)
            yield data
            match=re.search(r'^下一页 --offset (\d+)$',data,re.M)
            if not match:
                break
            self.assertLess(offset,int(match[1]))
            offset=int(match[1])
            self.assertLess(offset,100)

    def test_new_and_compact_sessions_with_long_handoff(self):
        tasks={'T'+str(i):dict(owner='actor',status='active' if i%1000==999 else 'accepted',
                                scope='start '+str(i)+'x'*300) for i in range(10000)}
        tasks['blocked-last']=dict(owner='worker',status='blocked',remaining='外部依赖待核实')
        self.set_state(stage='S5',level='L1',tasks=tasks,revision=42)
        self.put('HANDOFF.md','\ufeff## 当前目标与范围\r\n验证查询\r\n'+'a'*1000000+
                 '\r\n## 阻塞与风险\r\n请求缺少幂等键\r\n## 权限与交接边界\r\n仅限测试库\r\n## 立即执行步骤\r\n按单号对账')
        self.put('TODO.md','## 任务状态\n'+'- [x] 完成记录\n'*25000+'- [ ] 复核中间状态')
        self.put('TODO-FIN.md','仅限历史记录')
        for source in ('startup','compact'):
            result=self.hook('SessionStart',source=source,session_id='test').stdout
            for token in ('blocked-last','外部依赖待核实','请求缺少幂等键','仅限测试库','按单号对账','复核中间状态'):
                self.assertIn(token,result)
            self.assertNotIn('仅限历史记录',result)
            self.assertLess(len(result),2200)
            self.assertIn('--open --offset 4 --revision 42',result)
        self.assertFalse((self.folder/'runtime').exists())

    def test_open_order_and_revision(self):
        items={str(i):dict(status='accepted' if i%2 else 'active',scope='x'*900) for i in range(18)}
        items.update(review=dict(status='ready_for_review'),late=dict(status='blocked',attempt='2'))
        self.set_state(tasks=items,revision=7)
        summary=self.ok(sys.executable,str(base.SCRIPT),'state','show','--summary')
        self.assertLess(summary.index('late '),summary.index('review '))
        self.assertIn('--open --offset 8 --revision 7',summary)
        shown='\n'.join(self.pages('tasks','--open','--revision','7'))
        self.assertEqual(re.findall(r'^(\w+) \w+ attempt=',shown,re.M),['late','review']+[str(n) for n in range(0,18,2)])
        self.assertIn('late blocked attempt=2',shown)
        self.change('update',stage='S7')
        self.memory('tasks','--open','--revision','7',code=2)

    def test_outline_real_headings_and_char_offsets(self):
        self.put('docs/guide.md','\ufeff# 文档\r\n~~~md\r\n## 假标题\r\n- [ ] 假任务\r\n~~~\r\n'+
                 '甲'*8192+'## 非标题\r\n## 测试\r\n- [~] 未验证\r\n')
        out=self.memory('outline','docs/guide.md')
        self.assertNotIn('假',out)
        self.assertNotIn('非标题',out)
        self.assertIn('未验证',out)
        pos=re.search(r'@(\d+) ## 测试',out)[1]
        self.assertTrue(self.memory('page','docs/guide.md','--offset',pos).startswith('## 测试\n'))

    def test_startup_limit_explicit_outline_can_continue(self):
        self.put('HANDOFF.md','## 任务进度\n'+'A'*2001000+'\n## 阻塞与风险\n核对退款')
        self.assertIn('扫描未到底',self.hook('SessionStart').stdout)
        self.assertIn('阻塞与风险',self.memory('outline','HANDOFF.md'))

    def test_limits_keep_real_cursor_and_all_sources(self):
        for i in range(9):
            self.put(f'docs/item{i}.md','唯一'+str(i)+'b'*900)
        pages=list(self.pages('search','唯一'))
        hits=re.findall(r'docs/item(\d+).md @0','\n'.join(pages))
        self.assertEqual(hits,list('012345678'))
        self.assertNotIn('下一页 --offset',pages[-1])

    def test_six_layers_and_archive_cache_separation(self):
        paths={'rules':'CONSTRAINTS.md','current':'tasks/item.md','module':'docs/api.md',
               'decision':'decisions/001.md','evidence':'reviews/result.md','history':'archive/log.md'}
        for layer,name in paths.items():
            self.put(name,'marker-'+layer)
        for level in paths:
            command='search' if level=='history' else 'context'
            out=self.memory(command,'--layer',level)
            self.assertEqual(re.findall('marker-([a-z]+)',out),[level])
        self.put('docs/history/ancient.md','legacy-message')
        self.put('TODO-FIN.md','legacy-message')
        self.memory('reindex')
        self.assertNotIn('legacy-message',self.memory('context','--limit','50'))
        self.assertNotIn('legacy-message',self.memory('search','legacy-message','--current'))
        self.assertEqual(self.memory('search','legacy-message').count('[历史]'),2)
        self.memory('context','--layer','history',code=2)
        self.memory('search','--current','--layer','history',code=2)

    def test_cold_reads_skip_unrelated_layers(self):
        self.put('CONSTRAINTS.md','约束')
        self.put('evidence/result.md','检查记录')
        self.put('archive/log.md','归档')
        self.put('docs/history/past.md','历史')
        cache=self.folder/'runtime/memory-v2.sqlite'
        self.memory('context','--layer','rules')
        with sqlite3.connect(cache) as db:
            self.assertEqual(db.execute('SELECT path FROM docs').fetchall(),[('CONSTRAINTS.md',)])
        db.close()
        self.memory('context')
        with sqlite3.connect(cache) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM docs WHERE layer='history'").fetchone()[0],0)
        db.close()
        self.assertTrue(self.ok('git','check-ignore','.adep/runtime/memory-v2.sqlite').strip())
        self.assertFalse((self.repo/'.git/adep/memory-v2.sqlite').exists())

    def test_module_and_role_skip_repeated_intro(self):
        self.put('CONSTRAINTS.md','已读约束')
        self.put('modules/a.md','Module: a\nDepends: b\n源模块')
        self.put('docs/b.md','Module: b\nRole: backend, adep-tester\n被依赖模块')
        self.put('docs/z.md','Module: z\n无关说明')
        out=self.memory('context','--module','a','--role','tester','--focus')
        self.assertLess(out.index('被依赖模块'),out.index('源模块'))
        for word in ('已读约束','初始交付','无关说明'):
            self.assertNotIn(word,out)

    def test_old_material_and_examples_do_not_override_decisions(self):
        self.put('decisions/a.md','Decision: A\n现行文本')
        self.put('docs/howto.md','Supersedes: A\n```\nDecision: A\nModule: wrong\nDepends: bad\n```')
        self.put('TODO-FIN.md','Supersedes: A')
        self.put('decisions/b.md','Decision: B\nSupersedes: A\nValid-Until: 2000-01-01')
        out=self.memory('context')
        self.assertIn('现行文本',out)
        self.assertIn('过期',out)
        self.assertNotIn('缺少模块 bad',self.memory('audit'))

    def test_read_source_when_main_corrupt(self):
        path=self.put('state.json','{broken')
        self.put('docs/note.md','恢复依据')
        self.assertIn('恢复依据',self.memory('page','docs/note.md'))
        self.assertIn('恢复依据',self.memory('search','恢复依据'))
        self.memory('tasks',code=2)
        self.assertEqual(path.read_bytes(),b'{broken')

    def test_preserve_existing_business_docs(self):
        path=self.repo/'docs/existing.md'
        path.parent.mkdir()
        path.write_bytes(b'user-only')
        self.assertTrue((self.folder/'docs').is_dir())
        self.put('docs/existing.md','非业务文档')
        self.ok(sys.executable,str(base.BASE/'install.py'),'repo','.','--init')
        self.memory('init')
        self.assertEqual(path.read_bytes(),b'user-only')
        self.assertIn('非业务文档',self.memory('page','docs/existing.md'))
        self.assertNotIn('user-only',self.memory('search','user-only'))
        for name in ('docs/../../docs/existing.md','docs/../runtime/log.md','docs/..\\runtime/log.md','docs/C:/foo.md'):
            self.memory('page',name,code=2)

    def test_link_refused_before_write(self):
        outside=self.base/'elsewhere'
        outside.mkdir()
        folder=self.folder/'docs'
        folder.rmdir()
        try:
            folder.symlink_to(outside,target_is_directory=True)
        except (OSError,NotImplementedError):
            self.skipTest('directory links unavailable')
        self.assertEqual(self.cmd(sys.executable,str(base.BASE/'install.py'),'repo','.','--init').returncode,2)
        self.memory('init',code=2)
        self.memory('context',code=2)
        self.memory('page','docs/file.md',code=2)
        self.assertEqual(list(outside.iterdir()),[])

    def test_archive_wont_move_open_work(self):
        self.set_state(status='completed',stage='S9')
        for line in ('-    [ ] 未完成','+ [~] 未完成','> - [ ] 未完成','1. [ ] 未完成','  ## 关键标题'):
            path=self.put('TODO-FIN.md',mem.BEGIN+'\n'+line+'\n'+mem.END)
            prior=path.read_bytes()
            self.reset(code=2)
            self.assertEqual(path.read_bytes(),prior)
            self.assertEqual(adep.state(self.repo)['status'],'completed')

    def test_docs_part_of_delivery_but_private_products_are_not(self):
        root=self.repo.resolve()
        original=adep.source_snapshot(root)
        self.memory('reindex')
        self.assertEqual(original,adep.source_snapshot(root))
        file=self.put('docs/work.md','version 1')
        current=adep.source_snapshot(root)
        self.assertNotEqual(original,current)
        self.ok('git','add','.adep/docs/work.md')
        staged=adep.source_snapshot(root)
        self.assertNotEqual(current,staged)
        file.write_bytes(b'new')
        self.assertNotEqual(staged,adep.source_snapshot(root))

    def test_legacy_recovery_is_local_read_only(self):
        legacy=self.repo/'.git/adep/state.backup.json'
        legacy.parent.mkdir(exist_ok=True)
        data=json.dumps(dict(tasks={},status='active',stage='S5',revision=8)).encode()
        legacy.write_bytes(data)
        self.put('state.json','invalid')
        self.ok(sys.executable,str(base.SCRIPT),'state','recover','--confirm')
        self.assertEqual(legacy.read_bytes(),data)
        self.assertEqual(adep.state(self.repo)['status'],'blocked')
        self.assertEqual(adep.state(self.repo)['stage'],'S5')
        self.assertTrue(list((self.folder/'runtime').glob('state.corrupt-*')))

    def test_changed_backup_rejected_even_if_valid_json(self):
        self.set_state(level='L1')
        self.change('update',stage='S7')
        self.put('runtime/state.backup.json','{"status":"active","stage":"S1","tasks":{}}')
        main=self.put('state.json','invalid')
        self.assertEqual(self.cmd(sys.executable,str(base.SCRIPT),'state','recover','--confirm').returncode,2)
        self.assertEqual(main.read_bytes(),b'invalid')

    def test_recovery_from_another_worktree_refused(self):
        self.set_state(level='L1')
        self.change('update',stage='S7')
        target=self.repo/'.adep/runtime/state-revision.json'
        record=json.loads(target.read_bytes())
        record['worktree']=adep.digest({'root':str(self.repo.resolve()/'other')})
        target.write_text(json.dumps(record),encoding='utf8')
        self.put('state.json','invalid')
        self.assertEqual(self.cmd(sys.executable,str(base.SCRIPT),'state','recover','--confirm').returncode,2)

    def test_lookup_does_not_lock_state_writers(self):
        self.put('docs/rules.md','索引读取')
        with adep.state_lock(self.repo.resolve()):
            self.assertIn('索引读取',self.memory('search','索引读取'))
            self.assertIn('索引读取',self.memory('page','docs/rules.md'))
            self.assertIn('全部',self.memory('tasks'))

    def test_private_hard_link_not_exposed_as_docs(self):
        path=self.folder/'docs/disguised.md'
        try:
            path.hardlink_to(self.folder/'state.json')
        except (OSError,NotImplementedError):
            self.skipTest('hard links unavailable')
        self.memory('page','docs/disguised.md',code=2)
        self.memory('search','status',code=2)
        self.assertEqual(adep.state(self.repo)['status'],'idle')

    def test_missing_manifest_is_not_clean_history(self):
        self.set_state(status='completed',stage='S9')
        self.reset()
        next((self.folder/'archive').rglob('manifest.json')).unlink()
        self.memory('verify',code=2)
        self.assertTrue(next((self.folder/'archive').rglob('HANDOFF.md')).is_file())

    def test_refuse_writes_to_tracked_state(self):
        main=self.folder/'state.json'
        self.ok('git','add','-f','.adep/state.json')
        original=main.read_bytes()
        self.change('update',status='active',stage='S1',level='L1',expected=2)
        self.assertEqual(main.read_bytes(),original)

    def test_self_supersession_does_not_hide_record(self):
        self.put('decisions/a.md','Decision: A\nSupersedes: A\n待确认原文')
        self.assertIn('自我替代',self.memory('audit'))
        self.assertIn('待确认原文',self.memory('context'))
