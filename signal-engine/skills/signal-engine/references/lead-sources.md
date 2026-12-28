# Where companies like your customers are already listed

Everyone filters the same databases by size and sector, so everyone writes to the same companies. A register, a member list or an awards page often says something a database can't: they hold this permit, they won that contract, they opened a site. Find three to five of those once a quarter and feed them to the Finder.

## Eight kinds of list
| Kind | Where to look | Being on it tells you | Watch for |
|---|---|---|---|
| register | regulators, licence and permit rolls, certification bodies | they do the regulated thing, today | shell companies and lapsed entries |
| members | trade associations, chambers, standards groups | they see themselves as part of that trade | suppliers who join to sell to members |
| awards | fastest-growing lists, industry prizes, best places to work | something went well, and they want it known | paid-for awards that anyone wins |
| events | exhibitors, speakers and sponsors the organiser publishes | they spend money on this subject this year | last year's page with this year's date |
| marketplace | app stores, integration and partner pages | which systems they run | listings nobody has touched since launch |
| money | grants given, public contracts won, funding news, company filings | a budget, and often what it's for | news that is older than the page |
| open-data | tenders, planning applications, inspections, import records | a project with a date | names that need matching to a website |
| content | trade podcast guests, magazine authors, customer stories of a neighbouring tool | they have the problem and talk about it | agencies speaking for clients |

## How to find yours
1. **Start from five good customers.** Search each name with words like register, member, exhibitor and award. Where three of the five turn up, so will others like them.
2. **Write down ten candidates from at least four kinds.** Don't judge yet.
3. **Open twenty companies on each,** spread over the whole list and not the first twenty. Count how many fit your ICP. That is the fit rate. A guess isn't one.
4. **Find the date it was last updated,** on the page itself. No date: write nothing, and it stays on "check first".
5. **Read its terms.** Public doesn't mean free to copy. In the UK and the EU a list can be protected as a database, so taking most of it may need permission even when anyone can read it. When the terms are silent, ask the owner or a person on your side who knows.
6. **Run the check:** `python3 scripts/lead_sources.py rate sources.csv`. It keeps what is fresh (updated within a year), fits (half or more) and allowed, and names what you still have to find out.
7. **Keep three to five, of different kinds.** Two lists of the same kind miss the same companies.
8. **Try 25 companies from each** before you copy more, through `signal_queue.py screen` like any other candidate.

The file has one row per source: `source, link, kind, shows, last_updated, looked_at, fit, access, may_use`. Leave blank what nobody has checked.

## Rules
- Take companies, not people. The Researcher finds the one right person later, from a source you may use.
- Being listed is a reason to look at a company. It isn't yet a reason to write: that takes a dated signal or a problem you know the role has.
- Copy by hand or through an export the site offers. A sign-in, a CAPTCHA or a "no automated access" line ends it. LinkedIn is never one of these sources.
- Write the source and the date beside every company, so you can say where you found them when they ask.
