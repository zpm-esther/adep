"""验证真实角色部署、升级、冲突保护、隔离配置及旧版兼容；不访问用户环境。"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

BASE = Path(__file__).resolve().parents[1]
ROLES = BASE / 'agents'
EXPECTED_READ = {'product', 'architect', 'critic', 'security-reviewer', 'incident',
                 'reviewer', 'accessibility', 'release'}
EXPECTED_RESEARCH = {'researcher', 'dependency'}
EXPECTED_VERIFY = {'performance', 'reliability', 'qa'}
EXPECTED_WRITE = {'implementer', 'backend', 'frontend', 'mobile', 'api-integration',
                  'database', 'migration', 'data-engineer', 'ai-rag', 'distributed',
                  'network-protocol', 'embedded', 'devops', 'infrastructure', 'tester',
                  'refactor', 'docs'}
EXPECTED_READ |= {'privacy-reviewer', 'ui-reviewer', 'business-analyst', 'support-engineer', 'delivery-coordinator', 'ux-designer', 'ui-designer'}
EXPECTED_RESEARCH |= {'ux-researcher'}
EXPECTED_VERIFY |= {'data-analyst', 'compatibility-qa', 'ai-evaluator', 'visual-qa'}
EXPECTED_WRITE |= {'build-engineer', 'game', 'localization', 'test-automation', 'security-engineer', 'ml-engineer', 'observability', 'desktop', 'systems', 'sre', 'search-engineer', 'design-system'}
EXPECTED = EXPECTED_READ | EXPECTED_RESEARCH | EXPECTED_VERIFY | EXPECTED_WRITE


class RoleTests(unittest.TestCase):
    """在含空格和中文的临时目录模拟真实全局安装。"""

    def setUp(self):
        """隔离配置和工作目录，避免修改本机配置。"""
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.config = self.root / '配置 with spaces'
        self.config.mkdir()
        self.env = dict(os.environ, CLAUDE_CONFIG_DIR=str(self.config), PYTHONUTF8='1')

    def run_install(self, *args, script=None):
        """运行真实安装器并保留退出码及输出。"""
        return subprocess.run([sys.executable, str(script or BASE / 'install.py'), *args],
                              cwd=self.root, env=self.env, capture_output=True,
                              text=True, encoding='utf-8', timeout=30)

    def install_ok(self, *args, script=None):
        """断言实际安装命令通过。"""
        result = self.run_install(*args, script=script)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def test_role_catalogue_and_permissions(self):
        """逐角色核对原生字段、工具白名单、隔离和独立职责。"""
        self.assertEqual({p.stem.removeprefix('adep-') for p in ROLES.glob('*.md')}, EXPECTED)
        for name in EXPECTED:
            with self.subTest(role=name):
                text = (ROLES / f'adep-{name}.md').read_text(encoding='utf-8')
                pre, head, body = text.split('---', 2)
                self.assertEqual(pre, '')
                fields = dict(line.split(': ', 1) for line in head.strip().splitlines())
                self.assertEqual(fields['name'], f'adep-{name}')
                self.assertTrue(json.loads(fields['description']))
                self.assertEqual(fields['model'], 'inherit')
                tools = {'Read', 'Grep', 'Glob', 'SendMessage'}
                if name in EXPECTED_RESEARCH:
                    tools |= {'WebSearch', 'WebFetch'}
                if name in EXPECTED_VERIFY | EXPECTED_WRITE:
                    tools |= {'Bash', 'PowerShell'}
                if name in EXPECTED_WRITE:
                    tools |= {'Edit', 'Write'}
                    self.assertEqual(fields['isolation'], 'worktree')
                    self.assertIn('git rev-parse HEAD', body)
                else:
                    self.assertNotIn('isolation', fields)
                self.assertEqual(set(fields['tools'].split(', ')), tools)
                self.assertIn('不是主会话 Team Leader', body)
                self.assertIn('仅 Leader 有权接收成果', body)
                self.assertIn('专业交付', body)
                for section in ('专业输入', '专业执行与判断', '职责禁区', '专项验收证据', '协作与移交'):
                    self.assertIn(section, body)
                self.assertIn('不是主会话 Team Leader', body)
                self.assertNotIn('bypassPermissions', head)
        self.assertEqual(len(EXPECTED), 54)

    def test_install_preserves_foreign_and_is_idempotent(self):
        """保留用户角色与配置；重复安装不重复备份未变动角色。"""
        active = self.config / 'agents'; active.mkdir()
        foreign = active / 'custom.md'; foreign.write_text('custom content', encoding='utf-8')
        config = self.config / 'settings.json'
        config.write_text(json.dumps({'model':'custom', 'permissions':{'deny':['Bash(example)']},
            'hooks':{'SessionStart':[{'hooks':[{'type':'command','command':'echo foreign'}]}]}}), encoding='utf-8')
        self.install_ok('global')
        self.install_ok('agents', '--check')
        self.assertEqual(len(list(active.glob('adep-*.md'))), 54)
        for source in ROLES.glob('*.md'):
            self.assertEqual(source.read_bytes(), (active / source.name).read_bytes())
            self.assertEqual(source.read_bytes(), (self.config / 'hooks/adep/agents' / source.name).read_bytes())
        old = {p.name:p.stat().st_mtime_ns for p in active.glob('adep-*.md')}
        self.install_ok('global')
        self.assertEqual(old, {p.name:p.stat().st_mtime_ns for p in active.glob('adep-*.md')})
        self.assertEqual(foreign.read_text(encoding='utf-8'), 'custom content')
        self.assertFalse(list(active.glob('*.adep-backup-*')))
        result = json.loads(config.read_text(encoding='utf-8'))
        self.assertEqual(result['model'], 'custom')
        self.assertEqual(result['permissions']['deny'], ['Bash(example)'])
        self.assertEqual(len(result['hooks']['SessionStart']), 2)

    def test_managed_upgrade_backup_and_check(self):
        """修改已管理角色后自检失败，升级覆盖并恢复分发版本。"""
        self.install_ok('global')
        role = self.config / 'agents/adep-backend.md'
        old = role.read_bytes() + '\n自定义旧版内容\n'.encode()
        role.write_bytes(old)
        self.assertEqual(self.run_install('agents','--check').returncode, 2)
        self.install_ok('global')
        self.assertEqual(role.read_bytes(), (ROLES / role.name).read_bytes())
        self.assertFalse(list(role.parent.glob(role.name + '.adep-backup-*')))
        self.install_ok('agents', '--check')

    def test_unmanaged_collision_rejected_before_global_changes(self):
        """第三方同名文件不能被覆盖，原 settings 和 CLAUDE 不变。"""
        active = self.config / 'agents'; active.mkdir()
        foreign = active / 'adep-backend.md'; foreign.write_text('custom role', encoding='utf-8')
        settings = self.config / 'settings.json'; settings.write_text('{}', encoding='utf-8')
        rules = self.config / 'CLAUDE.md'; rules.write_text('custom rules', encoding='utf-8')
        result = self.run_install('global')
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn('同名角色', result.stderr)
        self.assertEqual(settings.read_text(encoding='utf-8'), '{}')
        self.assertEqual(rules.read_text(encoding='utf-8'), 'custom rules')
        self.assertEqual(foreign.read_text(encoding='utf-8'), 'custom role')
        self.assertFalse((self.config / 'hooks').exists())

    def test_alias_collision(self):
        """同一角色用其他文件名声明时仍拒绝覆盖或重复加载。"""
        active = self.config / 'agents'; active.mkdir()
        alias = active / 'different.md'
        alias.write_text('---\nname: "adep-backend"\ndescription: mine\n---\ncustom', encoding='utf-8')
        result = self.run_install('global')
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn('其他文件声明同名角色', result.stderr)
        self.assertEqual(list(active.iterdir()), [alias])

    def test_missing_source_preflight(self):
        """缺少任一角色时安装失败，不写入全局配置。"""
        source = self.root / 'copy'
        shutil.copytree(BASE, source, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        (source / 'agents/adep-critic.md').unlink()
        result = self.run_install('global', script=source / 'install.py')
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn('adep-critic.md', result.stderr)
        self.assertEqual(list(self.config.iterdir()), [])

    def test_installed_initializer_and_role_check(self):
        """安装后的工具不依赖发布目录；保留用户 CLAUDE 选项仍部署角色。"""
        rules = self.config / 'CLAUDE.md'; rules.write_text('custom rules', encoding='utf-8')
        self.install_ok('global', '--keep-claude')
        self.assertEqual(rules.read_text(encoding='utf-8'), 'custom rules')
        script = self.config / 'hooks/adep/install.py'
        self.install_ok('agents','--check',script=script)
        self.install_ok('global','--keep-claude',script=script)
        self.assertEqual(rules.read_text(encoding='utf-8'), 'custom rules')
        self.assertEqual(len(list((self.config / 'agents').glob('adep-*.md'))), 54)

    def test_role_symlink_protection(self):
        """不跟随用户级角色符号链接写入外部文件。"""
        active = self.config / 'agents'; active.mkdir()
        outside = self.root / 'outside'; outside.write_text('unchanged', encoding='utf-8')
        link = active / 'adep-backend.md'
        try:
            link.symlink_to(outside)
        except (OSError, NotImplementedError):
            self.skipTest('当前平台不允许创建符号链接')
        result = self.run_install('global')
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertEqual(outside.read_text(encoding='utf-8'), 'unchanged')
        self.assertTrue(link.is_symlink())
        self.assertFalse((self.config / 'settings.json').exists())


if __name__ == '__main__':
    unittest.main()
