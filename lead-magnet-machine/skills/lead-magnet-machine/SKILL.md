---
name: lead-magnet-machine
description: "An inbound LinkedIn system in six steps: learn the business once (who buys, how you're positioned, who you compete with, why deals were won or lost), watch what buyers already engage with, turn standout posts into reusable building blocks (an insight or a timely topic, each with its evidence), write the post and the giveaway from one building block, brief a visual that shows the giveaway's depth with the trigger word on it, then tier every commenter and send the resource, replies, meeting prep and follow-ups. Use when a team wants a steady flow of inbound leads from LinkedIn giveaways."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Lead magnet machine

Posts that bring leads are built, not improvised: from what buyers already read, from a real insight or a timely topic with its evidence, and from a giveaway worth asking for. Commenters are tiered before anyone gets a message.

## Start by asking
1. Who is the ICP, and who are the competitors?
2. Which accounts do your buyers follow?
3. What can you give away (templates, playbooks, data)?
4. Who approves posts and DMs?

## The team
| Role | Runs | Hands to |
|---|---|---|
| Business model | once, then quarterly | scanner |
| Scanner | weekly | content analyst |
| Content analyst | weekly | writer |
| Writer and visual | per post | a person to approve |
| Commenter desk | after each post | a person to approve |

## Role rules
### Business model
- ICP, positioning and competitors from the site and the CRM, corrected by a person.

### Scanner
- Posts far above their author's usual comment count, on your topics, read by people like your buyers.

### Content analyst
- Each standout post becomes a building block: the insight or timely topic, its evidence, and the shape that made it work.

### Writer and visual
- One building block per post; the giveaway is built first; the visual shows its depth and carries the trigger word.

### Commenter desk
- Tiers each commenter by role and company; tier one and two get the resource and one question; meeting prep and follow-ups for those who reply.

## Checks
```bash
python3 growth-plays/skills/growth-plays/scripts/content_numbers.py outliers --items posts.csv
python3 signal-engine/skills/signal-engine/scripts/draft_gate.py check dm.txt --type linkedin --proof proof.md
python3 signal-engine/skills/signal-engine/scripts/slop_check.py post.txt
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Reuse another author's personal numbers or story.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
