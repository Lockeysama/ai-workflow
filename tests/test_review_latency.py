"""review-latency 技能的契约测试。"""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parent.parent
RL = ROOT / 'skills' / 'review-latency'


class ReviewLatencyTests(unittest.TestCase):
    def test_manual_invocation_enforced_in_frontmatter_and_codex_yaml(self):
        skill_text = (RL / 'SKILL.md').read_text(encoding='utf-8')
        fm = re.match(r'\A---\n(.*?)\n---\n', skill_text, re.S)
        self.assertIsNotNone(fm, 'Missing YAML frontmatter')
        self.assertRegex(fm.group(1), r'(?m)^disable-model-invocation:\s*true\s*$')
        yaml_text = (RL / 'agents' / 'openai.yaml').read_text(encoding='utf-8')
        self.assertRegex(yaml_text, r'(?m)^\s*allow_implicit_invocation:\s*false\s*$')

    def test_core_latency_pillars_estimation_honesty_and_boundaries(self):
        skill_text = (RL / 'SKILL.md').read_text(encoding='utf-8')
        for marker in (
            '只读审查',
            '无运行时执行链路变更，跳过延迟评估',
            '关键路径',
            '改前（Before）',
            '改后（After）',
            '严禁无依据编造精确毫秒数',
            '避免评审建议过度优化、过度防御与过度设计',
            'Blocker',
            'Advisory',
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, skill_text)


if __name__ == '__main__':
    unittest.main()
