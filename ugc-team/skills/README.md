# Skills

| Skill | Use it for |
|---|---|
| `ugc-team` | Seven agents for a user-generated video program: find formats that already work through outliers from small accounts, break winners down shot by shot, mine hooks from real words, write one-format briefs, shortlist small creators, plan clean tests with warm-ups, and call cut, keep or scale on your own history |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r ugc-team/skills/* .claude/skills/      # this project only
# or
cp -r ugc-team/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
