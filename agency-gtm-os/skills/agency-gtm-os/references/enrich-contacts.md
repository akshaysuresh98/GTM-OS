# Find and check email addresses

Order matters more than the provider: clean first, then buy, then check.

1. **Combine and remove repeats** before paying: `list_clean.py combine`. Nobody pays twice for one person.
2. **Keep only people at companies that scored**: `list_clean.py match --tiers T1,T2`.
3. **Take out the never-contact list now**, not at the end. No reason to buy an address you can't use.
4. **Ask providers in turn, cheapest first.** Each runs only where the ones before found nothing.
5. **Check every address found**, with a different company from the one that found it.
6. **Try 50 to 100 rows first.** Then say what the rest will cost, and wait for a yes.

## A waterfall
| Step | What | Runs when |
|---|---|---|
| 1 | the provider that charges you least per find | always |
| 2 | the next one | step 1 is empty |
| 3 to 5 | dearer ones | everything before is empty |
| last | a checking service | an address was found |

Measure your own hit rate per step, on your own market. Quoted rates come from someone else's list. If the first two together find under half, the names or domains are wrong: look at those before adding a third.

In Clay this is one column per provider with "Only run if" the previous one is empty, and a formula that takes the first non-empty value. By hand it is one file per provider: export who is still missing, look those up, combine again.

## What the check means
| Answer | Do |
|---|---|
| valid, verified, deliverable | write to them |
| catch-all, accept-all, risky | the server says yes to everything. Leave out, or send a few apart from the rest and watch the bounces |
| invalid | never |
| unknown, or a guess from a pattern | not good enough. Try another service or leave them out |

`list_clean.py ready` keeps only the first group. `--catch-all` adds the second, and that is a decision for the person who owns the sending domains.

## Keep costs down
- Reuse what you have: an address checked in the last 30 days is still good, company facts for 90.
- Use your own provider keys inside Clay where you can. They cost the provider's price and not Clay's.
- Stop when a step finds under 3% more. The last few people aren't worth the dearest provider.

## Where people's data goes
Only send a contact list to a provider the client has agreed to, with a contract. Never paste one into a stranger's web form or an address you found in a guide. Write in context.md where each list came from. In the EU and UK you may have to tell people that yourself.
