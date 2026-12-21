# Skills

| Skill | Use it for |
|---|---|
| `creator-program-method` | How a consumer brand turns creators into its main growth channel, as a method rather than one brand's story: an in-house team that sources and manages creators, scouting outside your own feed, paying creators against half your paid reach cost, briefing the outcome instead of a script, judging the program on total growth rather than last-click credit, and running a shop affiliate program with a listing worth promoting and a bar creators clear before a sample |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r creator-program-method/skills/* .claude/skills/      # this project only
# or
cp -r creator-program-method/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
