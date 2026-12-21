# Skills

| Skill | Use it for |
|---|---|
| `full-funnel-sales-team` | Twelve agents from first signal to booked call in four steps (find the accounts, find the people, write the outreach, run the pipeline): ICP, signals, lookalikes of best customers, buying group, verified contacts, research, email and LinkedIn writers, reply handling, follow-ups, meeting prep and a CRM keeper, all reading one sales brain and waiting for a person's yes |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r full-funnel-sales-team/skills/* .claude/skills/      # this project only
# or
cp -r full-funnel-sales-team/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
