# Skills

| Skill | Use it for |
|---|---|
| `paid-social-team` | Eight agents that run the paid social loop from competitor research to scaling winners: ad researcher, angle finder, brief writer, creative maker, launcher, media buyer, reporter and learnings keeper, deciding on cost per business result and asking before every launch, pause or budget change |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r paid-social-team/skills/* .claude/skills/      # this project only
# or
cp -r paid-social-team/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
