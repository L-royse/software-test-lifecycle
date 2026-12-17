# software-test-lifecycle · 软件全流程测试方案技能

一套面向 AI 编程助手的 **Agent Skill**：为任意软件产出完整、可落地、风险驱动的测试方案——从需求与风险分析、策略与计划、用例设计，到环境数据、自动化、缺陷管理、发布准出与报告复盘。

- 默认语言：中文（术语中英对照）
- 适用对象：Web / 移动端 / 小程序 / 鸿蒙多端 / 后端 API / 桌面 / SaaS / ToB 私有化 / 数据与 ML / 嵌入式 / LLM 应用
- 版本：1.3.1（变更记录见 [CHANGELOG.md](CHANGELOG.md)）

## 目录结构

```
software-test-lifecycle/
├── SKILL.md                     主入口：原则、深度分级、8 阶段工作流、交付规范、自检
├── README.md
├── CHANGELOG.md
├── references/                  按需读取的方法论
│   ├── 00-quick-index.md        意图路由表 + 术语表
│   ├── 01-requirement-risk.md   需求可测性、功能点树、风险登记、评审会、AC、BDD、左移度量
│   ├── 02-strategy-planning.md  范围、层次/类型基线、准入准出、排期、RACI
│   ├── 03-test-levels.md        单元/集成/系统/验收与测试轮次
│   ├── 04-test-types.md         12 类测试类型（含性能建模、STRIDE 威胁建模）
│   ├── 05-design-techniques.md  设计技术、编写规范、优先级、RTM、用例评审、用例库治理、规模估算
│   ├── 06-env-data.md           环境分层、差异清单、Mock/沙箱、数据策略与脱敏
│   ├── 07-automation-cicd.md    自动化 ROI、分层、选型、Flaky 治理、CI 门禁
│   ├── 08-defect-mgmt.md        缺陷生命周期、严重度/优先级、Triage、回复与关闭
│   ├── 09-release-report.md     回归范围、发布检查单、Go/No-Go、灰度回滚、度量基线/DORA/COQ
│   ├── 10-mvp-testing.md        时间受限的最小可行测试（三条底线 + 裁剪声明）
│   ├── 11-exploratory-testing.md 探索式测试 SBTM 实操
│   ├── 12-ai-assisted-testing.md AI 辅助测试协议（五步流程 + 幻觉校验 + 提示词模板）
│   ├── 13-collaboration.md      多团队联调、外包验收、测试交接
│   └── domains.md               11 类软件领域特有风险与测试重点
├── assets/
│   ├── examples/
│   │   ├── lite-example-login.md        Lite 范例（手机号登录）
│   │   ├── standard-example-order.md    Standard 范例（电商下单+支付，含 RTM）
│   │   ├── full-example-outline.md      Full 交付物骨架与填写指南
│   │   └── anti-patterns.md             14 组"不合格 → 合格改写"反例对照
│   └── templates/
│       ├── test-plan.md        测试计划模板
│       ├── test-case.md        用例列定义 + 单条用例格式 + Excel 格式规范
│       ├── bug-report.md       缺陷报告模板
│       ├── test-report.md      测试报告模板
│       ├── test-submission.md  提测单
│       ├── change-note.md      变更说明
│       └── fix-note.md         修复说明
└── scripts/
    ├── gen_test_cases_xlsx.py  用例 CSV/JSON → 带格式 Excel（用例集 + RTM + 统计页）
    └── validate_skill.py       技能包自检（frontmatter、必填文件、引用路径、链接）
```

## 安装

把整个 `software-test-lifecycle/` 目录放入所用 Agent 的技能目录，常见位置：

- **Claude Code**：项目级 `.claude/skills/`，用户级 `~/.claude/skills/`
- **Trae CN**：用户级 `~/.trae-cn/skills/`（项目级以当前版本官方文档为准）
- **OpenCode**：项目级 `.opencode/skills/`，用户级 `~/.config/opencode/skills/`
- 其他工具以各自文档为准

`SKILL.md` 的 frontmatter 已包含 `name` 与 `description`，目录名与 `name` 保持一致（`software-test-lifecycle`），否则 `scripts/validate_skill.py` 会报目录名不一致。

## 使用方式

**1. 对话直接触发**（不需要记文件名）：

> "下个迭代要做下单和支付，支持优惠券和库存扣减，两周后上线，帮我出一套测试方案和用例。"
> "只有 2 天就要上线了，这个改动怎么测？"
> "帮我评审一下这段需求，找出不可测的点。"

技能会先判断深度级别（Lite / Standard / Full，或时间受限的 MVP），在对话中给出结构化概要，再按需生成文件。

**2. 生成 Excel 用例集**

```bash
# 输入为 CSV（UTF-8，中文列名需与模板一致）或 JSON 数组
python scripts/gen_test_cases_xlsx.py --input cases.csv --output 用例集.xlsx
python scripts/gen_test_cases_xlsx.py --input cases.json --output 用例集.xlsx --rtm rtm.csv
python scripts/gen_test_cases_xlsx.py --input cases.csv --output 用例集.xlsx --csv-only  # 只要 CSV
```

- 生成 3 个工作表：`用例集`（表头冻结、筛选、下拉校验、优先级/结果条件格式、自动换行）、`RTM`（不传 `--rtm` 时由「关联需求」自动汇总）、`统计`（按优先级/模块的通过率公式）
- 必填列：`用例编号`、`模块`、`用例标题`；其余列缺失留空
- 依赖 `openpyxl`；未安装时自动降级为同名 `.csv` + `_rtm.csv`

**3. 自检技能包**（改完文件后运行）

```bash
python scripts/validate_skill.py
```

## 设计要点

- **渐进披露**：`SKILL.md` 只放原则与路由，方法细节都在 `references/`，按阶段按需读取
- **风险驱动**：高风险项必须映射到测试类型、用例与自动化，不平均用力
- **不臆造**：缺失信息标"假设"并汇总待确认；所有阈值标"参考值，须与团队确认"
- **可执行**：用例步骤含具体输入值，预期结果可判定；模板与范例给出合格线
- **匹配规模与时间**：三级深度 + 时间受限裁剪（`10-mvp-testing.md`），不输出空泛长文档

## 定制指南

| 想改什么 | 改哪里 |
|---|---|
| 触发词/描述 | `SKILL.md` frontmatter 的 `description` |
| 准出阈值、覆盖率等默认参考值 | `02-strategy-planning.md`、各模板（建议保持"参考值"标注） |
| 团队缺陷严重度/优先级定义 | `08-defect-mgmt.md` §2 |
| 新增软件类型 | 在 `references/domains.md` 加一节，并在 `02-strategy-planning.md` 基线表加一行 |
| 更换协作模板字段 | `assets/templates/*.md`（同步更新 `scripts/gen_test_cases_xlsx.py` 的 COLS 若涉及用例列） |
| 新增脚本 | 放入 `scripts/`，并在 `scripts/validate_skill.py` 的 `REQUIRED` 中登记 |
| 版本记录 | 更新 `SKILL.md` frontmatter `metadata.version` 与 `CHANGELOG.md` |

## 许可

未指定开源许可；对外分发或再发布前请先确定许可协议。
