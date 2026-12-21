# Skills

| Skill | Use it for |
|---|---|
| `sales-cycle-desk` | The sales cycle from target list to signed deal in eight steps: ICP and lookalikes, signals (funding, hiring, job changes, site visitors, earnings calls), account research and qualification, contacts and the buying group, first touch and follow-ups, call prep and call insights, objections and missed questions, and the close (business case, value calculator, proposal, pipeline review) |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r sales-cycle-desk/skills/* .claude/skills/      # this project only
# or
cp -r sales-cycle-desk/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
