# Skills

| Skill | Use it for |
|---|---|
| `gtm-brain` | One memory for the whole go-to-market, where every file uses one company name and domain, so a single account's signals, people and earlier calls connect: companies with owner and stage, call notes, signals, people (champions, buyers, blockers), value proposition, competitors, company and personal preferences, lessons and which skills get used. An outreach agent and an ops agent read it |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r gtm-brain/skills/* .claude/skills/      # this project only
# or
cp -r gtm-brain/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
