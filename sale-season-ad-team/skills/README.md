# Skills

| Skill | Use it for |
|---|---|
| `sale-season-ad-team` | Six agents that prepare a big sale period's paid ads from what someone already paid to scale last season: find the ads that ran longest, read the page behind each, keep the angle and drop the ad, rebuild it for your products and offer, launch it cleanly, and read results with a three-day rule before scaling |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r sale-season-ad-team/skills/* .claude/skills/      # this project only
# or
cp -r sale-season-ad-team/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
