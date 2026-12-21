# Skills

| Skill | Use it for |
|---|---|
| `product-visuals-brain` | The reference an image model gets before any prompt for a product worn or used: the brand and product details, a short list of poses, camera positions and lighting set-ups that suit the brand, long-running category ads broken down shot by shot, a prompt template and the checks every image passes before use. A prompt writer and an image checker read it |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r product-visuals-brain/skills/* .claude/skills/      # this project only
# or
cp -r product-visuals-brain/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
