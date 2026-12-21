# Signal Engine: LinkedIn leads and AI answer citations

A daily, draft-only GTM team of eight agent roles. It finds accounts with a fresh buying signal, researches them, writes a first email and a LinkedIn message, cleans and scores each draft, turns sales calls into LinkedIn posts, checks which companies AI assistants name for your buyers' questions, and drafts every follow-up. A person approves and sends everything.

**find → screen → research → write → clean → score → a person approves → mailbox drafts → follow-ups**, plus weekly posts and an AI answer check.

- **Signals with sources.** Funding in the last 60 days, a new leader in the last 90, a live job ad in your category. Every signal has a date and a link that was opened.
- **A screen before any work.** One row per company, no customers, open deals, competitors, partners or anyone reached in the past 90 days, 5 accounts a day, and 15% held back so you can prove the play works.
- **A scored gate for every draft.** 100 points: trigger 20, fit 20, voice 15, ask 15 and proof 10 judged; length 10 and clean 10 measured. 80 to pass, at most 2 rewrites, then a person looks.
- **Being named by AI assistants.** Each week, your 10 buyer questions in 3 fresh chats per assistant. A question is flagged when a competitor is named in at least 2 runs and in more runs than you. Each flag becomes an answer page or post, a profile update on a site the answers cite, or a correction.
- **Follow-ups that respect people.** At most 2, 3 working days apart, under 60 words. An opt-out stops every channel the same day.
- **Nothing sends itself.** Emails become mailbox drafts. LinkedIn messages, connection requests and posts are sent by a person.

> Please read the [Disclaimer](#disclaimer) before using this with real people.

## Try it in two minutes

Python 3, standard library only, no network access.

```bash
bash signal-engine/examples/run-example.sh
```

The draft gate blocks unfilled fields in any common form (`{{first_name}}`, `{first_name}`, `<first_name>`, `%FIRSTNAME%`) and any figure, such as "3 days instead of 10", that isn't in your proof file. Without `--proof` it lists the figures it couldn't check.

It screens 13 made-up accounts (showing every drop and why), checks a good and a weak draft, scores a draft three ways, compares the gate with a person's scores, and builds an AI answer share report.

## Use it for your team

1. Fill the four files in `skills/signal-engine/templates/context/` (or point them at the [company-brain](../company-brain/) module).
2. Build the three tables in `skills/signal-engine/references/board-setup.md`.
3. Turn the eight roles in `skills/signal-engine/references/agents.md` into skills or prompts for your agent app, with `references/house-rules.md` read first.
4. Run the tools:

```bash
S=signal-engine/skills/signal-engine/scripts
python3 $S/signal_queue.py screen candidates.csv --worked accounts.csv --exclusions exclusions.csv --contacted contacted.csv --out today.csv
python3 $S/draft_gate.py check draft.txt --type first-email --proof proof.md          # exits 2 on a blocking issue
python3 $S/draft_gate.py score draft.txt --type first-email --proof proof.md --judge '{"trigger":18,"fit":16,"voice":12,"ask":14,"proof":9}'
python3 $S/slop_check.py draft.txt                                                    # stock phrases, filler and machine-writing tells (unnamed experts, trailing "-ing" clauses, curly quotes)
python3 $S/answer_share.py template questions.txt --runs 3 --engines chatgpt,perplexity --out runs.csv
python3 $S/answer_share.py report runs.csv --us "Your Co" --competitors "A,B" --previous last-week.csv
```

Or install the skill and ask your agent: *"Set up the signal engine for our tier 1 accounts"* or *"Check which companies AI assistants name for our buyers' questions."* See [skills/README.md](skills/README.md).

## Automations

A weekday morning run (screen, research, write, clean, score), a follow-up run, Monday post drafts and a Wednesday AI answer check, each with its prompt. Every send, post and CRM write stays with a person. See [automations/README.md](automations/README.md).

## Measuring it

Put the play_id on every row. After 8 weeks, compare meetings booked per 100 accounts against the holdout, and decide to scale, change or stop using kill criteria you wrote before the first run.

## Credits

The daily flow, the eight roles, the signal windows, the length limits, the 100-point rubric and the AI answer check follow Will Leatherman's public guide [The Claude GTM Engine](https://impartial-money-fa9.notion.site/The-Claude-GTM-Engine-4319112c6a1f80b5b7b0fb12719a55b7). This module describes that method in its own words and adds the screen, the holdout, the measured draft gate, multi-assistant answer share, citation tasks and stricter follow-up rules. Read the original for the full guide.

## Disclaimer

Provided as is under GPL-3.0, with no warranty. All example people and companies are made up. You are responsible for email and data-protection law where your prospects live (for example CAN-SPAM, GDPR, PECR and CASL), for LinkedIn's User Agreement (this module automates nothing on LinkedIn), and for each AI assistant's terms before any automated use. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by Anthropic, LinkedIn, OpenAI, Notion or any other vendor, or by the author of the guide credited above.
