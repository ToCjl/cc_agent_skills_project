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
/plugin marketplace add /home/cjl/skills_project
/plugin install cc@skills-project
```

或命令行：

```bash
claude plugin marketplace add /home/cjl/skills_project
claude plugin install cc@skills-project
```

发布到 GitHub 后，源可换成 `owner/repo`。临时调试也可以直接：

```bash
claude --plugin-dir /home/cjl/skills_project
```

### Codex

```bash
codex plugin marketplace add /home/cjl/skills_project
codex plugin add cc@skills-project
```

推送到 Git 仓库后，`plugin marketplace add` 同样接受仓库 URL。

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