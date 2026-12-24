# Skills

| Skill | Use it for |
|---|---|
| `agency-gtm-os` | Outbound for one or several clients from start to finish: a workspace with a folder per client, scored company lists, merged and checked contacts, emails from a real tension, files ready for a sending tool, weekly numbers and a record of what worked |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r agency-gtm-os/skills/* .claude/skills/      # this project only
# or
cp -r agency-gtm-os/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The skill carries its own scripts, playbooks, templates and sample files, so this one folder is all you need. Keep `LICENSE-MIT.txt` in it.
