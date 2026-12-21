# Skills

| Skill | Use it for |
|---|---|
| `linkedin-inbox-team` | Seven agents that run a LinkedIn inbox so nobody waits a day: a reply watcher, a sorter that gives each reply one label, a researcher who rereads the thread and profile, an objection handler, a qualifier by tier, a booker that sends one link only to people who fit, and quiet-thread follow-ups, with every reply waiting for a person's yes |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r linkedin-inbox-team/skills/* .claude/skills/      # this project only
# or
cp -r linkedin-inbox-team/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
