# Skills

| Skill | Use it for |
|---|---|
| `lead-magnet-machine` | An inbound LinkedIn system in six steps: learn the business once (who buys, how you're positioned, who you compete with, why deals were won or lost), watch what buyers already engage with, turn standout posts into reusable building blocks (an insight or a timely topic, each with its evidence), write the post and the giveaway from one building block, brief a visual that shows the giveaway's depth with the trigger word on it, then tier every commenter and send the resource, replies, meeting prep and follow-ups |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r lead-magnet-machine/skills/* .claude/skills/      # this project only
# or
cp -r lead-magnet-machine/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
