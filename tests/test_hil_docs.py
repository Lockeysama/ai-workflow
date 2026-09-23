"""HIL 协议文档的契约测试。

这些测试守住协议结构，不锁死具体措辞：触发时机、协议层规则、章节主线表和分层说明必须存在。
"""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parent.parent
HIL = ROOT / 'skills' / 'human-interface-language'

RULE_KEYS = ['每章一个问题', '顺序服从理解', '依据贴紧结论', '主张只讲一次', '横向内容归位', '命名保持同形', '首尾固定']
DOC_TYPES = ['审核或评审', '技术方案', '机制解释', '方案比较', '执行方案', '复盘']
SECTIONS = ['## 触发与分支', '## 协议层', '## 章节主线', '## 载体层', '## 验收层', '## 边界']


class ProtocolDocTests(unittest.TestCase):
    def setUp(self):
        self.skill = (HIL / 'SKILL.md').read_text(encoding='utf-8')
        self.frontmatter = re.match(r'\A---\n(.*?)\n---\n', self.skill, re.S).group(1)

    def test_description_covers_trigger_timing(self):
        self.assertIn('最终回答', self.frontmatter)
        self.assertIn('HTML', self.frontmatter)

    def test_sections_present(self):
        for section in SECTIONS:
            self.assertIn(section, self.skill, section)

    def test_protocol_rules_present(self):
        for key in RULE_KEYS:
            self.assertIn(key, self.skill, key)

    def test_document_types_present(self):
        for doc_type in DOC_TYPES:
            self.assertIn(doc_type, self.skill, doc_type)

    def test_branches_present(self):
        for branch in ['HTML 分支', '对话分支', '手动触发']:
            self.assertIn(branch, self.skill, branch)

    def test_carrier_layer_defers_to_protocol(self):
        generation = (HIL / 'references' / 'generation.md').read_text(encoding='utf-8')
        design = (HIL / 'references' / 'design-guide.md').read_text(encoding='utf-8')
        for text in (generation, design):
            self.assertIn('载体层', text)
            self.assertIn('../SKILL.md', text)

    def test_decision_summary_is_optional(self):
        generation = (HIL / 'references' / 'generation.md').read_text(encoding='utf-8')
        self.assertIn('可选用组件', generation)
        self.assertNotIn('为满足模板强行添加', generation)


if __name__ == '__main__':
    unittest.main()
