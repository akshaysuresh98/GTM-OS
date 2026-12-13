# Skills

| Skill | Use it for |
|---|---|
| `signal-engine` | A daily draft-only agent team: signal screening, briefs, first emails and LinkedIn messages, a scored draft gate, weekly LinkedIn posts, AI answer share checks and follow-ups |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r signal-engine/skills/* .claude/skills/      # this project only
# or
cp -r signal-engine/skills/* ~/.claude/skills/                                 # every project
```

Then ask: *"Set up the signal engine for our tier 1 accounts"*, *"Score these drafts"* or *"Which companies do AI assistants name for our buyers' questions?"* Other agents that read `SKILL.md` folders can load the same folder.
