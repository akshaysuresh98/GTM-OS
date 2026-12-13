# Skills

| Skill | Use it for |
|---|---|
| `campaign-dashboard` | One read-only page that shows whether live GTM plays are working: pipeline and lift per play, send health, failed runs and spend |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r campaign-dashboard/skills/* .claude/skills/      # this project only
# or
cp -r campaign-dashboard/skills/* ~/.claude/skills/                                 # every project
```

Then ask: *"Build the campaign dashboard from these exports"* or *"Is any campaign at risk this week?"* Other agents that read `SKILL.md` folders can load the same folder.
