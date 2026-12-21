# Skills

| Skill | Use it for |
|---|---|
| `growth-plays` | Picking and running one of seven growth plays, deciding what to do with live ads, holding a sale push that breaks its limits, and pricing a creator deal |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r growth-plays/skills/* .claude/skills/      # this project only
# or
cp -r growth-plays/skills/* ~/.claude/skills/                                 # every project
```

Then ask: *"Which of our ads should we kill or scale?"* or *"Is this creator's price fair?"* Other agents that read `SKILL.md` folders can load the same folder.
