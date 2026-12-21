# Skills

| Skill | Use it for |
|---|---|
| `marketing-lead-team` | One lead agent steers seven working desks (ads, creative, content, email, pages, positioning, reporting). It writes a start-of-week review, checks money mid-week, briefs each desk and records every decision; a person approves spend, brand and anything that goes out |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r marketing-lead-team/skills/* .claude/skills/      # this project only
# or
cp -r marketing-lead-team/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
