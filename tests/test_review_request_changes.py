"""review-request-changes 技能的契约测试。"""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parent.parent
RRC = ROOT / 'skills' / 'review-request-changes'


class ReviewRequestChangesTests(unittest.TestCase):
    def test_implicit_invocation_allowed_in_frontmatter_and_codex_yaml(self):
        skill_text = (RRC / 'SKILL.md').read_text(encoding='utf-8')
        fm = re.match(r'\A---\n(.*?)\n---\n', skill_text, re.S)
        self.assertIsNotNone(fm, 'Missing YAML frontmatter')
        self.assertNotRegex(fm.group(1), r'(?m)^disable-model-invocation:\s*true\s*$')
        yaml_text = (RRC / 'agents' / 'openai.yaml').read_text(encoding='utf-8')
        self.assertRegex(yaml_text, r'(?m)^\s*allow_implicit_invocation:\s*true\s*$')

    def test_core_arbitration_pillars_and_boundaries(self):
        skill_text = (RRC / 'SKILL.md').read_text(encoding='utf-8')
        for marker in (
            '严格只读',
            '同会话防护短隔离',
            'RC Arbiter',
            '代码与运行事实核验',
            '反过度设计核查',
            '反过度防御与爆炸半径核查',
            '真韧性底线',
            '设计偏离核查',
            'specs` 主仓',
            '跳过设计偏离核查',
            '采纳',
            '部分采纳（收窄改法）',
            '延后另开',
            '有据反驳',
            'PR 回复草稿',
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, skill_text)


if __name__ == '__main__':
    unittest.main()
