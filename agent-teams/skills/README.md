# Skills

| Skill | Use it for |
|---|---|
| `agent-teams` | Choosing a shape for a shared team of agents, and checking, logging and reporting its scheduled jobs |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r agent-teams/skills/* .claude/skills/      # this project only
# or
cp -r agent-teams/skills/* ~/.claude/skills/                                 # every project
```

Then ask: *"Set up a reply desk team for us"* or *"Check our scheduled agent jobs"*. Other agents that read `SKILL.md` folders can load the same folder.
