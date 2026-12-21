# Skills

| Skill | Use it for |
|---|---|
| `linkedin-lead-gen-team` | A dozen single-purpose agents that turn LinkedIn activity into booked calls, built on one principle: no lead hears from us until there's a genuine reason for them to answer. The jobs run from ICP and signals through a scored list, checked contact data, research, invite notes, first messages, nudges, reply triage, tiered call booking and giveaway posts, to a weekly report compared with your own past results |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r linkedin-lead-gen-team/skills/* .claude/skills/      # this project only
# or
cp -r linkedin-lead-gen-team/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
