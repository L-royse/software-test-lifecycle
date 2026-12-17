# 更新日志（CHANGELOG）

格式参考 Keep a Changelog；版本号遵循 SemVer（内容增补为 MINOR，破坏性重命名为 MAJOR）。

## [1.3.1] - 2026-12-17

脚本健壮性与文档修补：

### Fixed
- `scripts/gen_test_cases_xlsx.py`：`--sheet-name` 含单引号时统计页公式引用损坏（工作表名未转义）→ 按 Excel 规则将 `'` 转义为 `''`
- `scripts/gen_test_cases_xlsx.py`：统计页公式硬编码列字母 `$B/$F/$N` → 由 `COLS` 推导，调整用例列顺序不再静默算错
- `scripts/gen_test_cases_xlsx.py`：`用例编号` 重复不报错 → 输入校验阶段报错并指出重复的两条行号
- `scripts/gen_test_cases_xlsx.py`：`--sheet-name` 超 31 字符或含 `\ / ? * [ ] :` 时生成的文件异常 → 提前校验并给出可读错误（退出码 2）

### Changed
- `README.md`：安装路径补充 Claude Code（`.claude/skills/`、`~/.claude/skills/`）与 Trae，并说明目录名须与 `name` 一致
- `assets/templates/test-case.md`：`用例类型` 列补充“其他”，与脚本下拉选项一致

## [1.3.0] - 2026-12-16

工程化收尾：

### Added
- `scripts/gen_test_cases_xlsx.py`：用例 CSV/JSON → 带格式 Excel（`用例集` + `RTM` + `统计` 三个工作表），含数据验证下拉、条件格式、冻结窗格、自动筛选、统计公式；依赖缺失时自动降级输出 CSV
- `scripts/validate_skill.py`：技能包自检（frontmatter 规范、必填文件、引用路径、Markdown 相对链接、一级标题）
- `README.md`：安装、目录结构、使用方式、定制指南
- `CHANGELOG.md`（本文件）
- `references/00-quick-index.md`：按用户意图的「意图路由表」+ 术语表

### Changed
- `SKILL.md`：frontmatter 增加 `metadata.version` / `updated`；工作流开头指向快速索引
- `SKILL.md` 阶段 2 修正加载顺序：先读 `02` + `domains` 对应小节，`03`/`04` 按需再读（消除"不要一次加载"与"一次读 4 个文件"的矛盾）
- `SKILL.md` 交付规范：去掉对不存在的外部 xlsx 技能的硬依赖，改为使用内置脚本生成 Excel / CSV 兜底
- `assets/templates/test-case.md`：新增 Excel 格式规范（工作表、列宽、下拉、条件格式、冻结筛选、统计页）

## [1.2.0] - 2026-12-16

补齐 P1 内容缺口：

### Added
- `references/12-ai-assisted-testing.md`：AI 辅助测试协议（5 原则、五步工作流、幻觉校验清单、提示词模板、数据安全、度量）
- `references/13-collaboration.md`：多团队 RACI、联调检查单、外包验收、测试交接清单、异地协作、冲突处理
- `domains.md` §8-11：小程序/轻应用、鸿蒙多端与跨端一致性、SaaS 多租户、ToB 私有化/信创
- `01-requirement-risk.md` §7-9：需求评审会、AC（Given-When-Then）、Example Mapping/BDD/ATDD、需求类缺陷度量
- `04-test-types.md`：性能场景建模/容量估算/全链路压测/基准对比；安全 STRIDE 威胁建模表
- `09-release-report.md` §5：口径与基线、DORA 四项、COQ 质量成本、度量反模式

### Changed
- `02-strategy-planning.md` 软件基线表新增 4 类软件
- `SKILL.md` 阶段 0/1/2/3 路由同步更新；交付规范增加 AI 生成物须校验条款

## [1.1.0] - 2026-12-16

补齐 P0 输出质量缺口：

### Added
- `assets/examples/standard-example-order.md`：Standard 完整范例（电商下单+支付，含 RTM 与未覆盖示例）
- `assets/examples/full-example-outline.md`：Full 交付物骨架与填写指南
- `assets/examples/anti-patterns.md`：14 组 ❌→✅ 对照 + 交付前速查
- `assets/templates/test-submission.md` / `change-note.md` / `fix-note.md`
- `references/10-mvp-testing.md`：时间受限的最小可行测试
- `references/11-exploratory-testing.md`：SBTM 探索式测试实操
- `05-design-techniques.md` §14-16：用例评审检查单、用例库治理、规模估算

### Changed
- `SKILL.md`：增加风格锚点、时间约束提示、协作模板与新 reference 路由、自检项
- `02`/`08`：准入与修复说明挂接新模板

## [1.0.0] - 2026-12-16

首版（原始压缩包解包内容，共 16 个文件）：

- `SKILL.md`：核心原则、Lite/Standard/Full 深度分级、8 阶段工作流、交付规范、常见错误、自检
- `references/`：01 需求与风险、02 策略与计划、03 测试层次、04 测试类型、05 设计技术、06 环境与数据、07 自动化与 CI/CD、08 缺陷管理、09 发布准出与报告、domains 领域专项（Web/App/API/桌面/数据 ML/LLM/嵌入式，共 7 类）
- `assets/examples/lite-example-login.md`
- `assets/templates/`：test-plan、test-case、bug-report、test-report
