# Skills

| Skill | Use it for |
|---|---|
| `abm-brain` | A shared memory for account-based work across the whole target list: won and lost deals with reasons, each account's buying group and signals, every page sent and who viewed or passed it on, open questions from calls, positioning with sourced numbers, and a record of which signals led to meetings. Three agents read it to pick this week's accounts, write briefs and draft pages for a person to review |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r abm-brain/skills/* .claude/skills/      # this project only
# or
cp -r abm-brain/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
