"""备份清理只操作隔离配置目录。"""
import unittest
from pathlib import Path
import test_agents as base


class BackupTests(unittest.TestCase):
    setUp=base.RoleTests.setUp
    run_install=base.RoleTests.run_install
    install_ok=base.RoleTests.install_ok

    def history(self,path):
        return sorted(path.parent.glob(path.name+'.adep-backup-*'))

    def seed(self,path):
        result=[]
        for n in range(4):
            item=path.with_name(path.name+f'.adep-backup-20251201-10000{n}-000000')
            item.write_text(str(n),encoding='utf-8')
            result.append(item)
        return result

    def test_zero_each_after_three_changes(self):
        self.install_ok('global')
        paths=[self.config/p for p in ('CLAUDE.md','hooks/adep/CLAUDE.md','agents/adep-backend.md',
                 'hooks/adep/agents/adep-backend.md','hooks/adep/templates/TODO.md','hooks/adep/adep.py')]
        for n in range(3):
            for p in paths:
                p.write_bytes(p.read_bytes()+f'\nedit {n}'.encode())
            (self.config/'settings.json').write_text('{"model":"version-'+str(n)+'"}')
            self.install_ok('global')
        for p in paths:
            files=self.history(p)
            self.assertEqual(files,[])
        settings=self.history(self.config/'settings.json')
        self.assertEqual(settings,[])
        self.assertIn(b'version-2',(self.config/'settings.json').read_bytes())
        self.install_ok('global')
        self.assertEqual(settings,self.history(self.config/'settings.json'))

    def test_preview_and_legacy_cleanup(self):
        self.install_ok('global')
        p=self.config/'CLAUDE.md'
        old=self.seed(p)
        foreign=self.seed(self.config/'custom.md')
        manual=self.config/'CLAUDE.md.adep-backup-my-copy'
        manual.write_text('keep')
        invalid=self.config/'CLAUDE.md.adep-backup-20251399-456789-000000'
        invalid.write_text('keep')
        for i,f in enumerate(old):
            import os
            os.utime(f,(1700000000-i,1700000000-i))
        output=self.install_ok('backups','--preview').stdout
        self.assertIn(old[0].name,output)
        self.assertIn(old[-1].name,output)
        self.assertTrue(all(f.exists() for f in old))
        self.install_ok('global')
        self.assertEqual([f for f in old if f.exists()],[])
        self.assertTrue(all(f.exists() for f in foreign+[manual,invalid]))

    def test_failed_preflight_does_not_prune(self):
        self.install_ok('global')
        old=self.seed(self.config/'CLAUDE.md')
        (self.config/'agents/adep-backend.md').write_text('unmanaged')
        self.assertEqual(self.run_install('global').returncode,2)
        self.assertTrue(all(f.exists() for f in old))

    def test_separate_configuration_locations(self):
        self.install_ok('global')
        old=self.seed(self.config/'settings.json')
        outside=self.seed(self.root/'settings.json')
        installed=self.config/'hooks/adep/install.py'
        self.install_ok('global','--keep-claude',script=installed)
        self.assertEqual([f for f in old if f.exists()],[])
        self.assertTrue(all(f.exists() for f in outside))

