"""HIL 协议文档的契约测试。

这些测试守住协议结构与文档分支：触发与载体分支、协议层规则、可裁剪主线和分层说明必须存在。
非 Review 主线维持原契约；内容语义与真实请求的路由仍需走读检查。
"""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parent.parent
HIL = ROOT / 'skills' / 'human-interface-language'

RULE_KEYS = ['每章一个问题', '顺序服从理解', '依据贴紧结论', '主张只讲一次', '横向内容归位', '命名保持同形', '首尾服务任务']
DEFAULT_MAINLINES = {
    '审核或评审': '判断与范围 → 现状与证据 → 关键机制与问题 → 取舍与边界 → 验证与待决事项',
    '技术方案': '目标与判断 → 整体架构 → 正常与异常流程 → 接口及关键取舍 → 实施与验证',
    '机制解释': '核心直觉 → 机制 → 例子 → 失效边界 → 易混淆点',
    '方案比较': '判断与条件 → 比较维度与差异 → 适用边界 → 未决选择',
    '执行方案': '目标与前置条件 → 步骤 → 分支与失败处理 → 完成判断',
    '复盘': '结果差异 → 事实证据 → 原因假设 → 可迁移判断 → 重开条件',
}
DOC_TYPES = ['方案 Review', *DEFAULT_MAINLINES]
SECTIONS = ['## 触发与分支', '## 协议层', '## Review 文档', '## 章节主线', '## 载体层', '## 验收层', '## 边界']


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

    def test_non_review_mainlines_remain_unchanged(self):
        section = self.skill.split('## 章节主线\n', 1)[1].split('\n## ', 1)[0]
        rows = dict(re.findall(r'^\| ([^|]+?) \| ([^|]+?) \|$', section, re.M))
        for doc_type, mainline in DEFAULT_MAINLINES.items():
            with self.subTest(doc_type=doc_type):
                self.assertEqual(rows[doc_type], mainline)

    def _assert_links_to(self, source: Path, target: Path):
        links = re.findall(r'\]\(([^)]+)\)', source.read_text(encoding='utf-8'))
        self.assertTrue(
            any((source.parent / link.split('#')[0]).resolve() == target.resolve()
                for link in links if '://' not in link and not link.startswith('#')),
            f'{source.name} should link to {target.name}',
        )

    def test_review_guidance_is_reachable_from_each_content_entry(self):
        review = HIL / 'references' / 'review-document.md'
        self.assertTrue(review.is_file())
        for path in (HIL / 'SKILL.md', HIL / 'references' / 'generation.md',
                     HIL / 'references' / 'design-guide.md',
                     HIL / 'references' / 'review-fidelity.md'):
            with self.subTest(entry=path.name):
                self._assert_links_to(path, review)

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

    def test_code_review_entry_and_template_are_reachable(self):
        entry_doc = HIL / 'references' / 'code-review-entry.md'
        spec_entry_doc = HIL / 'references' / 'spec-review-entry.md'
        body_tpl = HIL / 'assets' / 'code-review-body.html'
        self.assertTrue(entry_doc.is_file())
        self.assertTrue(spec_entry_doc.is_file())
        self.assertTrue(body_tpl.is_file())
        for path in (HIL / 'SKILL.md', HIL / 'references' / 'review-document.md'):
            with self.subTest(entry=path.name):
                self._assert_links_to(path, entry_doc)
                self._assert_links_to(path, spec_entry_doc)
        self._assert_links_to(entry_doc, spec_entry_doc)
        self._assert_links_to(entry_doc, body_tpl)

    def test_spec_review_entry_covers_adversarial_checks(self):
        text = (HIL / 'references' / 'spec-review-entry.md').read_text(encoding='utf-8')
        for marker in (
            '只读不落库', '同会话自审隔离', 'N+1 接入方测试', '单向门演进检验', '规模物理账',
            '真实代码与真实资产实查', '跨仓契约与并行规格冲突核查',
            '破坏性反例构造', '跨规则合取', '可机检性', '真韧性底线', '过度审核审计简报',
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, text)

    def test_code_review_entry_preserves_core_boundaries(self):
        text = (HIL / 'references' / 'code-review-entry.md').read_text(encoding='utf-8')
        for marker in (
            '用户显式传入路径', 'lt-xxx', '只报警告，不阻断', '总体需求基线',
            '四维变更对比清单', '实际运行流程图', '交互时序图', '从全局到细节', '按严重等级分色降序排列', '轻筛选',
            '评审总览', '整体方案与运行流程', '需求对齐与模块对比', '问题清单', '影响与验证',
            '../code-review/SKILL.md', '../review-first-principles/SKILL.md', '../review-latency/SKILL.md', '内联最小降级标准',
            '按需自动挂载', '执行链路延迟评估', '避免评审结果过度防御、过度设计',
            'HTML 阅读版', 'Markdown PR 版', '.hil/code-review/', '不直接向 `lt-xxx`', 'lt-writing-verify',
            '同会话自审隔离红线', '增量复审（R2/R3）防漂移红线', '交付与集成真相核查',
            '脱离作者单测的外部实证', 'diff 之外三查', '默认参数静默失效与无界状态',
            'Red-Team Reviewer', '驳回剔除', '覆写依据', '过度审核审计简报',
            '流程教条过滤', '默认路径爆炸半径天花板', '真韧性底线防误杀', '两阶段隔离', '实质证据自检',
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, text)
        body_tpl = (HIL / 'assets' / 'code-review-body.html').read_text(encoding='utf-8')
        self.assertIn('data-filter-axis="latency"', body_tpl)
        self.assertIn('执行链路延迟评估', body_tpl)
        generation = (HIL / 'references' / 'generation.md').read_text(encoding='utf-8')
        self.assertIn('.hil/{entry}/', generation)
        fidelity = (HIL / 'references' / 'review-fidelity.md').read_text(encoding='utf-8')
        self.assertIn('跨规则合取核对', fidelity)
        self.assertIn('破坏性反例核对', fidelity)


if __name__ == '__main__':
    unittest.main()
