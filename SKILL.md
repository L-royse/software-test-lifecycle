---
name: software-test-lifecycle
description: 软件全流程测试方案设计：从需求分析、风险评估、测试策略与计划、测试用例设计，到环境数据、自动化与 CI/CD、缺陷管理、上线准出、测试报告与复盘的完整方案。只要用户提到测试方案、测试计划、测试策略、测试用例设计、QA 流程、回归测试、验收测试、冒烟测试、上线前测试、性能/接口/安全/兼容性测试规划、自动化测试规划、需求追溯矩阵、准入准出标准、缺陷管理流程，或要求"为某个系统/功能/版本做测试设计"，就一定要使用本技能，即使用户没有说"全流程"或"skill"。Use for test plans, test strategy, test case design, QA process, test automation planning, regression/acceptance/release testing, and requirement traceability for any software (web, mobile, backend/API, desktop, data/ML, embedded, LLM apps).
metadata:
  version: 1.3.1
  updated: 2026-12-17
  language: zh-CN
---

# 软件全流程测试方案

帮助用户为任意软件产出一套**完整、可落地、风险驱动**的测试方案。默认用中文输出（术语可中英对照，如 测试计划 Test Plan）；用户用其他语言提问时，跟随用户的语言。

## 核心原则

1. **风险驱动**：测试深度与用例数量按风险等级分配，不平均用力。
2. **可追溯**：每条用例能追溯到需求或风险；每个高风险项都有对应用例。
3. **可执行**：用例步骤具体、预期结果可验证，任何测试人员照着能复现。
4. **不臆造**：用户没给的信息（需求细节、技术栈、阈值）要明确标注为"假设"，并在末尾汇总待确认项。文档里的数字阈值（覆盖率、响应时间、缺陷数等）都是**参考值**，需说明"须与团队/业务方确认"。
5. **匹配规模**：小需求不要输出几十页文档，按下面的深度分级裁剪。

## 阶段 0：信息采集（先做）

**先读用户已给的材料**（需求文档、原型、接口文档、代码、历史缺陷），从中提取信息；材料不足时，只问最关键的 1 个问题，其余写成假设继续推进，不要先抛出一长串问卷。

需要了解的信息：
- 被测对象：软件类型（Web/移动端/小程序/鸿蒙与多端/后端 API/桌面/SaaS 多租户/ToB 私有化/数据与 ML/嵌入式/LLM 应用）、核心功能、技术栈
- 场景：新功能、迭代回归、大版本、上线前验收、重构/迁移
- 约束：上线时间、团队规模与角色、已有自动化、环境条件、合规要求
- 历史：线上事故、高发缺陷模块

## 深度分级（根据阶段 0 判断，并告知用户所选级别及原因）

| 级别 | 适用 | 交付物 |
|---|---|---|
| **Lite** | 单个小功能、快速评审、个人项目 | 风险要点 + 核心用例清单 + 准出要点（1-3 页） |
| **Standard** | 常规迭代、中等系统 | 测试计划 + 用例集 + RTM + 缺陷规范 + 准出标准 |
| **Full** | 大版本、核心/高合规系统、首次系统化建设 | Standard 全部 + 专项测试方案（性能/安全等）+ 环境数据方案 + 自动化方案 + 报告与复盘机制 |

**风格锚点**（写之前先看一眼对应级别的范例）：
- Lite → `assets/examples/lite-example-login.md`
- Standard → `assets/examples/standard-example-order.md`
- Full → `assets/examples/full-example-outline.md`（章节骨架 + 填写指南）

**时间约束 ≠ 规模级别**：上述分级衡量的是"系统/变更多大"。若上线窗口极短（如 1-3 天）或人力严重不足，无论规模大小，先按 `references/10-mvp-testing.md` 做时间受限裁剪，并在输出末尾附《裁剪声明》。

## 工作流（8 个阶段）

每个阶段按需读取对应 reference，不要一次性全部加载。不确定读哪个文件时，先查 `references/00-quick-index.md`（意图路由表 + 术语表）。

### 1. 需求与风险分析 → 读 `references/01-requirement-risk.md`
拆解功能点树，做需求可测性评审，挖掘隐性/非功能需求，建立风险登记表（概率×影响）。涉及需求评审会、验收标准 AC 写法、BDD/ATDD 与需求类缺陷度量时，见 `references/01-requirement-risk.md` 第 7-9 节。
**完成标准**：功能点树完整；每个功能有风险等级；关键需求有可验证的 AC；列出需求疑问与假设。

### 2. 测试策略与计划 → 先读 `references/02-strategy-planning.md` 与 `references/domains.md` 中对应领域小节；按需再读 `references/03-test-levels.md`、`references/04-test-types.md`（选层次、定测试类型时）
确定范围（In/Out）、测试层次与类型、准入准出/暂停恢复标准、资源排期、角色分工。用 `assets/templates/test-plan.md` 组织成文；时间受限时用 `references/10-mvp-testing.md` 做取舍并附裁剪声明。
**完成标准**：每个高风险项都映射到至少一种测试类型；准出标准可量化。

### 3. 测试用例设计 → 读 `references/05-design-techniques.md`（及 `references/domains.md` 中对应领域）
按模块选用设计技术，按 `assets/templates/test-case.md` 的格式输出，并建立需求追溯矩阵（RTM）。补充探索式测试时读 `references/11-exploratory-testing.md`；用例评审、回归集维护、用例淘汰与规模估算见 `references/05-design-techniques.md` 第 14-16 节；用户要求用 AI/LLM 批量生成用例时，按 `references/12-ai-assisted-testing.md` 的五步流程与校验清单执行。
**完成标准**：RTM 无未覆盖的需求；P0/P1 用例覆盖全部高风险点；含正向、逆向、边界、异常用例。

### 4. 环境与数据 → 读 `references/06-env-data.md`（Standard 看要点，Full 完整展开）
环境分层与差异清单、第三方依赖的 Mock/沙箱策略、测试数据来源与脱敏、环境就绪检查。
**完成标准**：环境与生产差异已列出并评估其对结论的影响；数据准备与清理方式明确；敏感数据有合规处理。

### 5. 自动化规划 → 读 `references/07-automation-cicd.md`（Standard 看要点，Full 完整展开）
自动化范围与 ROI 判断、分层与框架选型、CI/CD 质量门禁、不稳定用例治理、分阶段落地路线。
**完成标准**：明确"自动化什么、不自动化什么及理由"；流水线各触发点有对应测试集。

### 6. 执行与缺陷管理 → 读 `references/08-defect-mgmt.md`
执行顺序：冒烟 → 功能 → 专项 → 回归。定义缺陷生命周期、严重度与修复优先级、报告规范、分诊机制。缺陷格式用 `assets/templates/bug-report.md`；协作工件用 `assets/templates/test-submission.md`（提测单，对应准入）、`assets/templates/change-note.md`（变更说明/影响面）、`assets/templates/fix-note.md`（修复说明，对应回归范围）。涉及多团队/多供应商联调、外包验收或测试交接时，读 `references/13-collaboration.md`。

### 7. 发布准出 → 读 `references/09-release-report.md`
回归范围选取、上线检查单、Go/No-Go 判定、灰度与回滚验证、上线后观察。

### 8. 报告与复盘 → 同上，模板 `assets/templates/test-report.md`
度量指标（覆盖率、通过率、缺陷密度、逃逸率、修复周期）、结论与遗留风险、改进项。

## 交付规范

- **默认交付形式**：先在对话中给出结构化概要，再按用户需要生成文件。
  - 测试计划/报告：Markdown 或文档（用户明确要 Word 才用 docx）
  - 用例集/RTM：Excel。用 `scripts/gen_test_cases_xlsx.py` 从 CSV/JSON 生成（含用例集、RTM、统计页；需 openpyxl）；环境不可安装时降级为 CSV（UTF-8 带 BOM），列定义见 `assets/templates/test-case.md`
- 所有输出末尾附：**假设清单**与**待确认问题**。
- 输出前对照 `assets/examples/anti-patterns.md` 自检（14 组"不合格 → 合格改写"）。
- 若使用 AI/LLM 辅助生成：生成物一律标为草稿并经人工校验后入库；不得编造需求/接口信息，信息不足写"假设"；遵循 `references/12-ai-assisted-testing.md`。
- 用户只要某一部分（如"只设计登录模块的用例"）时，只做该部分，不强行走完全流程，但仍说明依赖的假设。
- 用户给的是代码仓库时：可从路由、接口、模块结构推断功能清单，但推断出的需求一律标注"由代码推断，待确认"。

## 常见错误（务必避免）

- 步骤写"输入合法数据""正常显示"这类无法判定的描述
- 用例没有预期结果，或预期结果只写"成功"
- 所有测试类型一股脑罗列，不区分重点，也不说明哪些"不需要及理由"
- 阈值凭空给出且不标注为参考值
- 只设计正向用例，缺少边界、异常、权限、并发、幂等等场景
- 用例数量平均分配，没有向高风险倾斜
- 时间紧时只写一句"时间有限，未覆盖 X"，不给出取舍依据、遗留风险与兜底措施
- 把探索式测试写成"随便点点"，没有章程、时间盒与会话记录

对照改写见 `assets/examples/anti-patterns.md`。

## 交付前自检

- [ ] 范围与深度级别已与用户信息匹配，没有过度或不足
- [ ] 每个高风险项都有对应测试类型和用例
- [ ] 准入准出标准是可量化的（有数字或明确条件，且标注为参考值）
- [ ] 用例含具体输入和可验证的预期结果，且可独立执行
- [ ] 非功能（性能、安全、兼容、可靠性）已评估是否需要，不需要的写明理由
- [ ] 若时间受限：已用 `references/10-mvp-testing.md` 裁剪，守住三条底线，并附裁剪声明与兜底措施
- [ ] 已对照 `assets/examples/anti-patterns.md` 抽查（预期可判定、阈值有标注、用例类型不单一）
- [ ] 假设与待确认项已列出
