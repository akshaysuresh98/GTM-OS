# Skills

| Skill | Use it for |
|---|---|
| `source-library` | Finding which GTM Engineering sources to read for a stage, checking the list for duplicates and stale rows, comparing attribution models, testing a signed webhook receiver and rolling-window signal alerts |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r source-library/skills/* .claude/skills/      # this project only
# or
cp -r source-library/skills/* ~/.claude/skills/                                 # every project
```

Then ask: *"Which sources should I read for stage 4?"*, *"Which sources are due for a recheck?"* or *"Compare attribution models on these exports."* Other agents that read `SKILL.md` folders can load the same folder.
