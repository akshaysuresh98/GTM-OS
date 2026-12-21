# Skills

| Skill | Use it for |
|---|---|
| `awareness-funnel-map` | Map every live ad in an account (yours or a reference brand's) to the buyer's awareness stage, from unaware to most aware, with each stage's share of ads, the job its opening does, and the page it lands on; then compare your own account against it to find empty or thin stages |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r awareness-funnel-map/skills/* .claude/skills/      # this project only
# or
cp -r awareness-funnel-map/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
