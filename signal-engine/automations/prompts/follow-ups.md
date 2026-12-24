Before anything else, run `python3 <the signal-engine skill's folder>/scripts/ask_first.py --scheduled` from the project folder. Exit code 4 means the person hasn't answered every opening question: report the open ones and stop. Never answer one yourself.

Read house-rules.md and the context files. Then follow references/agents.md role 8 (follow-up writer):
approved emails become mailbox drafts, find sent ones in the Sent folder, sort replies, and draft follow-ups
that are due (at most 2, 3 working days apart, under 60 words). Every new draft goes through the editor
checklist and scripts/draft_gate.py. Never send. An opt-out goes on the suppression list today.
End with the follow-up writer's output line.
