# Skills

| Skill | Use it for |
|---|---|
| `linkedin-content-team` | Six agents for weekly LinkedIn posting: an idea finder that starts from posts far above their author's usual, an opening-line writer (ten written, three kept), a post writer that rotates formats in the author's voice, a giveaway builder, a visual designer and an inbox agent that answers every comment but sends the booking link only to people who fit |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r linkedin-content-team/skills/* .claude/skills/      # this project only
# or
cp -r linkedin-content-team/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
