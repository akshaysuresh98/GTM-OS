# Skills

| Skill | Use it for |
|---|---|
| `paid-ads-brain` | A memory of every ad the team has tested: tags (angle, format, audience, awareness stage), the bet behind each ad written before it spends, results and verdicts with the deciding number, lessons per batch, and buyers' words from reviews, calls, ad comments and forums. A media agent proposes verdicts each morning and a creative agent answers what to test next |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r paid-ads-brain/skills/* .claude/skills/      # this project only
# or
cp -r paid-ads-brain/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
