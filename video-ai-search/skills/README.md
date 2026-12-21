# Skills

| Skill | Use it for |
|---|---|
| `video-ai-search` | Get cited by AI assistants through video in seven steps: list the questions buyers ask assistants (prompts to win, not keywords), make one full-length video per question, give the answer and the product name aloud in the first minute, correct the captions by hand, name chapters after the questions and restate the answer in the description, appear on other channels however small, and ask the same questions every week to see who gets cited |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r video-ai-search/skills/* .claude/skills/      # this project only
# or
cp -r video-ai-search/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
