<!-- orient
schema: 1
verified-at: <40 位 commit sha | none>
date: <YYYY-MM-DD>
sources:
  - "<workspace 清单，如 package.json / pnpm-workspace.yaml>"
  - "<本页所有 path:line 引用涉及的源码/配置路径>"
  - "<CI 配置，如 .github/workflows/**>"
  - "<顶层结构文件，如 README.md / AGENTS.md / Dockerfile>"
-->

# <项目名> — Agent 导览

<!-- 任何一节没有实质内容就删除整节（例外：第 6 节若确认无跨模块约定，保留并写“未发现跨模块约定（已查 <path>）”）；删除后重排编号，并修正开头导航。 -->

> 这是给 agent 的入职导览，不是代码百科。**代码始终是唯一事实来源**；本页只负责让你少走弯路。先读快速上手，再按仓库地图定位，最后看坑与禁区。

## 1. 这是什么

<2–4 段：项目解决什么问题；核心领域概念 3–5 个，每个一句；明确不做什么或不在本仓库范围。>

## 2. 快速上手

<!-- 有 package manifest 但无依赖时，保留本行写“无依赖”并给出证据；只有仓库完全没有依赖概念（如单文件脚本）时才删除本行。不要编造安装命令。 -->

| 目的 | 命令 | 出处 |
|---|---|---|
| 安装依赖 | `<command>` | `<path>` |
| 本地运行 | `<command>` | `<path>` |
| 测试 | `<command>` | `<path>` |
| lint / format | `<command>` | `<path>` |
| 构建 | `<command>` | `<path>` |

**环境前提：** <运行时版本；外部服务；环境变量名（只写名字，不写值）>。

**改完代码的最小验证：** `<command>`（出处：`<path>`）。

## 3. 仓库地图

本表只列影响改动决策的目录；vendored、generated、build output 已跳过。

| 路径 | 职责 | 什么时候来这里 |
|---|---|---|
| `<path>` | <一句话> | <场景> |

## 4. 架构与数据流

**入口：** <进程/CLI/HTTP handler/UI root/worker，附路径。>

**一条主链路：**

1. <触发>
2. <入口>
3. <编排>
4. <领域逻辑>
5. <持久化/外部调用>
6. <返回/副作用>

<可选：模块依赖图，用 ASCII 或 Mermaid；只在比文字更清楚时加。>

## 5. 模块索引

<若仓库只有单区域，删除本节和 `modules/`，把细节并进“架构与数据流”“跨模块约定”“常见改动入口”三节；删除后后续章节重新编号，并修正开头导航。>

| 模块 | 职责 | 文档 |
|---|---|---|
| `<name>` | <一句话> | [`modules/<slug>.md`](modules/<slug>.md) |

## 6. 跨模块约定

<!-- 只写不成文、且至少 3 处一致的约定；语言/框架默认行为不写。每条给 2–3 个例子路径。没有满足条件的约定时，写“未发现跨模块约定（已查 <path>、<path>）”，不要编。 -->

- **<主题>**：<约定>。例：`<path:line>`、`<path:line>`。

## 7. 常见改动入口

| 我要改… | 从这里开始 | 注意 |
|---|---|---|
| <需求> | `<path>` | <坑/约束> |

## 8. 坑与禁区

- **<坑>**：<会怎么咬人；怎么避开>。证据：`<path:line>`。
- **不要手改** `<generated path>`：它由 `<command>` 生成。
- **隐藏前提**：<必须先跑的命令、必须启动的服务、必须种的数据>。

## 9. 延伸阅读

<!-- 只保留实际存在的链接；不存在的文档不要写成死链。 -->

- [`README.md`](../../README.md) — <它覆盖什么，本文不重复>
- [`CONTRIBUTING.md`](../../CONTRIBUTING.md) — <...>
- <ADR/架构文档链接>

## 10. 维护

- 本页由 orient 技能生成（Claude Code：`/cc:orient`；Codex：`$orient`）；文首 `verified-at` 是最后核对代码的 commit 或 `none` 临时戳。
- 与 `HEAD` 不一致或不可达时，把它当线索而非事实；请用户运行 check 模式查看漂移，refresh 模式增量更新（Claude Code：`/cc:orient check|refresh`；Codex：`$orient check|refresh`）。
- `verified-at: none` 表示仓库无版本历史，或刷新时纳入了未提交源码并因此没有声称覆盖 `HEAD`。
- 覆盖范围：<哪些模块/目录>；未覆盖：<哪些>。
- 不要手改本目录；需要更新时请用户运行 orient 的 refresh 模式（Claude Code：`/cc:orient refresh`；Codex：`$orient refresh`）。
