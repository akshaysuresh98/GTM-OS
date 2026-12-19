# LinkedIn Skills

| Skill | Use it for |
|---|---|
| `linkedin-outbound` | Account-first prospecting, capped daily queue, connection notes, follow-ups, linter and weekly stats |
| `linkedin-sdr-team` | End-to-end LinkedIn SDR orchestration |
| `linkedin-sdr-onboard` | Offer, ICP, personas, proof, exclusions and approval rules |
| `linkedin-voice-calibration` | Sender-approved voice profile and draft calibration |
| `linkedin-lead-filter` | Lead hygiene, ICP/persona qualification, 31-type signal research and scoring |
| `linkedin-draft-outreach` | Evidence-led personalised drafts and pre-send lint |
| `linkedin-sdr-reply-handler` | Reply classification, opt-out handling and response drafts |
| `linkedin-campaign-retro` | Funnel analysis, bottleneck diagnosis and controlled experiments |

## Install (Claude Code)

From the GTM-OS repo root:

```bash
mkdir -p .claude/skills
cp -r linkedin-outbound/skills/* .claude/skills/      # this project only
# or
cp -r linkedin-outbound/skills/* ~/.claude/skills/    # every project
```

Then ask: *"Run the LinkedIn SDR Team for our offer and ICP. Start with onboarding and do not send anything."* You can also invoke each specialist independently. Any agent that supports Agent Skills-compatible `SKILL.md` folders can use these skills.

## Signal scoring

Prepare a CSV using `linkedin-sdr-team/templates/signal-evidence.csv`, then run:

```bash
python3 linkedin-outbound/skills/linkedin-sdr-team/scripts/signal_score.py signal-evidence.csv --out scored-signals.csv
```

The scorer requires a source URL, ISO event date and high/medium evidence confidence. It applies freshness decay, keeps the strongest distinct signal per type and outputs an auditable score. See `references/buying-signals.md`.

Run the regression tests with:

```bash
python3 -m unittest linkedin-outbound/skills/linkedin-sdr-team/scripts/test_signal_score.py -v
```

## Operating boundary

These skills can research, score, draft, lint, triage and analyse. A person reviews and sends all LinkedIn activity manually. No scraping, automated profile visits, connection requests or messages. CRM writes and live automations require separate explicit approval.
