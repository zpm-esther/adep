"""Cross-language guidance must not become an acceptance gate."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from hooks.adep_quality import REFERENCES,interpret

BASE=Path(__file__).resolve().parents[1]


class Quality(unittest.TestCase):
    def test_thresholds(self):
        for k,(_,low,high) in REFERENCES.items():
            self.assertNotIn('可留意',interpret({k:low}))
            self.assertIn('可留意',interpret({k:high}))
            self.assertIn('建议重点看',interpret({k:high+1}))

    def test_short_risky(self):
        out=interpret({'method':9,'signals':['effects','flags']})
        self.assertIn('副作用',out)
        self.assertIn('行为开关',out)

    def test_no_invented_scores(self):
        self.assertNotIn('认知复杂度',interpret({'method':61}))

    def test_invalid(self):
        for item in [{},{'method':-1},{'class':True},{'other':3},{'signals':['fake']}]:
            with self.assertRaises(ValueError):
                interpret(item)

    def test_batch(self):
        p=subprocess.run([sys.executable,str(BASE/'hooks/adep.py'),'quality','--stdin'],
            input=b'\xef\xbb\xbf[{"name":"parse.c","method":99},{"name":"View.swift","file":900}]',
            capture_output=True,check=True)
        self.assertIn(b'View.swift',p.stdout)
        self.assertIn(b'parse.c',p.stdout)

    def test_no_writes_and_advisory(self):
        with tempfile.TemporaryDirectory() as tmp:
            env=dict(os.environ,CLAUDE_CONFIG_DIR=tmp,PYTHONDONTWRITEBYTECODE='1')
            p=subprocess.run([sys.executable,str(BASE/'hooks/adep.py'),'quality','--method','5000',
                '--nesting','15'],cwd=tmp,env=env,capture_output=True,check=True)
            self.assertIn('仅供审查',p.stdout.decode())
            self.assertEqual(list(Path(tmp).iterdir()),[])

    def test_installed_entry(self):
        with tempfile.TemporaryDirectory() as tmp:
            env=dict(os.environ,CLAUDE_CONFIG_DIR=tmp,PYTHONUTF8='1')
            for flags in ([],['--compact']):
                subprocess.run([sys.executable,str(BASE/'install.py'),'global',*flags],
                                cwd=tmp,env=env,capture_output=True,check=True)
                rules=(Path(tmp)/'CLAUDE.md').read_text(encoding='utf8')
                self.assertIn('单一数值不能导致拒收',rules)
                subprocess.run([sys.executable,str(Path(tmp)/'hooks/adep/adep.py'),'quality',
                                '--signal','fragmented'],cwd=tmp,env=env,capture_output=True,check=True)
