# Skills

| Skill | Use it for |
|---|---|
| `team-memory-onboarding` | Set up a shared team memory in four messages: share the website so it learns the business, check and correct the five things it learned (offer, ICP, competitors, positioning, voice), ask for buyers, then get the outreach for approval; once the lists look right, a morning routine posts the day's buyers on its own |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r team-memory-onboarding/skills/* .claude/skills/      # this project only
# or
cp -r team-memory-onboarding/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
