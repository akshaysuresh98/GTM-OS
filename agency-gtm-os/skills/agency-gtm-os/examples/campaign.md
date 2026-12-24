# A finished campaign folder, in one page (made up)

**Client:** Tallowmere, software that finds contract notice dates. **Campaign:** Plants that signed their own contracts.
**Approved:** copy, list rules and up to 300 credits by Sam on 2027-01-05. Final list and launch by Sam on 2027-01-07.

## Brief
- **Who:** finance and procurement heads at food and manufacturing groups with 5 to 60 sites, in the US, UK and Ireland.
- **First fact:** many sites, each signing with its own suppliers. **Pulling the other way:** one small team at head office. **What turns it up:** a site bought or opened this year.
- **The number that matters:** sites. Under 5, one person remembers. Over 60, there is a system.
- **Kind of message:** shared pain. We can't see their contracts, so we don't pretend to have found something.

## List rules, and the sentence that needs each
| Rule | Needed by |
|---|---|
| a site bought or opened in the last 12 months, with a link | "Pellworth took on two bakeries in Ohio this year." |
| 5 or more sites | "each with its own notice date" |
| head of procurement, contracts or finance | "Do you already have the bakeries' contracts on one list?" |
| left out: customers, open deals, staffing, public sector | `never-contact.csv` and the scoring model |

## Emails
Day 0 is `email-1.txt` and day 4 is `email-2.txt`. Both pass the draft gate and say who is writing and how to say no.

## The list
14 rows in, one repeat. 13 companies scored: 3 in T1, 4 in T2. 11 contact rows became 9 people, 8 of them at T1 and T2 companies. After the last check, 3 were ready. The other five were left out: two on the never-contact list, one catch-all address, one guessed address, one over the cap of two per company.

## What we learned after two weeks (from `numbers-week-2.csv`)
| Campaign | Contacted | Replied | Positive | Call |
|---|---|---|---|---|
| Plants that signed their own contracts | 320 | 9.7% | 5.3% | scale, one step at a time |
| Renewals nobody saw coming | 540 | 2.2% | 0.6% | stop. Nothing dated in the first line |
| New CFO in the first 90 days | 240 | 2.1% | 1.7% | paused: 4.6% bounced, one source of addresses was bad |

**Lesson, logged as observed:** a site bought this year, named in the first line, got 31 replies from 320 people. **Next:** the same angle for sites that were opened, not bought.
