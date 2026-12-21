# Skills

| Skill | Use it for |
|---|---|
| `sale-season-brain` | One playbook for a big sale season that ads, email, site, offer and support all work from: the sale kept in its own campaign while evergreen ads keep their share, day-one ads, a rule for giving winners their own ad sets, budget pacing, the deepest discounts kept for email, the same offer and stock wording everywhere, how prospecting ads switch after the sale, and guardrails checked before each push |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r sale-season-brain/skills/* .claude/skills/      # this project only
# or
cp -r sale-season-brain/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
