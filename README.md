# AI Workflow

可安装、可复用、由 Git 管理的个人 AI 工作流技能。每个技能独立放在 `skills/<name>/` 下，包含 `SKILL.md`、必要资源和工具脚本。

六个技能按「判断 → 审查 → 审辩 → 表达」分工，但不会在运行时自动互相调用；只有 HIL 在代码/交付 Review 场景下会按入口协议编排调用 `review-first-principles`、`review-latency`（按需）等只读审查视角。一次请求通常只需要其中一个入口。

更完整的阅读版见生成产物 `outputs/ai-workflow-skills-usage.html`（不纳入版本管理；用仓库内正文 `work/skills-usage-body.html` 重新生成）。

## 当前技能

| 技能 | 用途 | 显式调用 |
| --- | --- | --- |
| Cognitive Settlement | 把学习、工具、产品或现实取舍整理成可确认的判断：真正问题、依据缺口、暂时判断、边界与回看条件（默认手动触发） | Codex：`$cognitive-settlement` |
| Coding Decision Capture | 从编码、调试、评审或接口契约中提取可复用的技术决策，而不是全部实现细节 | Codex：`$coding-decision-capture` |
| HIL · Human Interface Language | 围绕读者任务组织结论、机制与边界并核对改写保真，同时作为方案与代码 Review 统一只读入口；需要富阅读时生成支持亮暗主题的 HTML 文档 | Codex：`$human-interface-language` |
| Review First Principles | 从全局第一性原理、反过度设计与反过度防御视角做只读设计审查，给出带成本评估的更优方案建议（默认手动触发，也可由 HIL Review 入口挂载调度） | Codex：`$review-first-principles` |
| Review Latency | 从运行时执行链路关键路径视角做只读延迟评估，对比改前与改后的结构跳数、阻塞点与带假设前提的延迟量级预估（默认手动触发，由 HIL Review 入口按需挂载调度） | Codex：`$review-latency` |
| Review Request Changes | 以只读第三方事实仲裁者视角逐条审核他人发来的 PR Request Changes 建议：核查代码事实、反过度设计、反过度防御与设计偏离（无 specs 主仓/本仓文档时跳过设计偏离项），输出四选一裁决与回复草稿 | Codex：`$review-request-changes` |

### 如何选择

| 你在问什么 | 用哪个 |
| --- | --- |
| 这件事值不值得继续、该学什么、要不要做成工具 | `cognitive-settlement` |
| 为什么这样实现、这次 PR / 排查里哪些判断以后还能用 | `coding-decision-capture` |
| 需要同时看到结论、依据、边界、比较，或发起方案/代码 Review | `human-interface-language` |
| 单独用第一性原理检查设计是否合理、有无过度设计或过度防御 | `review-first-principles` |
| 单独评估改动对执行链路关键路径与前后延迟的影响 | `review-latency` |
| 审核别人发来的 PR Request Changes / Review 建议，判断哪些该改、哪些该反驳 | `review-request-changes` |

短答留在对话里。HIL 的内容协议可独立使用：复杂分析先明确读者任务，最终回答前核对结论、依据、条件和信息保真；点名 HIL 不强制生成 HTML，指定格式优先。HTML 分支统一为连续长文，左下角用图标切换 8 套主题色（默认蓝色）与深浅模式，并分别记住选择；桌面章节导航固定在左侧、文字右对齐，窄屏目录图标与外观图标并排。模板采用暖灰底色、克制的深色渐变、小圆角与语义配色，主题切换不改变折叠状态。结构错误阻止生成，内容或布局提示不阻止；发现问题修复后复查。

要求“写/整理一份 Review 文档”时，HIL 默认按[方案沟通的阅读任务](skills/human-interface-language/references/review-document.md)组织：打算做什么、为什么这样做、哪些已实现可复用、哪些需要新增或调整，以及各端如何按协议协作。要求批判性评审 Intent、Spec、Plan 或方案讨论稿时，转入[Spec / Plan / 方案对抗评审入口](skills/human-interface-language/references/spec-review-entry.md)做真实资产实查、反例构造、跨规则合取与规模物理账核查（默认对话/Markdown 轻量直出）。审查已有代码、分支、PR 或交付成果时，则通过[代码与交付 Review 入口](skills/human-interface-language/references/code-review-entry.md)执行同会话自审隔离、交付/CI 真相核查、多视角外部实证与独立 `Red-Team Reviewer` 子代理驳回裁决，首轮正式评审按[代码 Review 正文模板](skills/human-interface-language/assets/code-review-body.html)双交付 HTML 阅读版与 Markdown PR 版，增量复审默认轻量直出（不改代码、不直接往 `lt-xxx` 规格仓落库，确认后再按需移交收敛）；其他文档类型沿用原有方式。

## 安装

需要 Python **3.10 或更高版本**。安装与静态检查只依赖标准库，不需要 Node、构建服务或网络。HTML 中的 Mermaid 图表按需从固定版本 CDN 加载。

在克隆或下载仓库后，进入仓库根目录运行。脚本**一次安装一个技能**，默认安装 `human-interface-language`；其他技能必须把名称作为位置参数传入。

```sh
# Codex：$CODEX_HOME/skills；未设置时为 ~/.codex/skills
python3 scripts/install.py --agent codex
python3 scripts/install.py --agent codex review-first-principles
python3 scripts/install.py --agent codex review-latency
python3 scripts/install.py --agent codex cognitive-settlement
python3 scripts/install.py --agent codex coding-decision-capture

# Claude Code：~/.claude/skills
python3 scripts/install.py --agent claude coding-decision-capture

# 通用 ~/.agents/skills（Antigravity / 跨宿主共享目录）
python3 scripts/install.py --agent agents --replace human-interface-language
python3 scripts/install.py --agent agents --replace review-request-changes

# Cursor 等支持 SKILL.md 的工具：指定其实际技能父目录
python3 scripts/install.py --dest ~/.cursor/skills human-interface-language
```

脚本复制整个技能目录，并不将仓库与已安装副本绑定。

- `--dry-run` 只检查并显示计划，不创建文件。
- 已有相同内容时跳过；已有不同内容时默认拒绝覆盖。
- 审阅差异后，用 `--replace` 更新。旧版备份到目标 skills 父目录旁的 `ai-workflow-backups/`，例如 `~/.codex/ai-workflow-backups/`，避免被当成另一个技能加载。
- 安装后在宿主中重新加载技能或开启新的对话；具体发现与自动调用行为由宿主决定。

```sh
python3 scripts/install.py --agent codex --dry-run cognitive-settlement
python3 scripts/install.py --agent codex --replace human-interface-language
```

### Codex 从 GitHub 安装

仓库发布到 GitHub 后，可让 Codex 的 `$skill-installer` 从实际仓库的 `skills/<name>` 路径安装。例如向 Codex 提出：

> 使用 skill-installer，从我的 ai-workflow GitHub 仓库安装 skills/human-interface-language。

需要提供真实仓库 URL。此本地项目没有预设远程地址，也不会自动创建 GitHub 仓库、提交或推送。

### 兼容范围

`SKILL.md` 和相对资源路径是技能主体，`agents/openai.yaml` 是 Codex 元数据。HIL、CDC 与 Review Request Changes 允许隐式调用；Cognitive Settlement、Review First Principles 与 Review Latency 设为手动调用（`disable-model-invocation: true` 与 `allow_implicit_invocation: false`）。Claude Code、Cursor 及其他工具是否支持自动发现、调用语法、预览和 Python 执行，以各自宿主为准；本项目提供目录安装能力，不承诺所有工具体验相同。未配置专属插件 manifest、MCP 或市场注册；使用标准技能目录安装。

## 使用

Codex 中可以直接说：

> 请使用 $cognitive-settlement 判断这件事值不值得继续，保留真正的问题、依据缺口和回看条件。

> 请使用 $coding-decision-capture 整理这次实现中的背景、取舍、依据、验证结果和未来重开条件。

> 请使用 $human-interface-language 比较这些方案，保留关键依据、适用条件和不确定性，并在有助于阅读时生成 HTML。

> 请使用 $review-first-principles 从全局第一性原理、反过度设计与反过度防御视角审查当前变更，并在存在显著更优方案时给出改造成本评估。

> 请使用 $review-latency 评估当前变更对运行时执行链路关键路径的影响，并对比改前与改后的延迟变化预估。

> 请使用 $review-request-changes 只读审核这个 PR 收到的 Request Changes 建议，逐条核验代码事实、过度设计、过度防御与设计偏离，并给出裁决和回复草稿。

Cursor / Claude 把 `$技能名` 换成技能名即可。材料不足时允许「尚不能判断」或沉底，不要为填模板编造依据、风险或行动。

已有 HIL 文档后的简单追问直接回答；新事实或方案调整更新原文档，不为每次追问制造新版本。

HIL 生成器也可以独立使用：

```sh
python3 skills/human-interface-language/scripts/hil.py render \
  --content examples/hil-body.html \
  --title 'HIL · 阅读示例' \
  --summary '固定阅读控件，保留灵活的内容表达。' \
  --output .hil/report/hil-demo.html

python3 skills/human-interface-language/scripts/hil.py check .hil/report/hil-demo.html
```

直接在浏览器打开生成的 HTML。更多参数与检查边界见 [生成与检查说明](skills/human-interface-language/references/generation.md)。示例正文用于演示，不包含真实项目数据。

## 开发与验证

```sh
python3 scripts/check.py
```

该入口运行 HIL 行为测试、安装器测试、技能元数据与相对资源检查，并在临时目录生成示例。GitHub Actions 运行相同入口。自动检查不证明内容事实正确，也不替代布局或交互变更后的浏览器验证。

```text
skills/<name>/                     各技能源代码与资源
scripts/install.py                复制安装、预演与带备份的更新
scripts/check.py                  项目验证入口
examples/hil-body.html             可复用示例正文
tests/                           项目级测试
```

后续以本仓库的技能目录为修改来源：修改 → 检查 → review → commit（由用户明确指示）→ 重新安装。直接修改已安装副本不会回写仓库。不要因一次示例修改 HIL 的全局表达规则。

仓库尚未声明开源许可证；如需公开分发，请先确定许可方式。
