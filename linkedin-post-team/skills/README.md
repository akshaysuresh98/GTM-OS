# Skills

| Skill | Use it for |
|---|---|
| `linkedin-post-team` | Seven agents that write LinkedIn posts the way a newsroom would: a researcher that finds posts far above their author's usual, a breakdown agent that labels every line of a winner, an opening writer with named frameworks, a ghostwriter in the author's voice, an editor with an AI-tells checklist, a designer and an analyst that ranks posts by booked calls, with a swipe file, opening bank and post tracker |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r linkedin-post-team/skills/* .claude/skills/      # this project only
# or
cp -r linkedin-post-team/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
