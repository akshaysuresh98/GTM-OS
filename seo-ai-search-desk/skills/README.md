# Skills

| Skill | Use it for |
|---|---|
| `seo-ai-search-desk` | Search and AI-search work in five steps: audit (technical issues ranked by clicks at stake, AI crawler access), keywords (clusters by shared results, gaps competitors prove), content (briefs, decay refreshes, titles and descriptions, internal links, structured data, pages from a pattern), AI search (question lists, answer-first sections, video answers, citation and mention gaps) and the monthly read over two equal windows |

## Install (Claude Code)

From the repo root:

```bash
mkdir -p .claude/skills && cp -r seo-ai-search-desk/skills/* .claude/skills/      # this project only
# or
cp -r seo-ai-search-desk/skills/* ~/.claude/skills/                                 # every project
```

Other agents that read `SKILL.md` folders can load the same folder. The checks it runs live in [growth-plays](../../growth-plays/), [agent-teams](../../agent-teams/), [signal-engine](../../signal-engine/) and [deal-desk](../../deal-desk/), so install those too.
