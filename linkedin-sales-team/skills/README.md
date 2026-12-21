# Skills

| Skill | Use it for |
|---|---|
| `linkedin-sales-team` | Five agents that work one shared lead table on LinkedIn: one picks people with a fresh reason to talk, one researches and scores them, one drafts a first question about how they work, one writes up to two follow-ups with a new angle each time, and one answers replies, checks fit and offers a call. Each lead has one status and one owning agent at a time; a person approves every message |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r linkedin-sales-team/skills/* .claude/skills/      # this project only
# or
cp -r linkedin-sales-team/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
