"""核对团队路由、角色职责契约与真实安装升级边界。"""
from pathlib import Path
import re
import unittest
from test_agents import BASE, ROLES, EXPECTED


class TeamGovernanceTests(unittest.TestCase):
    """检查可执行角色和主流程的连接，而不是仅统计 Markdown 文件。"""

    def test_role_specific_contracts(self):
        """每个角色具备独立专业输入、动作、禁区、证据和协作对象。"""
        bodies = set()
        for role in sorted(EXPECTED):
            with self.subTest(role=role):
                text = (ROLES / f'adep-{role}.md').read_text(encoding='utf-8')
                section = text.split('## 专业职责契约', 1)[1].split('## 交付与通信', 1)[0]
                for label in ('专业输入', '专业执行与判断', '职责禁区', '专项验收证据', '协作与移交'):
                    matches = re.findall(r'^- \*\*' + label + r'：\*\* (.+)$', section, re.M)
                    self.assertEqual(len(matches), 1)
                    self.assertGreater(len(matches[0]), 8)
                self.assertNotIn(section, bodies)
                bodies.add(section)
        self.assertEqual(len(bodies), 54)

    def test_routing_and_interface_lifecycle(self):
        """界面交付须连接产品/交互/视觉、实现、独立审查和真实视觉验证。"""
        rules = (BASE / 'CLAUDE.md').read_text(encoding='utf-8')
        guide = (BASE / '.adep/docs/team.zh-CN.md').read_text(encoding='utf-8')
        for role in EXPECTED:
            self.assertIn(f'`adep-{role}`', guide)
        for role in ('ux-designer', 'ui-designer', 'design-system', 'ui-reviewer', 'visual-qa'):
            self.assertIn(f'adep-{role}', rules)
        for phrase in ('设计规格', '实际截图', '职责覆盖矩阵', '不得仅凭构建通过', '不可验证'):
            self.assertIn(phrase, rules)
        names = set(re.findall(r'`adep-([a-z-]+)`', guide))
        self.assertEqual(names, EXPECTED)

    def test_critical_permission_separation(self):
        """独立审查不能写代码；视觉 QA 可运行但不是只读安全边界。"""
        for role in ('ui-reviewer', 'privacy-reviewer', 'delivery-coordinator', 'ux-designer'):
            text = (ROLES / f'adep-{role}.md').read_text(encoding='utf-8')
            head = text.split('---', 2)[1]
            self.assertNotIn('Bash', head)
            self.assertNotIn('Write', head)
        for role in ('visual-qa', 'ai-evaluator', 'compatibility-qa'):
            head = (ROLES / f'adep-{role}.md').read_text(encoding='utf-8').split('---', 2)[1]
            self.assertIn('Bash', head)
            self.assertNotIn('Edit', head)
        for role in ('design-system', 'security-engineer', 'sre', 'build-engineer'):
            head = (ROLES / f'adep-{role}.md').read_text(encoding='utf-8').split('---', 2)[1]
            self.assertIn('isolation: worktree', head)


if __name__ == '__main__':
    unittest.main()
