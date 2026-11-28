# 认知诊断与决策顾问

面向日常决策与复盘的中文 Agent Skill。先把真实问题拆成目标、事实、约束与待验证假设，再选择有适用依据的认知条目，提出一个可执行、能改变判断的验证动作。

适合用于比较方案、决定是否续投、团队复盘、分析学习任务、设计小规模试点。内置结构化检索脚本，可独立离线运行。

## 适用范围

| 场景 | 可以怎么用 |
|---|---|
| 决策困难 | 比较实际可行的备选，写清取舍、淘汰条件和试错成本。 |
| 投入止损 | 区分已支出、可回收价值和未来成本，决定继续、暂停或退出。 |
| 人际冲突 | 整理具体行为和原话，对照多种解释，找出值得补问的信息。 |
| 团队管理 | 对照职责、交付记录与岗位能力要求，复盘分工、交付或晋升判断。 |
| 学习成长 | 明确要测当场纠错、延迟记忆还是迁移，设计可比较的小任务。 |
| 商业经营 | 沿用户接触、理解到行动的路径找堵点，建立试点观察口径。 |
| 风险判断 | 核对事件记录、对照与分母，区分证据缺口和可验证的解释。 |
| 长期规划 | 用同类记录、资源上限与复盘触发条件调整计划。 |

输出包含问题、候选概念、诊断、替代解释、行动、风险与复盘指标。每次采用 0–3 条概念。条件不足时保留待核信息，仍可按问题本身组织验证。涉及个人用药、法律处置、具体投资或紧急事件时，决策回到相应的专业流程。

## 安装与使用

复制仓库目录，保留 `SKILL.md`、`agents/`、`scripts/`、`references/` 和示例，将目录命名为 `cognition-decision-advisor`。

- 在所有本地项目中使用时，放到用户主目录的 `.agents/skills/` 下，例如 macOS/Linux 的 `~/.agents/skills/cognition-decision-advisor/`。Windows 可将目录放到当前用户的 `.agents\skills\cognition-decision-advisor\`。
- 只给当前项目使用时，放到该项目的 `.agents/skills/` 下。

打开 Codex，显式调用 `$cognition-decision-advisor` 并描述问题。 [Codex 官方安装位置](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)

> $cognition-decision-advisor 我有两个可行方案，需要决定下一周优先验证哪个。请先区分我提供的事实和推测，再提出一项能改变首选的测试，写清通过与改判的条件。

如果已安装 Git，也可在 macOS/Linux 用下面的命令将仓库安装到用户目录。

```bash
mkdir -p ~/.agents/skills
git clone https://github.com/haoers/cognition-decision-skill.git ~/.agents/skills/cognition-decision-advisor
```

也可直接使用离线检索。仓库根目录下运行以下命令，Python 3.10 或更新版本即可，无额外依赖。Windows 可用 `py -3` 对应替换 `python3`。

```bash
python3 scripts/route.py examples/decide-project-tool.json --format markdown
python3 scripts/route.py examples/decide-project-tool.json --format json
python3 -m unittest discover -s tests -v
```

离线脚本读取 UTF-8 JSON，由使用者或 AI 先提取事实与信号。已知事实和明确的观察任务可进入 `signals`，待证实的情况放入 `pending_signals`。脚本给出有边界的候选及其证据编号，需要时会提示补问、列出排除原因或返回无匹配。生成完整诊断可参照 [十项输出模板](references/output-template.md)。

## 制作过程

| 阶段 | 做了什么 | 产物 |
|---|---|---|
| 1. 核验概念与出处 | 从 100 个初始编号出发，逐条核对术语、出处、适用条件和常见误用。重复条目归入主卡，相关概念保留独立条目。区分定义、原始研究、独立核验和背景材料，并按 A–D 标记每条具体主张的依据范围。 | 100 个原始编号、98 张主卡、198 条证据索引。公开仓库收录整理后的结构化知识与出处信息。 |
| 2. 建立场景规则并复核 | 归纳 8 类场景，手工编写 21 条规则，标明触发条件、排除条件及排序。使用项目选型、用户试点和打印排查三个案例做书面演练。复核时修正了场景漏匹配、来源断链误入候选，以及假设与已证实信号混用。 | 场景规则、提问方法、十项输出模板、案例和自动测试。第二阶段通过 26 项自动测试，公开版使用通用样例复跑同一组测试。 |
| 3. 封装公开 Skill | 把问题整理、检索、卡片复核与诊断输出串成 Codex 可调用的工作流程，保留离线脚本和虚构的通用示例。 | `SKILL.md`、规则、知识索引、本地脚本与测试。 |

原图未在公开仓库分发。证据索引保留来源标题、用途及可核对的链接。A–D 标示给定主张的依据范围，使用时仍需比较来源适用人群、任务与条件；同一研究的多个链接仍是同一项证据。书面案例与自动测试验证流程和规则，现场效果需要实测。

## 仓库结构

| 路径 | 内容 |
|---|---|
| [`SKILL.md`](SKILL.md) | Codex 可调用的操作流程 |
| [`scripts/`](scripts/) | 离线规则检索 |
| [`references/`](references/) | 知识与证据索引、路由规则、提问方法、诊断模板 |
| [`examples/`](examples/) | 可复跑的示例输入 |
| [`tests/`](tests/) | 场景匹配、排除、证据追溯和案例回归 |

新增规则时，写清适用条件和反例，提交至少一组触发与一组排除样例。新增证据时，说明出处具体支持哪项主张，并保留条目编号以便复核。
