# Skills

| Skill | Use it for |
|---|---|
| `ecom-growth-desk` | An ecom growth desk in seven steps: customer research into storylines and use moments, creative from a written core concept, creators and short-video formats, a four-campaign ad account with test and growth rules, the page after the click with one-change tests on revenue per visitor, email flows and retention, and the numbers that overrule each other (margin after ads, blended return on clean revenue, new-customer return, spend tiers, concentration) |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r ecom-growth-desk/skills/* .claude/skills/      # this project only
# or
cp -r ecom-growth-desk/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
