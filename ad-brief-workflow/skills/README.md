# Skills

| Skill | Use it for |
|---|---|
| `ad-brief-workflow` | Paid social creative briefs in seven steps: pull the category's live ads launched in the last three months, keep the ones that run longest and are duplicated most, break each into opening, format, angle and offer, check each pattern against your own test log, write the brief (bet, audience, concept, openings in customers' words), break apart briefs where a single ad carries two promises, and score the draft before an editor sees it |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r ad-brief-workflow/skills/* .claude/skills/      # this project only
# or
cp -r ad-brief-workflow/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
