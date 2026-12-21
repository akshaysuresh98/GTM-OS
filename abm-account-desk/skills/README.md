# Skills

| Skill | Use it for |
|---|---|
| `abm-account-desk` | Account-based work in seven steps run by agents and one person: find the ICP from won deals and write tier rules, build and qualify one merged account list, pick the accounts with a live reason this week, write the account brief (buying group, earnings calls, leaders' posts), send one reviewed page with a value calculator in two touches, watch opens and forwards and score account heat, and turn each call into a follow-up, a business case and a proposal |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r abm-account-desk/skills/* .claude/skills/      # this project only
# or
cp -r abm-account-desk/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
