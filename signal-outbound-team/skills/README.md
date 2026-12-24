# Skills

| Skill | Use it for |
|---|---|
| `signal-outbound-team` | Seven agents for outbound that only writes when there is a buying signal: a signal finder, a competitor watcher that lists people engaging with competitors' posts, a qualifier with an 8-question fit score and tiers, a researcher who needs one true detail per lead, a first message that asks one question about their process, a follow-up 24 hours later and a reply handler |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r signal-outbound-team/skills/* .claude/skills/      # this project only
# or
cp -r signal-outbound-team/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The skill carries its own checks and sample files, so this one folder is all you need.
