# Skills

| Skill | Use it for |
|---|---|
| `team-os-brain` | One assistant per teammate (outbound, sales, revenue operations, account handover) plus a coordinator, all reading one context file, one deal table, one decision log and one team feed, with routines for funding and hiring signals, first messages, proposals from call notes, discount approvals, the weekly pipeline review, quiet-deal follow-ups, handover catch-ups and security questionnaires |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r team-os-brain/skills/* .claude/skills/      # this project only
# or
cp -r team-os-brain/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
