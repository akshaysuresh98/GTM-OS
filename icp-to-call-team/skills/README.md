# Skills

| Skill | Use it for |
|---|---|
| `icp-to-call-team` | A GTM lead agent and nine agents that take one ICP from definition to booked calls: ICP, signals, CRM check, research with a fit score, buying-group mapping, first touch, follow-ups, reply handling and a weekly analyst, with every message waiting for a person's yes |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r icp-to-call-team/skills/* .claude/skills/      # this project only
# or
cp -r icp-to-call-team/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
