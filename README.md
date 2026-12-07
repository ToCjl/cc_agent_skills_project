# skills-project

Claude Code / Codex 技能插件集。

## 插件

| 插件 | 技能 | 说明 |
| --- | --- | --- |
| `cc` | `orient` | 生成并维护带提交戳、证据引用和漂移检查的仓库 Agent 导览。 |

## 安装

仓库根同时是插件根和 marketplace 根，Claude Code 与 Codex 共用 `.claude-plugin/` 清单。

### Claude Code

交互式：

```
/plugin marketplace add ToCjl/cc_agent_skills_project
/plugin install cc@skills-project
```

或命令行：

```bash
claude plugin marketplace add ToCjl/cc_agent_skills_project
claude plugin install cc@skills-project
```

本地开发时可以直接加载当前目录，改动立即生效：

```bash
claude --plugin-dir /home/cjl/skills_project
```

### Codex

```bash
codex plugin marketplace add https://github.com/ToCjl/cc_agent_skills_project.git
codex plugin add cc@skills-project
```

本地开发时也可以把上面第一行换成 `codex plugin marketplace add /home/cjl/skills_project`。

## 使用

- Claude Code：`/cc:orient init`、`/cc:orient refresh`、`/cc:orient check`；不带模式时已有导览则 refresh，否则 init。
- Codex：`$orient init`、`$orient refresh`、`$orient check`。

生成物写入目标仓库的 `docs/orient/`，并在其 `AGENTS.md` 追加指向导览的标记块。

## 结构

```
.claude-plugin/
  plugin.json        # 插件清单
  marketplace.json   # marketplace 清单（Claude Code 与 Codex 共用）
skills/
  orient/
    SKILL.md
    agents/openai.yaml
    references/
    scripts/
    templates/
```