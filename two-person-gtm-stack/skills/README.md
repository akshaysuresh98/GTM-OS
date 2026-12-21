# Skills

| Skill | Use it for |
|---|---|
| `two-person-gtm-stack` | How a two-person outbound team does the work of ten: a GTM engineer who runs signals, enrichment, scoring and sequences, and a content engineer who runs the content calendar, with each feeding the other (content warms accounts; repeat engagers go back to outbound as warm signals). Six routines: daily signal checks, account enrichment (champion, budget owner, checked emails), fit-times-intent scoring, a five-step sequence logged every Friday, a monthly content calendar and the warm hand-off |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r two-person-gtm-stack/skills/* .claude/skills/      # this project only
# or
cp -r two-person-gtm-stack/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
