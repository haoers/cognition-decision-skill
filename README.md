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

## 20 个典型使用场景

下面是按八类问题整理的用法示例。把「可以这样问」里的事实、选项和限制换成自己的情况，再用 `$cognition-decision-advisor` 提问。Skill 会根据输入核对条件，给出下一步验证动作，有时会先追问或返回无匹配。

![认知诊断与决策顾问的八类使用场景，以及从整理问题到安排验证的流程](docs/images/scenario-overview.png)

### 决策困难

<table>
  <tr>
    <td valign="top"><img src="docs/images/scenarios/01.jpg" width="176" alt="在两个可行方案之间取舍的示意图"></td>
    <td valign="top">
      <strong>01. 两个方案选一个</strong><br>
      <strong>可以这样问</strong>　两个方案都可做，但只够投入一周。先做哪个，放弃另一个的代价是什么？<br>
      <strong>可以得到什么</strong>　可行备选的取舍，及会改变首选的一项测试
    </td>
  </tr>
  <tr>
    <td valign="top"><img src="docs/images/scenarios/02.jpg" width="176" alt="把初次报价与同口径价格对照的示意图"></td>
    <td valign="top">
      <strong>02. 比较报价</strong><br>
      <strong>可以这样问</strong>　第一个报价给我留下了比较基准。已有同口径成交价，我该怎么估合理区间？<br>
      <strong>可以得到什么</strong>　独立估价和核对首个报价的方法
    </td>
  </tr>
  <tr>
    <td valign="top"><img src="docs/images/scenarios/03.jpg" width="176" alt="比较同一条件下两种方案措辞的示意图"></td>
    <td valign="top">
      <strong>03. 比较两种说法</strong><br>
      <strong>可以这样问</strong>　两份方案价格、条件完全一样，只是分别写成「保留 80%」和「减少 20%」。我的偏好为何不同？<br>
      <strong>可以得到什么</strong>　等价条件核对，以及对照两种措辞的办法
    </td>
  </tr>
</table>

### 投入止损

<table>
  <tr>
    <td valign="top"><img src="docs/images/scenarios/04.jpg" width="176" alt="把已投入的资源和未来选择分开衡量的示意图"></td>
    <td valign="top">
      <strong>04. 避免越亏越投</strong><br>
      <strong>可以这样问</strong>　已投工时无法收回，我还是倾向继续。现在重做决定时应该算哪些成本？<br>
      <strong>可以得到什么</strong>　将可回收价值、退出成本和未来收益列入比较
    </td>
  </tr>
  <tr>
    <td valign="top"><img src="docs/images/scenarios/05.jpg" width="176" alt="比较继续、暂停和退出三条路径的示意图"></td>
    <td valign="top">
      <strong>05. 继续、暂停或退出</strong><br>
      <strong>可以这样问</strong>　我可以继续维护、暂停一个月，或把人手转到另一项目。怎样比较这三种做法？<br>
      <strong>可以得到什么</strong>　可行备选、资源取舍和继续投入的门槛
    </td>
  </tr>
</table>

### 人际冲突

<table>
  <tr>
    <td valign="top"><img src="docs/images/scenarios/06.jpg" width="176" alt="对比公开讨论与私下交流的示意图"></td>
    <td valign="top">
      <strong>06. 公开讨论改变意见</strong><br>
      <strong>可以这样问</strong>　对方私下和公开表达不同，现场也有同伴施压。我该先确认什么？<br>
      <strong>可以得到什么</strong>　区分观察与动机猜测，设计一次补问或单独对照
    </td>
  </tr>
  <tr>
    <td valign="top"><img src="docs/images/scenarios/07.jpg" width="176" alt="期待、行为和对方反应相互影响的示意图"></td>
    <td valign="top">
      <strong>07. 期待影响互动</strong><br>
      <strong>可以这样问</strong>　我预期对方会拒绝，于是没给他解释的机会。怎样看清这个互动循环？<br>
      <strong>可以得到什么</strong>　区分预期、可观察的对待方式和对方反应
    </td>
  </tr>
</table>

### 团队管理

<table>
  <tr>
    <td valign="top"><img src="docs/images/scenarios/08.jpg" width="176" alt="对照现有表现和新岗位任务的示意图"></td>
    <td valign="top">
      <strong>08. 晋升前复核</strong><br>
      <strong>可以这样问</strong>　候选人个人业绩好，不过新岗位主要靠带人和协调。试岗该测什么？<br>
      <strong>可以得到什么</strong>　对照新岗位关键任务，定义试岗证据
    </td>
  </tr>
  <tr>
    <td valign="top"><img src="docs/images/scenarios/09.jpg" width="176" alt="用独立维度评估不同能力的示意图"></td>
    <td valign="top">
      <strong>09. 拆分评价维度</strong><br>
      <strong>可以这样问</strong>　面试者表达流畅，评审因此觉得他也擅长交付。怎么分开验证？<br>
      <strong>可以得到什么</strong>　独立评价标准和对应行为证据
    </td>
  </tr>
  <tr>
    <td valign="top"><img src="docs/images/scenarios/10.jpg" width="176" alt="对照启动时记录与项目结果的示意图"></td>
    <td valign="top">
      <strong>10. 用记录复盘</strong><br>
      <strong>可以这样问</strong>　项目失败后有人说早就知道。我们有启动时的预估和会议记录，怎么对照？<br>
      <strong>可以得到什么</strong>　事前记录与事后判断的差异，以及可改进的决策步骤
    </td>
  </tr>
</table>

### 学习成长

<table>
  <tr>
    <td valign="top"><img src="docs/images/scenarios/11.jpg" width="176" alt="比较当场反馈和隔天作答的示意图"></td>
    <td valign="top">
      <strong>11. 比较反馈时点</strong><br>
      <strong>可以这样问</strong>　同类练习用即时反馈还是延迟反馈？我想同时测当场纠错和隔天独立作答。<br>
      <strong>可以得到什么</strong>　反馈时点的对照方案和两种测量口径
    </td>
  </tr>
  <tr>
    <td valign="top"><img src="docs/images/scenarios/12.jpg" width="176" alt="调换词表顺序来观察记忆的示意图"></td>
    <td valign="top">
      <strong>12. 检查序列记忆</strong><br>
      <strong>可以这样问</strong>　在词表回忆练习里，孩子好像更容易记住最后几项。怎样用换序和同样的延迟验证？<br>
      <strong>可以得到什么</strong>　检查列表位置影响的小实验及适用范围
    </td>
  </tr>
</table>

### 商业经营

<table>
  <tr>
    <td valign="top"><img src="docs/images/scenarios/13.jpg" width="176" alt="观察用户在哪个报名步骤停下的示意图"></td>
    <td valign="top">
      <strong>13. 找到用户卡点</strong><br>
      <strong>可以这样问</strong>　读完活动指引的人在哪一步停住？我准备观察他们能否独立完成报名。<br>
      <strong>可以得到什么</strong>　从看到、理解到行动的观察步骤和记录口径
    </td>
  </tr>
  <tr>
    <td valign="top"><img src="docs/images/scenarios/14.jpg" width="176" alt="补看反馈中未被覆盖的用户的示意图"></td>
    <td valign="top">
      <strong>14. 补齐缺失反馈</strong><br>
      <strong>可以这样问</strong>　目前结果只包含主动留言的用户。我想判断是否扩大服务，应该补看哪些人？<br>
      <strong>可以得到什么</strong>　识别未回应、退出和未知样本，明确统计分母
    </td>
  </tr>
  <tr>
    <td valign="top"><img src="docs/images/scenarios/15.jpg" width="176" alt="把交付速度与定制方案放在一起试用的示意图"></td>
    <td valign="top">
      <strong>15. 验证产品差异</strong><br>
      <strong>可以这样问</strong>　已观察到用户在意交付速度。两个方案中，一个主打速度，另一个主打定制，先测什么？<br>
      <strong>可以得到什么</strong>　把产品差异转成可观察的用户选择
    </td>
  </tr>
  <tr>
    <td valign="top"><img src="docs/images/scenarios/16.jpg" width="176" alt="按实际贡献对待处理事项排序的示意图"></td>
    <td valign="top">
      <strong>16. 按贡献排优先级</strong><br>
      <strong>可以这样问</strong>　有每类问题的真实次数和处理工时。先解决哪类问题最可能节省时间？<br>
      <strong>可以得到什么</strong>　按业务目标排序和累计贡献，不预设固定比例
    </td>
  </tr>
</table>

### 风险判断

<table>
  <tr>
    <td valign="top"><img src="docs/images/scenarios/17.jpg" width="176" alt="用故障记录和统计口径估计频率的示意图"></td>
    <td valign="top">
      <strong>17. 用记录校准频率</strong><br>
      <strong>可以这样问</strong>　最近一次故障印象很深，我感觉它很常见。怎样用完整记录估计？<br>
      <strong>可以得到什么</strong>　对照口径、分母和实际发生率
    </td>
  </tr>
  <tr>
    <td valign="top"><img src="docs/images/scenarios/18.jpg" width="176" alt="检查可能改变当前判断的反证示意图"></td>
    <td valign="top">
      <strong>18. 主动验证反证</strong><br>
      <strong>可以这样问</strong>　我看好一个方案，发现自己只保留了支持它的试验结果。什么证据会让我改判？<br>
      <strong>可以得到什么</strong>　一个反证测试，及通过、暂停或换路的条件
    </td>
  </tr>
</table>

### 长期规划

<table>
  <tr>
    <td valign="top"><img src="docs/images/scenarios/19.jpg" width="176" alt="用历史实际用时安排下一轮工期的示意图"></td>
    <td valign="top">
      <strong>19. 用历史工时估期</strong><br>
      <strong>可以这样问</strong>　三次同范围任务都超期，实际工时有记录。怎样给下一轮排期？<br>
      <strong>可以得到什么</strong>　使用同类实际时长调整估期和缓冲
    </td>
  </tr>
  <tr>
    <td valign="top"><img src="docs/images/scenarios/20.jpg" width="176" alt="对比远离与临近截止日时的选择示意图"></td>
    <td valign="top">
      <strong>20. 查临近时的偏好变化</strong><br>
      <strong>可以这样问</strong>　时间宽松时我选长期方案，到了截止日又改选即时收益。怎样验证变化来自临近感？<br>
      <strong>可以得到什么</strong>　可比较的时间安排和复盘记录，留出其他解释
    </td>
  </tr>
</table>

每个场景都提供了一个可尝试的提问方向。候选概念取决于实际事实和证据边界，清单可用来组织验证，并帮助解释为何某个概念被采用或排除。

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
