# Skills

| Skill | Use it for |
|---|---|
| `signal-dm-system` | LinkedIn messages only to people who just gave a reason: signals (post commenters, people engaging with a competitor, job changers), an eight-question yes/no scorecard with points (a high score earns a DM), a first-message template per signal, follow-ups on day three, seven and fourteen, and replies for interested, not now and not a fit |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r signal-dm-system/skills/* .claude/skills/      # this project only
# or
cp -r signal-dm-system/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
