# Skills

| Skill | Use it for |
|---|---|
| `lean-gtm-team` | Seven working agents plus a coordinating chief of staff for a small B2B team (prospecting, founder content, call follow-up, proposals, pipeline nudges, competitor notes, CRM upkeep). Each piece of work becomes a card on a single review board, and only cards a person marks approved reach a buyer or the CRM |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r lean-gtm-team/skills/* .claude/skills/      # this project only
# or
cp -r lean-gtm-team/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
