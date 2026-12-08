"""review-first-principles 技能与代码 Review 模板的契约测试。"""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
RFP = ROOT / 'skills' / 'review-first-principles'
HIL = ROOT / 'skills' / 'human-interface-language'


class ReviewFirstPrinciplesTests(unittest.TestCase):
    def test_manual_invocation_enforced_in_frontmatter_and_codex_yaml(self):
        skill_text = (RFP / 'SKILL.md').read_text(encoding='utf-8')
        fm = re.match(r'\A---\n(.*?)\n---\n', skill_text, re.S)
        self.assertIsNotNone(fm, 'Missing YAML frontmatter')
        self.assertRegex(fm.group(1), r'(?m)^disable-model-invocation:\s*true\s*$')
        yaml_text = (RFP / 'agents' / 'openai.yaml').read_text(encoding='utf-8')
        self.assertRegex(yaml_text, r'(?m)^\s*allow_implicit_invocation:\s*false\s*$')

    def test_core_review_pillars_and_readonly_boundary(self):
        skill_text = (RFP / 'SKILL.md').read_text(encoding='utf-8')
        for marker in (
            '第一性原理', '端到端骨架', 'N+1 接入方测试', '反伪造占位数据', '规模物理账', '反过度设计', '反过度防御',
            '真韧性底线', '禁止流程教条式过度评审', '避免评审结果自身过度防御、过度设计',
            'Blocker', 'Advisory', '只读审查',
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, skill_text)

    def test_code_review_body_template_renders_and_passes_hil_check(self):
        script = HIL / 'scripts' / 'hil.py'
        tpl = HIL / 'assets' / 'code-review-body.html'
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / 'code-review-sample.html'
            subprocess.run(
                [sys.executable, '-B', str(script), 'render',
                 '--content', str(tpl),
                 '--title', '代码 Review 模板示例',
                 '--summary', '校验代码 Review 正文模板的结构完整性。',
                 '--output', str(out)],
                cwd=ROOT, check=True,
            )
            res = subprocess.run(
                [sys.executable, '-B', str(script), 'check', str(out)],
                cwd=ROOT, check=True, capture_output=True, text=True,
            )
            payload = json.loads(res.stdout)
            self.assertTrue(payload['ok'], payload)
            self.assertEqual(payload['errors'], [])


if __name__ == '__main__':
    unittest.main()
