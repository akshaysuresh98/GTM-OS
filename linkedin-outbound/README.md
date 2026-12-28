# LinkedIn Outbound

Account-first LinkedIn prospecting and a complete, modular SDR operating team. All LinkedIn activity is reviewed and sent by a person from their own account.

**onboard → calibrate voice → account/person fit → buying-signal research → score → draft → lint → human sends → reply handling → measure → improve**

- **Account-first targeting.** Select target accounts, then the relevant people within each account.
- **31 buying-signal types.** Research growth, hiring, leadership, product, technology, commercial, public-priority and procurement events. Every signal needs a source and event date.
- **Separate scoring dimensions.** Keep company fit, persona fit, signal strength and evidence confidence distinct.
- **Sender voice calibration.** Build a voice profile from writing examples the sender provides or approves.
- **Evidence-led personalisation.** Every specific personalisation claim points to a source. No source, no claim.
- **A draft linter and handoff.** Catch unsupported claims, pitch-heavy connection notes, links, stock phrases and invented familiarity before review.
- **Human-sent LinkedIn activity.** No scraping, automated profile visits, auto-connect or auto-send.

> Read the [Disclaimer](#disclaimer) before using this with real prospects.

## Quick start

Python 3, standard library only for the queue and signal scoring utilities.

Existing queue example:

```bash
bash linkedin-outbound/examples/run-example.sh
```

## Run the LinkedIn SDR Team

The team is made of an orchestrator and six specialist skills:

| Skill | Responsibility |
|---|---|
| `linkedin-sdr-onboard` | Offer, ICP, personas, proof, exclusions and approval rules |
| `linkedin-voice-calibration` | Sender voice profile and feedback loop |
| `linkedin-lead-filter` | Lead hygiene, ICP/persona fit and prioritisation |
| `linkedin-draft-outreach` | Connection notes, follow-ups and lint |
| `linkedin-sdr-reply-handler` | Reply classification, opt-outs and response drafts |
| `linkedin-campaign-retro` | Funnel diagnosis and experiments |

The orchestrator is `linkedin-sdr-team`. Its `references/buying-signals.md` contains 31 signal types, evidence rules, suggested weights and freshness decay. `references/workflow.md` documents the shared state model and operating loops.

### Score signal evidence

Prepare a CSV using `skills/linkedin-sdr-team/templates/signal-evidence.csv`, then run:

```bash
python3 linkedin-outbound/skills/linkedin-sdr-team/scripts/signal_score.py signal-evidence.csv --out scored-signals.csv
```

The script uses only the Python standard library. It requires a prospect ID, recognised signal type, source URL, ISO event date and high/medium evidence confidence. It scores the three strongest distinct signal types per prospect and applies freshness decay. It does not calculate ICP fit; keep that as a separate dimension.

### Install skills for Claude Code

From the GTM-OS root:

```bash
mkdir -p .claude/skills
cp -r linkedin-outbound/skills/* .claude/skills/      # this project only
# or
cp -r linkedin-outbound/skills/* ~/.claude/skills/    # every project
```

Then ask: *"Run the LinkedIn SDR Team for this offer and ICP. Read the company brain first. Do not send anything."*

## Signal Engine integration

Signal Engine can supply sourced account-level buying signals to this SDR team. The adapter keeps holdout accounts separate, maps only known signal types and leaves evidence confidence blank for analyst review. It does not invent contacts or bypass person-level qualification.

```bash
python signal-engine/skills/signal-engine/scripts/export_linkedin.py runs/YYYY-MM-DD/today.csv --evidence-out campaigns/my-campaign/signal-evidence.csv --holdout-out campaigns/my-campaign/holdout.csv
```

Follow [the integration runbook](skills/linkedin-sdr-team/references/signal-engine-integration.md) before scoring or outreach.

## Existing manual prospecting workflow

For the existing account-first queue, export prospects from Sales Navigator, your CRM or a licensed data provider into the columns in `skills/linkedin-outbound/templates/prospects.csv`.

```bash
L=linkedin-outbound/skills/linkedin-outbound/scripts/li_queue.py
python3 $L queue prospects.csv --never never.csv --tracker tracker.csv --out queue.csv     # stops without the never-contact list
python3 $L lint drafts.csv
python3 $L stats tracker.csv
```

A person reviews, edits and sends each message by hand, then logs the outcome in the tracker. See [skills/README.md](skills/README.md).

When several agents share one lead table (as in [linkedin-sales-team](../linkedin-sales-team/)), check it each morning. It flags a lead with two owners, anyone on the never-contact list who isn't marked "do not contact", a weak score that got past research, more than two follow-ups, an angle used twice and a booking without a fit, and lists who is due a follow-up or should be parked. A reply stops follow-ups. Exit 1 when there are problems:

```bash
python3 linkedin-outbound/skills/linkedin-outbound/scripts/lead_tracker.py check --tracker leads.csv --never never.csv
```

## Automations

The existing `automations/` folder runs work up to the human send step: list preparation, draft/lint, handoff, weekly stats and reply sorting. Any live workflow, integration or CRM write needs separate explicit approval. LinkedIn sending remains manual.

## Disclaimer

Provided as is under GPL-3.0, with no warranty. All example people and companies are made up. LinkedIn's User Agreement and account-specific limits can change; this module does not scrape, auto-visit profiles, auto-connect or auto-send, but you are responsible for complying with current platform rules and data-protection law where prospects live. AI output can be wrong, so keep the human review steps. Not legal advice and not affiliated with LinkedIn or any other vendor.
