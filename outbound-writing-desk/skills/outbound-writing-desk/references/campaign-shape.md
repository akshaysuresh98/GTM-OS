# The shape, before the words

Good copy in a bad order still fails: a second email the next morning, a LinkedIn message to someone who never accepted, a call list nobody has hours for. Settle the shape first, check it, then write.

## Settle these in order
1. **Who, and how many.** Over 200 people is more than one campaign. Split by event, sector or size.
2. **How they know you.** Cold, after an event, or they reacted to something of yours.
3. **Which channels you can really use.** Someone has to answer replies on each one, and the reader's country has to allow it (`references/compliance-and-safety.md`).
4. **Steps.** Each has one purpose you can name. Two steps with the same purpose are one step.
5. **Waits, and what stops it.** Any answer on any channel stops everything.

## Shapes to start from
| You have | Day by day |
|---|---|
| email only | 0, 3 and 8: the three emails in `references/sequences-calls-asks.md` |
| email and LinkedIn | 0 invite with no pitch · 2 email · 5 message, if they accepted · 9 last email |
| 50 people or fewer, worth real hours | 0 email · 3 call, and an email the same day if nobody picks up · 7 invite · 12 last email |
| people who reacted to you | 0 answer on the channel they used · 4 one follow-up · then stop |
| people you're connected to already | 0 message · 5 one follow-up · then stop |

The invite goes first so that the email comes from a name they've seen. Calls come after a first touch and only for a list short enough to prepare each one.

## Waits
| Between | Leave |
|---|---|
| an invite and the first email | 1 to 2 days |
| two emails | at least 3 days |
| an accepted invite and your message | 1 to 3 days |
| an unanswered call and an email | the same day |
| the first step and the last | 21 days at most |

## When something happens on the way
| If | Then |
|---|---|
| any reply | stop everything, and the Reply handler takes over |
| the invite isn't accepted in 7 days | carry on by email; don't withdraw it and ask again |
| out of office | wait until a day after they're back |
| "not now" | stop, and write on the date they named |
| "wrong person" | thank them, ask who, and start that person at step one |
| the email bounces | stop; never try a guessed address |

## Check it
Put the plan in a sheet with `step, day, channel, action, only_if, purpose` (`examples/campaign-plan.csv` is one) and run:

`python3 scripts/campaign_shape.py check examples/campaign-plan.csv --people 140`

These are starting rules and not laws. With five or more past campaigns, rate them with `scripts/own_history.py`; where your own results disagree with a rule here, follow your results and write down why.
