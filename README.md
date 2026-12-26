<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/banner-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/banner-light.svg" />
    <img alt="J (xiaomaozjj666) — LLM Agent Engineering · A-Share Quant · Security Systems" src="./assets/banner-light.svg" width="100%" />
  </picture>
</div>

<br />

你好，我是 **J**，专注 **LLM 应用工程化**、**A 股量化投研系统** 与 **采集/安全审计工具链**。日常开发以 **Python** 和 **TypeScript** 为主，**C / C++17** 为辅；在线数据分析工作台部署在 **[jjz68.cn ↗](https://jjz68.cn)**。

- **可核验的 LLM Agent 工程**：受控工具循环、确定性复算与哈希链存证、MCP 数据面与评测回归门禁。
- **全栈量化投研系统**：多专家协同研判、截面因子研究闭环、防过拟合回测（DSR / CSCV / Walk-Forward）、A 股实盘规则模拟盘。
- **采集与安全审计工具链**：隐身 HTTP / 浏览器渲染 / 自适应解析、SSRF 纵深防护、OpenAI 兼容中转 API 的安全与质量审计。

以下 6 个活跃开源项目均配备 **GitHub Actions 持续集成与覆盖率/质量门禁**，其中 5 个带界面项目均提供 **Windows 原生 WebView2 桌面程序**。

<p align="left">
  <img src="https://img.shields.io/badge/Python-161b22?style=flat-square&logo=python&logoColor=e6edf3" alt="Python" />
  <img src="https://img.shields.io/badge/TypeScript-161b22?style=flat-square&logo=typescript&logoColor=e6edf3" alt="TypeScript" />
  <img src="https://img.shields.io/badge/C%2B%2B17-161b22?style=flat-square&logo=cplusplus&logoColor=e6edf3" alt="C++17" />
  <img src="https://img.shields.io/badge/FastAPI-161b22?style=flat-square&logo=fastapi&logoColor=e6edf3" alt="FastAPI" />
  <img src="https://img.shields.io/badge/React%2019-161b22?style=flat-square&logo=react&logoColor=e6edf3" alt="React 19" />
  <img src="https://img.shields.io/badge/LangGraph-161b22?style=flat-square" alt="LangGraph" />
  <img src="https://img.shields.io/badge/MCP-161b22?style=flat-square" alt="MCP" />
  <a href="https://jjz68.cn" target="_blank" rel="noopener noreferrer"><img src="https://img.shields.io/badge/Live%20Workbench-jjz68.cn-1f6feb?style=flat-square&labelColor=161b22" alt="Live Workbench jjz68.cn" /></a>
</p>

<br />

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/xiaomaozjj666/xiaomaozjj666/output-3d-contrib/profile-3d-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/xiaomaozjj666/xiaomaozjj666/output-3d-contrib/profile-3d-light.svg" />
    <img alt="3D Isometric GitHub Contribution Skyline" src="https://raw.githubusercontent.com/xiaomaozjj666/xiaomaozjj666/output-3d-contrib/profile-3d-light.svg" width="100%" />
  </picture>
</div>

## 开源项目总览

<table>
  <thead>
    <tr>
      <th align="left" width="23%">项目 &amp; CI</th>
      <th align="left" width="49%">定位与核心能力</th>
      <th align="left" width="28%">质量基线与交付形态</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td valign="top" width="23%">
        <a href="https://github.com/xiaomaozjj666/stock-research-system"><strong>stock-research-system</strong></a><br /><br />
        <a href="https://github.com/xiaomaozjj666/stock-research-system/actions/workflows/ci.yml?query=branch%3Amain"><img src="https://img.shields.io/github/actions/workflow/status/xiaomaozjj666/stock-research-system/ci.yml?style=flat-square&label=CI&labelColor=161b22&color=2ea043&branch=main" alt="stock-research-system CI" height="20" /></a>
      </td>
      <td valign="top" width="49%">
        A 股全栈投研平台：多专家研判（多空证据计分卡与反转触发条件）、「今日」异动聚合、因子研究与声明式 <code>program.md</code> 自动研究闭环（预注册防前视与封存盲测）、外部金融频道信源接入、QuantStats Tearsheet 与块自助蒙特卡洛稳健性评级、Walk-Forward/PSR/DSR/CSCV 防过拟合回测、A 股精确分位涨跌停与双边过户费模拟盘、Webhook SSRF 防护、同构报告 Lint 与视觉门禁、SQLite 历史与 MCP
      </td>
      <td valign="top" width="28%">
        <code>4181</code> 单测 · <code>25</code> E2E<br />
        行覆盖 <code>94.7%</code><br />
        Web · 原生桌面应用
      </td>
    </tr>
    <tr>
      <td valign="top" width="23%">
        <a href="https://github.com/xiaomaozjj666/data-analysis-agent"><strong>data-analysis-agent</strong></a><br />
        <sub><a href="https://jjz68.cn">在线演示 jjz68.cn ↗</a></sub><br /><br />
        <a href="https://github.com/xiaomaozjj666/data-analysis-agent/actions/workflows/ci.yml?query=branch%3Amain"><img src="https://img.shields.io/github/actions/workflow/status/xiaomaozjj666/data-analysis-agent/ci.yml?style=flat-square&label=CI&labelColor=161b22&color=2ea043&branch=main" alt="data-analysis-agent CI" height="20" /></a>
      </td>
      <td valign="top" width="49%">
        LLM 数据分析工作台：Plan-and-Execute + ReAct、结构感知工具输出压缩与多表 Schema/指标血缘图谱、即时列画像直方图、交互式只读 SQL 探索器、图表点击追问与智能建议、零依赖图表 HTML 自检与像素差防裁切门禁、沙箱 <code>Fix:</code> 自愈（二级求值 AST 加固与资源收口）、有据经营简报核验（Ed25519 账本）、MCP 数据面、Plotly + ECharts 双引擎
      </td>
      <td valign="top" width="28%">
        <code>2280</code> 后端 + <code>608</code> 前端<br />
        Live Demo · CLI · MCP<br />
        Docker · 原生桌面应用
      </td>
    </tr>
    <tr>
      <td valign="top" width="23%">
        <a href="https://github.com/xiaomaozjj666/issue-agent"><strong>issue-agent</strong></a><br /><br />
        <a href="https://github.com/xiaomaozjj666/issue-agent/actions/workflows/ci.yml?query=branch%3Amain"><img src="https://img.shields.io/github/actions/workflow/status/xiaomaozjj666/issue-agent/ci.yml?style=flat-square&label=CI&labelColor=161b22&color=2ea043&branch=main" alt="issue-agent CI" height="20" /></a>
      </td>
      <td valign="top" width="49%">
        GitHub Issue 根因分析智能体：有界只读工具循环（跨文件符号调用图 + 结构感知输出压缩 + 覆盖率账本）、三态反证核验（<code>confirmed</code>/<code>needs_validation</code>/<code>rejected</code>）、确定性证据与 PatchAudit <code>Fix:</code> 自愈门禁、植入 Bug A/B 基准与携证据 PR、离线 HTML 自检与防裁切 E2E、5 类交互图表、批量分析、红绿补丁验证、导入白名单与安全姿态告警
      </td>
      <td valign="top" width="28%">
        <code>830</code> 测试<br />
        <code>26</code> Playwright E2E<br />
        CLI · Docker<br />
        原生桌面应用
      </td>
    </tr>
    <tr>
      <td valign="top" width="23%">
        <a href="https://github.com/xiaomaozjj666/web-crawler"><strong>web-crawler</strong></a><br /><br />
        <a href="https://github.com/xiaomaozjj666/web-crawler/actions/workflows/ci.yml?query=branch%3Amaster"><img src="https://img.shields.io/github/actions/workflow/status/xiaomaozjj666/web-crawler/ci.yml?style=flat-square&label=CI&labelColor=161b22&color=2ea043&branch=master" alt="web-crawler CI" height="20" /></a>
      </td>
      <td valign="top" width="49%">
        Scrapling 风格隐身爬虫库（PyPI <code>stealth-web-crawler</code>）：自适应选择器、TLS 指纹隐身、JS 渲染、封禁感知 SessionPool 与 AIMD 并发 Spider、统一 <code>channels</code> 站点适配器（雪球/公告/V2EX/B 站/GitHub/RSS）与 <code>doctor</code> 健康巡检、结构感知 AI 输出压缩、<code>fit_markdown</code>、<code>/v1/scrape</code> 与 <code>/v1/map</code>、JS 逆向与验证码、MCP、全入口 SSRF 防护与流式硬限额
      </td>
      <td valign="top" width="28%">
        <code>4665</code> 测试 · PyPI<br />
        在线文档站 · CLI · MCP<br />
        原生桌面应用
      </td>
    </tr>
    <tr>
      <td valign="top" width="23%">
        <a href="https://github.com/xiaomaozjj666/relay-audit"><strong>relay-audit</strong></a><br /><br />
        <a href="https://github.com/xiaomaozjj666/relay-audit/actions/workflows/ci.yml?query=branch%3Amaster"><img src="https://img.shields.io/github/actions/workflow/status/xiaomaozjj666/relay-audit/ci.yml?style=flat-square&label=CI&labelColor=161b22&color=2ea043&branch=master" alt="relay-audit CI" height="20" /></a>
      </td>
      <td valign="top" width="49%">
        OpenAI 兼容中转 API 安全与质量审计（PyPI <code>relay-audit</code>）：流式分块遥测（TTFT/TPOT/ITL 与假流式检测）、多轮上游路由漂移/静默回退与配额池网关指纹探针、严格 <code>json_schema</code>/工具调用/双向 System Prompt 与缓存校验、四态判定与 26 项对抗门禁、82 项规则 <code>Fix:</code> 修复指引与离线 HTML <code>check-html</code> 自检、哈希链证据包 v2（verdict 单一真源与递归脱敏）、多端点对比矩阵
      </td>
      <td valign="top" width="28%">
        <code>793</code> 测试 · PyPI<br />
        CLI · 历史报告台<br />
        原生桌面应用
      </td>
    </tr>
    <tr>
      <td valign="top" width="23%">
        <a href="https://github.com/xiaomaozjj666/programming-exercises"><strong>programming-exercises</strong></a><br /><br />
        <a href="https://github.com/xiaomaozjj666/programming-exercises/actions/workflows/ci.yml?query=branch%3Amain"><img src="https://img.shields.io/github/actions/workflow/status/xiaomaozjj666/programming-exercises/ci.yml?style=flat-square&label=CI&labelColor=161b22&color=2ea043&branch=main" alt="programming-exercises CI" height="20" /></a>
      </td>
      <td valign="top" width="49%">
        多语言编程练习与基准：C / C++17 / JS / Python 八题四件套（题面 · 三级提示 · stub · 合约测试 · 进度追踪）、三语一致进制转换器、项目骨架与三语基准
      </td>
      <td valign="top" width="28%">
        <code>174</code> 核心断言<br />
        <code>92</code> 学习体系测试<br />
        纯标准库零依赖
      </td>
    </tr>
  </tbody>
</table>

<details>
<summary><strong>技术栈与工程基线</strong>（6 仓库统一 CI · 视觉防裁切门禁 · 原生桌面端 · MCP · 安全红线）</summary>

<br />

- **语言与核心框架**：Python 3.11–3.13（FastAPI / LangGraph / Pytest / Ruff）、TypeScript & React 19（Vite / Vitest / Playwright）、C / C++17。
- **质量与可核验门禁**：全部 6 仓库配备 GitHub Actions CI；报告类项目内置离线 HTML 自检与像素防裁切门禁，关键数据结论支持独立复算与 Ed25519 / 哈希链证据包。
- **多形态交付**：5 个带界面项目提供 Windows 原生 WebView2 桌面程序；数据分析、投研与爬虫项目均开放 **MCP** 协议数据面，支持与其他 Agent 协同调用。
- **安全纵深**：全入口 SSRF 防护与 DNS 钉扎、受限 AST 沙箱与导入白名单、证据包递归脱敏与供应链 CI 校验。

</details>

## 精选项目界面实拍

<details open>
<summary><strong>1. stock-research-system — A 股全栈投研平台</strong>（8 专家研判 · 量化回测与防过拟合审计）</summary>

<br />

[stock-research-system](https://github.com/xiaomaozjj666/stock-research-system) — 多路专家并行研判 + 仲裁闭环、真实 A 股策略回测与防过拟合审计、A 股规则模拟盘与每日异动聚合，支持生产单端口托管与 Windows 原生桌面程序。

| 深度研究报告总览（8 专家研判 + 消息情绪） | 量化回测实战（600519 双线权益曲线与审计） |
| :---: | :---: |
| <img src="https://raw.githubusercontent.com/xiaomaozjj666/stock-research-system/main/docs/screenshots/report-overview.png" alt="股票深度研究报告" width="100%" /> | <img src="https://raw.githubusercontent.com/xiaomaozjj666/stock-research-system/main/docs/screenshots/quant-backtest.png" alt="量化回测实战" width="100%" /> |

</details>

<details open>
<summary><strong>2. data-analysis-agent — LLM 数据分析工作台</strong>（20 万行密度聚合 · 有据经营简报核验 · 在线体验 jjz68.cn）</summary>

<br />

[data-analysis-agent](https://github.com/xiaomaozjj666/data-analysis-agent)（在线体验：[https://jjz68.cn](https://jjz68.cn)）— 从数据清洗、20 万行服务端密度聚合视图到**有据经营简报核验**（原始明细独立复算 + Ed25519 哈希链账本与零信任证据包），并提供 MCP 数据面开放给其他 Agent。

| 20 万行大数据分析工作台（密度网格与分组对比） | 有据经营简报核验（原表复算捕获 -442 笔差额） |
| :---: | :---: |
| <img src="https://raw.githubusercontent.com/xiaomaozjj666/data-analysis-agent/main/docs/screenshots/overview-light.png" alt="数据分析工作台" width="100%" /> | <img src="https://raw.githubusercontent.com/xiaomaozjj666/data-analysis-agent/main/docs/screenshots/sales-audit-light.png" alt="经营简报核验" width="100%" /> |

</details>

<details>
<summary><strong>3. issue-agent — GitHub Issue 根因分析智能体</strong>（只读源码调查轨迹 · 批量仓库分析队列）</summary>

<br />

[issue-agent](https://github.com/xiaomaozjj666/issue-agent) — 默认只读探索仓库源码并交叉核验行级代码证据，内置 5 类交互分析图表与批量仓库分析队列；支持本地隔离 worktree 红绿补丁验证与显式确认 PR。

| 只读调查轨迹、5/5 报告能力与根因证据链 | 批量分析队列 · 实时进度与单任务内联报告 |
| :---: | :---: |
| <img src="https://raw.githubusercontent.com/xiaomaozjj666/issue-agent/main/docs/screenshots/report-dark.png" alt="Issue Agent 报告与调查轨迹" width="100%" /> | <img src="https://raw.githubusercontent.com/xiaomaozjj666/issue-agent/main/docs/screenshots/batch-dark.png" alt="Issue Agent 批量分析" width="100%" /> |

</details>

<details>
<summary><strong>4. web-crawler — 隐身采集库与本地工作台</strong>（双栏抓取控制台 · 离线验收与 CSS 字段规则校验）</summary>

<br />

[web-crawler](https://github.com/xiaomaozjj666/web-crawler) — 面向开发者的隐身采集、自适应选择器、回调式 Spider、离线归档验收、CSS/XPath 规则校验、验证码识别与 JS 逆向工具集；默认开启 SSRF 防护与 DNS 钉扎，支持 MCP 与本地原生桌面控制台。

| 网页采集双栏控制台（多页抓取与实时运行日志） | 离线验收、页面提取与 CSS 字段规则实时验证 |
| :---: | :---: |
| <img src="https://raw.githubusercontent.com/xiaomaozjj666/web-crawler/master/docs/screenshots/ui-console.png" alt="Web Crawler 控制台与实时日志" width="100%" /> | <img src="https://raw.githubusercontent.com/xiaomaozjj666/web-crawler/master/docs/screenshots/ui-history.png" alt="离线验收与 CSS 字段规则验证" width="100%" /> |

</details>

<details>
<summary><strong>5. relay-audit &amp; programming-exercises</strong>（中转站对抗审计报告 · 四语言八题四件套学习闭环）</summary>

<br />

[relay-audit](https://github.com/xiaomaozjj666/relay-audit) 面向 OpenAI 兼容中转站提供四态判定、对抗门禁与历史报告台；[programming-exercises](https://github.com/xiaomaozjj666/programming-exercises) 提供四语言八题四件套学习体系与三语算法实测。

| Relay Audit v2.3.8 审计报告（身份替换与可疑模型检出） | programming-exercises 八题四件套学习闭环 |
| :---: | :---: |
| <img src="https://raw.githubusercontent.com/xiaomaozjj666/relay-audit/master/docs/screenshots/report-sample.png" alt="Relay Audit 报告" width="100%" /> | <img src="https://raw.githubusercontent.com/xiaomaozjj666/programming-exercises/main/docs/learning-workflow.svg" alt="八题四件套学习闭环" width="100%" /> |

</details>

## Fork 与社区参与

| 项目 | 说明 |
|---|---|
| [deepseek-harness](https://github.com/xiaomaozjj666/deepseek-harness) | DeepSeek 驱动的可扩展插件框架（Everything is a Plugin），上游 [deepseek-ai/deepseek-harness](https://github.com/deepseek-ai/deepseek-harness) 的 fork（补齐 fork Runner 边界、SSRF 与供应链安全 CI 门禁） |
| [dsh-plugin-describe-image](https://github.com/xiaomaozjj666/dsh-plugin-describe-image) | deepseek-harness 插件：通过 OpenAI 兼容 VLM 端点为纯文本模型赋予视觉能力，上游 [whitelonng/dsh-plugin-describe-image](https://github.com/whitelonng/dsh-plugin-describe-image) 的 fork（补齐 CI 与安装校验） |

## 已归档仓库

| 项目 | 说明 |
|---|---|
| [base-conversion](https://github.com/xiaomaozjj666/base-conversion) | 三语言进制转换与算法耗时基准；已完整合并至 [programming-exercises](https://github.com/xiaomaozjj666/programming-exercises) |
| [code-practice](https://github.com/xiaomaozjj666/code-practice) | 多语言项目工程化骨架；已完整合并至 [programming-exercises/starter-template](https://github.com/xiaomaozjj666/programming-exercises/tree/main/starter-template) |

另有 3 个私有仓库（微信 AI 机器人、个人知识库、智慧零售自主服务机器人比赛工程），暂不公开。

## 联系

如对以上任一项目有疑问、Bug 反馈或改进建议，欢迎在对应仓库直接提交 Issue，或访问在线工作台 **[jjz68.cn](https://jjz68.cn)**。

<br />

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/xiaomaozjj666/xiaomaozjj666/output/github-contribution-grid-snake-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/xiaomaozjj666/xiaomaozjj666/output/github-contribution-grid-snake.svg" />
    <img alt="GitHub contribution grid snake animation" src="https://raw.githubusercontent.com/xiaomaozjj666/xiaomaozjj666/output/github-contribution-grid-snake.svg" width="100%" />
  </picture>
</div>
