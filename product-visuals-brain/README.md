# Product visuals brain

Weak AI product images usually come from a vague prompt that leaves pose, angle and light to chance. This brain decides them up front and checks the result against the real product before anything is published.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| Prompt writer | per request | the image tool, then the image checker |
| Image checker | per image | a person to approve |

Each role's rules, what it never does and where a person decides are in [skills/product-visuals-brain/SKILL.md](skills/product-visuals-brain/SKILL.md).

## Try it

```bash
bash product-visuals-brain/examples/run-example.sh
```

It checks the team's starting job list (`skills/product-visuals-brain/templates/jobs.csv`): a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review.

## Use it

1. Fill `skills/product-visuals-brain/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the GTM-OS root:

```bash
python3 company-brain/skills/company-brain/scripts/brain_scaffold.py make --kind product-visuals --out ./visuals-brain
python3 company-brain/skills/company-brain/scripts/brain_scaffold.py check --kind product-visuals --dir ./visuals-brain
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
