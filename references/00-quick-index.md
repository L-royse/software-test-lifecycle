# 00 快速索引：意图路由表 + 术语表

> 不确定该读哪个文件时先看这里。路由表按"用户怎么说"给最短路径；术语表用于统一中英口径。

## 一、意图路由表

| 用户说 / 想要 | 主读 | 配合读 | 产出 |
|---|---|---|---|
| 写测试方案 / 测试计划 / 测试策略 | `02-strategy-planning.md` | `03` `04` `domains` 按需 | `assets/templates/test-plan.md` 成文计划 |
| 需求评审 / 可测性 / 写验收标准 AC | `01-requirement-risk.md` §7-9 | — | 疑问清单、AC（Given-When-Then）、需求缺陷度量 |
| 做风险评估 / 风险登记表 | `01-requirement-risk.md` §4-6 | `domains` 特有风险 | 风险登记表（概率×影响） |
| 设计测试用例 / 用例集 / 需求追溯矩阵 | `05-design-techniques.md` | `domains` 对应领域 | 用例 Excel（`scripts/gen_test_cases_xlsx.py`）+ RTM |
| 评审用例 / 用例库怎么维护 / 估用例量 | `05-design-techniques.md` §14-16 | `assets/examples/anti-patterns.md` | 评审记录、回归集分层、规模估算 |
| 性能怎么测 / 压测 / 容量规划 | `04-test-types.md` §4 | `06-env-data.md`、`domains` | 性能专项方案 |
| 安全测试 / 威胁建模 / 越权 | `04-test-types.md` §5 | `domains`、`06` §6 | 安全检查表、STRIDE 威胁清单 |
| 接口 / 兼容 / 可靠性 / 可观测性怎么测 | `04-test-types.md` 对应节 | `domains` | 专项检查项 |
| 小程序 / 鸿蒙多端 / SaaS 多租户 / ToB 私有化 | `domains.md` §8-11 | `02` 基线表 | 领域特有风险与重点 |
| 数据与 ML / LLM 应用测试 | `domains.md` §5-6 | `04` `06` | 评测集与专项方案 |
| 测试环境 / 测试数据 / 脱敏 / Mock | `06-env-data.md` | — | 环境与数据方案 |
| 自动化规划 / CI/CD / 质量门禁 / Flaky | `07-automation-cicd.md` | `02` | 自动化与 CI 方案 |
| 缺陷流程 / 严重度 / 怎么写缺陷报告 | `08-defect-mgmt.md` | `assets/templates/bug-report.md` | 缺陷规范、缺陷报告 |
| 上线准出 / Go-No-Go / 回归范围 / 发布检查 | `09-release-report.md` | `02` 准出、`10-mvp-testing.md` | 检查单、判定结论 |
| 测试报告 / 复盘 / 度量指标 / DORA / 质量成本 | `09-release-report.md` §5-7 | `assets/templates/test-report.md` | 测试报告、复盘改进项 |
| 时间不够 / 明天上线 / 只有 1 个人 | `10-mvp-testing.md` | `02` | 裁剪声明 + 最小用例集 |
| 探索式测试 / 怎么找隐藏问题 | `11-exploratory-testing.md` | `05` §10 | 测试章程 + 会话记录 |
| 用 AI 批量生成用例 / 提示词 | `12-ai-assisted-testing.md` | `assets/templates/test-case.md` | 校验流程 + 草稿用例 |
| 多团队联调 / 外包验收 / 测试交接 | `13-collaboration.md` | `assets/templates/*` | 责任矩阵、联调检查单、交接单 |
| 提测 / 变更说明 / 修复说明 | `assets/templates/test-submission.md`、`change-note.md`、`fix-note.md` | `02` 准入、`08` 回归 | 对应协作工件 |
| 想看输出风格与粒度 | `assets/examples/`：`lite-example-login.md`、`standard-example-order.md`、`full-example-outline.md` | `anti-patterns.md` | 对照范例输出 |
| 自检输出质量 | `assets/examples/anti-patterns.md` | `SKILL.md` 自检清单 | 修订稿 |

**路由规则**：用户只要某一部分时只做该部分，不强行走完全流程，但仍说明依赖的假设（见 `SKILL.md` 交付规范）。

---

## 二、术语表

### 流程与标准
| 术语 | 含义 |
|---|---|
| Entry / Exit Criteria | 准入 / 准出标准：开始某轮测试的前提条件 / 判定测试结束并可发布的条件 |
| Smoke / Sanity / Regression | 冒烟（主流程是否可测）/ 健全性（单点快速确认）/ 回归（改动未破坏原有功能） |
| UAT / OAT | 用户验收测试 / 运维验收测试 |
| Shift-left（测试左移） | 把质量活动前移到需求与设计阶段（评审、AC、ATDD） |
| Go / No-Go / Conditional Go | 上线决策：可发布 / 不可发布 / 有条件发布 |
| RACI | 责任分配矩阵：R 执行 / A 负责 / C 咨询 / I 知会 |
| SBTM | 基于会话的测试管理，探索式测试的组织方式（章程 + 时间盒 + 会话记录） |

### 需求与设计
| 术语 | 含义 |
|---|---|
| AC（Acceptance Criteria） | 验收标准，推荐用 Given-When-Then 表述 |
| BDD / ATDD | 行为驱动开发 / 验收测试驱动开发：用业务示例驱动开发与测试 |
| RTM（Requirement Traceability Matrix） | 需求追溯矩阵：需求 ↔ 风险 ↔ 用例 ↔ 缺陷 |
| 等价类 / 边界值 / 判定表 / 状态迁移 / 正交（Pairwise） | 常用用例设计技术，见 `05` |
| 因果图 / 错误推测 / 探索式测试 | 补充设计技术 |
| SFDIPOT | 探索式测试启发式：结构/功能/数据/接口/平台/操作/时间 |
| P0-P3 | 用例优先级：P0 冒烟阻塞级，P3 低频细节 |

### 专项与领域
| 术语 | 含义 |
|---|---|
| P50 / P95 / P99 | 响应时间分位数，P95 表示 95% 请求快于该值 |
| TPS / QPS / 并发 | 每秒事务数 / 每秒查询数 / 同时处理的请求或用户数 |
| 浸泡测试 / 尖刺测试 / 全链路压测 | 长时间稳定负载 / 突发流量 / 带流量染色与影子库的生产级压测 |
| STRIDE | 威胁建模六类：仿冒/篡改/抵赖/信息泄露/拒绝服务/权限提升 |
| OWASP Top 10 | 常见 Web 应用安全风险清单 |
| SAST / DAST / SCA | 静态代码扫描 / 动态应用扫描 / 软件成分（依赖）分析 |
| IDOR | 不安全的直接对象引用，即通过改 ID 越权访问 |
| HIL | 硬件在环测试 |
| RAG | 检索增强生成 |
| 噪声邻居 | 多租户中某租户资源占用影响其他租户 |
| 影子库 / 影子表 | 压测写入的隔离数据存储，避免污染生产 |
| 评测集 / 漂移 | ML/LLM 的验证样本集 / 数据或模型分布随时间偏移 |

### 缺陷与度量
| 术语 | 含义 |
|---|---|
| Severity / Priority | 缺陷严重度（影响）/ 修复优先级（紧迫度），两者独立 |
| Triage | 缺陷分诊会：确认、定级、分配、评估延期 |
| 缺陷逃逸率 | 上线后发现缺陷 ÷（测试阶段 + 上线后缺陷） |
| 缺陷密度 | 缺陷数 ÷ 规模（功能点/KLOC/模块） |
| MTTR | 服务恢复平均时长 |
| DORA 四项 | 部署频率、变更前置时间、变更失败率、服务恢复时间 |
| COQ | 质量成本：预防 + 评估 + 内部失败 + 外部失败 |
| Flaky（不稳定用例） | 同版本重复运行结果不一致的自动化用例 |
| Waiver（豁免） | 未达标但经批准带条件放行的例外，须记录风险接受人 |

### 协作与工件
| 术语 | 含义 |
|---|---|
| 提测单 | 开发提交测试时的说明与自测证据（`test-submission.md`） |
| 变更说明 | 面向测试的影响面说明（`change-note.md`） |
| 修复说明 | 缺陷修复的根因与回归建议（`fix-note.md`） |
| 裁剪声明 | 时间受限时说明砍了什么、为什么、兜底措施的文档（见 `10`） |
