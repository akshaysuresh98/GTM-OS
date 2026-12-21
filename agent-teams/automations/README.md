# Automations

The scripts schedule nothing themselves. Wire them into whatever already runs your jobs.

**After every scheduled job**, add one line to the run log. In a shell wrapper:

```bash
your-job-command; code=$?
python3 agent-teams/skills/agent-teams/scripts/schedule_check.py log --log runs.jsonl --job "Reply desk check" --exit $code
```

Pass `--blocked` when a job stopped because it was waiting for approval, and `--cost` when it spent credits or money.

**Each morning**, before the chief of staff brief:

```bash
python3 agent-teams/skills/agent-teams/scripts/schedule_check.py report --log runs.jsonl --jobs jobs.csv
```

Exit 1 means something needs a look. Post the report to your own team channel only; it holds job names, dates and costs, never job output.

**When the job list changes**, run `lint` in CI (for example a GitHub Actions step on pull requests that touch `jobs.csv`) so a job without an owner, approver or cap can't be merged.
