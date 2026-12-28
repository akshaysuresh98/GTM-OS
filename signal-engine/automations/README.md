# Automations

Four scheduled runs do everything up to the human step. Run them in the approver's time zone, and set the morning run so drafts are ready before they start work.

| When | Run | Prompt or script | Who acts |
|---|---|---|---|
| Weekdays 07:00 | Find, research, write, clean, score | `daily.sh` (screen and gate) + `prompts/morning.md` | The approver reviews the board (about 20 minutes for 5 accounts) |
| Weekdays 08:30 | Follow-ups | `prompts/follow-ups.md` | The approver sends mailbox drafts and LinkedIn messages |
| Mondays 09:00 | 3 LinkedIn post drafts from sales calls | `prompts/posts.md` | The approver edits and posts |
| Wednesdays 10:00 | AI answer check | `prompts/answer-check.md` + `weekly-answers.sh` | You act on flagged questions |

**Never automated here:** sending email, sending or accepting anything on LinkedIn, posting, commenting, writing to the CRM without approval, and using an AI assistant's app automatically where its terms don't allow it.

## Set up
1. Keep your data in a **private** repo or folder: `data/candidates.csv` (columns in `../skills/signal-engine/scripts/signal_queue.py`), `data/accounts.csv`, `data/exclusions.csv`, `data/contacted.csv`, and the context files. The run stops without `exclusions.csv`, or when a file named in the config isn't there. If nobody is excluded yet, put in one line with who says so: `none,THEIR NAME,DATE`.
2. `cp signal-engine/automations/config.env.example signal-engine/automations/config.env` and edit it.
3. Try it once by hand: `bash signal-engine/automations/daily.sh`. It posts nothing unless `NOTIFY_SEND=1`.
4. Optional: set `AGENT` to a headless agent command that reads a prompt on stdin (for example `claude -p`), with tools limited to reading the web and context files and writing the run folder. Without it, run the prompt in a chat. The agent only drafts once a person has answered the skill's opening questions (the `ANSWERS` file); until then the run screens accounts and says which questions are open.
5. Schedule it with what you already have: cron, GitHub Actions, n8n, Make, Zapier or a scheduled agent task. Scheduled tasks in desktop agent apps usually run only while the computer is awake and the app is open.

## Guardrails for the agent runs
- Mailbox access limited to creating drafts and reading; no send permission.
- A page cap per run (25), a daily spend limit on the agent, and a kill-switch file the runs check before starting.
- Keep every run log. Once a week, read them with the board: rows stuck in a status, dead signal links, drafts that keep getting `CHECK:`, runs that stopped early.
