"""全局安装和按需阅读入口使用独立的临时配置，不读取用户配置。"""
import json
from pathlib import Path
import re
import shutil
import unittest

import test_agents as fixture


class UpgradeTests(unittest.TestCase):
    setUp = fixture.RoleTests.setUp
    run_install = fixture.RoleTests.run_install
    install_ok = fixture.RoleTests.install_ok

    def test_compact_full_coverage_and_roundtrip(self):
        self.install_ok('global','--compact')
        target = self.config/'hooks/adep'
        full = (fixture.BASE/'CLAUDE.md').read_bytes()
        rules = self.config / 'CLAUDE.md'
        entry = rules.read_text(encoding='utf-8')
        self.assertLess(len(entry.splitlines()), 200)
        self.assertLess(len(entry.encode()), len(full)//5)
        # 安装器会将 Windows 8.3 短路径规范化，断言使用同一实际目标路径。
        self.assertIn(str((target/'CLAUDE.md').resolve()),entry)
        self.assertNotIn('{{',entry)
        self.assertEqual(full,(target/'CLAUDE.md').read_bytes())
        cursor = 1
        lines = full.decode().splitlines()
        for start,end,heading in re.findall(r'^\| (\d+)–(\d+) \| (.+) \|$',entry,re.M):
            self.assertEqual(cursor,int(start))
            self.assertEqual(lines[cursor-1].lstrip('# '),heading)
            cursor = int(end)+1
        self.assertEqual(cursor,len(lines)+1)
        self.install_ok('agents','--check')
        self.install_ok('global','--compact',script=target/'install.py')
        self.assertEqual(entry,rules.read_text(encoding='utf-8'))
        self.install_ok('global',script=target/'install.py')
        self.assertEqual(rules.read_bytes(),full)
        self.assertFalse(list(self.config.glob('CLAUDE.md.adep-backup-*')))

    def test_unrelated_hook_mentioning_adep_is_not_deleted(self):
        settings = self.config/'settings.json'
        other = {'type':'command','command':'echo "/hooks/adep/adep.py"'}
        settings.write_text(json.dumps({'hooks':{'Stop':[{'hooks':[other]}]}}))
        self.install_ok('global')
        saved = settings.read_bytes()
        old = list(self.config.glob('settings.json.adep-backup-*'))
        self.install_ok('global')
        self.assertEqual(settings.read_bytes(),saved)
        hooks = json.loads(saved)['hooks']['Stop']
        self.assertIn(other,[h for group in hooks for h in group['hooks']])
        self.assertEqual(old,list(self.config.glob('settings.json.adep-backup-*')))

    def test_incomplete_bundle_cannot_partially_upgrade(self):
        source = self.root/'bundle'
        shutil.copytree(fixture.BASE,source)
        (source/'templates/HANDOFF.md').unlink()
        self.assertEqual(self.run_install('global',script=source/'install.py').returncode,2)
        self.assertEqual(list(self.config.iterdir()),[])

    def test_refuse_linked_global_destination_before_install(self):
        outside = self.root/'mine'
        outside.write_text('custom')
        path = self.config/'CLAUDE.md'
        try:
            path.symlink_to(outside)
        except (OSError, NotImplementedError):
            self.skipTest('当前环境无法创建符号链接')
        self.assertEqual(self.run_install('global').returncode,2)
        self.assertEqual(outside.read_text(),'custom')
        self.assertEqual(list(self.config.iterdir()),[path])

    def test_entry_flags_are_exclusive(self):
        self.assertEqual(self.run_install('global','--compact','--keep-claude').returncode,2)
        self.assertEqual(list(self.config.iterdir()),[])

    def test_independent_judgment_and_role_counterexamples(self):
        text = (fixture.BASE/'CLAUDE.md').read_text(encoding='utf-8')
        for phrase in ('追问原因','新增约束','改判条件','异议','独立判断','可选扩展','同一版本'):
            self.assertIn(phrase,text)
        challenges=[]
        for path in sorted(fixture.ROLES.glob('adep-*.md')):
            body = path.read_text(encoding='utf-8')
            self.assertIn('独立判断',body,path.name)
            matches = re.findall(r'^\*\*反例核查\*\* (.+)$', body, re.M)
            self.assertEqual(len(matches),1,path.name)
            challenges.extend(matches)
        self.assertEqual(len(set(challenges)),54)


    def test_user_notes_with_embedded_examples_stay_in_place(self):
        from hooks.adep import TODO_SECTIONS, HANDOFF_SECTIONS
        from install import migrate_legacy
        (self.root/'.adep').mkdir()
        for name, headings in [('TODO.md',TODO_SECTIONS),('HANDOFF.md',HANDOFF_SECTIONS)]:
            (self.root/name).write_text('用户自有文档\n```md\n'+'\n'.join('## '+h for h in headings)+'\n```\n',encoding='utf-8')
        before = [p.read_bytes() for p in sorted(self.root.glob('*.md'))]
        migrate_legacy(self.root)
        self.assertEqual(before,[p.read_bytes() for p in sorted(self.root.glob('*.md'))])
        self.assertEqual(list((self.root/'.adep').iterdir()),[])

    def test_conflicting_legacy_pair_is_checked_before_hook_write(self):
        import os
        import subprocess
        env = {'GIT_CONFIG_GLOBAL':os.devnull,'GIT_CONFIG_NOSYSTEM':'1'}
        self.env.update(env)
        self.install_ok('global')
        subprocess.run(['git','init','-q'],cwd=self.root,env=self.env,check=True)
        (self.root/'.adep').mkdir()
        for name in ('TODO.md','HANDOFF.md'):
            shutil.copy2(fixture.BASE/'templates'/name,self.root/name)
        existing = self.root/'.adep/TODO.md'
        existing.write_text('existing')
        result=self.run_install('repo','.','--init')
        self.assertEqual(result.returncode,2,result.stdout)
        self.assertEqual(existing.read_text(),'existing')
        self.assertTrue((self.root/'TODO.md').is_file())
        self.assertFalse((self.root/'.git/hooks/pre-push').exists())
        self.assertFalse((self.root/'.adep/state.json').exists())
