# Skills

| Skill | Use it for |
|---|---|
| `outbound-writing-desk` | The writing side of outbound in one desk: ICP, personas and offer definitions, trigger and pain finding, campaign angles, the shape of a campaign, first messages and follow-ups, three-email sequences written for individual contributors, managers and heads of function, cold call scripts, the closing ask chosen by situation, reply handling, LinkedIn messages, a weekly outbound analysis and an idea stress test before anything is built |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r outbound-writing-desk/skills/* .claude/skills/      # this project only
# or
cp -r outbound-writing-desk/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The skill carries its own checks and sample files, so this one folder is all you need.
