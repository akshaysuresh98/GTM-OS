# Agent Teams

A team of AI agents that one company shares, working on a schedule with the same gates a person would have: a named owner, a named approver for anything that writes, sends or spends, a spending cap, output that waits for review, a record of every run, and a morning report that catches what went wrong.

**pick a team shape → write the job list → lint it → ten records by hand → schedule → log every run → read the report each morning**

- **Nine team shapes.** Chief of staff, outbound signal, LinkedIn content, inbox and replies, account-based, sales assistant and pipeline, paid social, creators, and a two-person team. Each is a chain of roles with its trigger, hand-off and approval point.
- **A job list that can't skip a gate.** `schedule_check.py lint` refuses a job with no named owner, a job that writes, sends or spends with no approver or with output that skips review, a paid job with no cap, and hand-offs that point nowhere, loop, or run more often than the job that feeds them.
- **A run log without contents.** Each run adds one line: time, job, exit code, blocked or not, cost. Never the job's output or anyone's data.
- **A morning report.** Runs, failures and blocks per job, plus MISSED (a scheduled job that didn't run in its window), OVER BUDGET (a run that cost more than its cap), HAND-OFF (a job that ran on a day the job feeding it failed) and STOP (a job whose last two runs both failed, so a person looks before it runs again).

> Please read the [Disclaimer](#disclaimer) before using this with real data.

## Try it in two minutes

Python 3, standard library only, no network access.

```bash
bash agent-teams/examples/run-example.sh
```

It lints a job list with five problems, lints the fixed list, logs a made-up week of runs and prints the morning report, which flags a failed competitor watch, the brain refresh that ran on its output, and a paid run over its cap.

## Use it for your team

```bash
S=agent-teams/skills/agent-teams/scripts
cp agent-teams/skills/agent-teams/templates/proactive-jobs.csv jobs.csv     # edit owners, approvers, caps
python3 $S/schedule_check.py lint --jobs jobs.csv
python3 $S/schedule_check.py log --log runs.jsonl --job "Reply desk check" --exit 0      # after each run
python3 $S/schedule_check.py report --log runs.jsonl --jobs jobs.csv                     # each morning
```

Every role reads one shared [company-brain](../company-brain/). The shapes point to the modules that do each job: [signal-engine](../signal-engine/), [linkedin-outbound](../linkedin-outbound/), [deal-desk](../deal-desk/), [growth-plays](../growth-plays/) and [campaign-dashboard](../campaign-dashboard/).

Or install the skill and ask your agent: *"Set up a reply desk team for us."* See [skills/README.md](skills/README.md).

## Automations

See [automations/README.md](automations/README.md) for running the log and report from cron, GitHub Actions or any scheduler.

## Disclaimer

Provided as is under GPL-3.0, with no warranty. All example names and data are made up. The scripts check and report; they schedule, send and spend nothing. AI output can be wrong, so keep the human review steps. Not affiliated with or endorsed by any tool vendor.
