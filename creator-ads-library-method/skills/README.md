# Skills

| Skill | Use it for |
|---|---|
| `creator-ads-library-method` | How to read a large library of live creator-led ads and run the same system for your own product: count the ads and where they run from (brand page or creators' own pages), group them by niche, find the recurring video recipe and the comment keywords that trigger a DM, sort every ad by the buyer's awareness stage, and list the few angles that repeat |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r creator-ads-library-method/skills/* .claude/skills/      # this project only
# or
cp -r creator-ads-library-method/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
