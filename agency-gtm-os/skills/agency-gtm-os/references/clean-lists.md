# Clean lists

| When | Why | Command |
|---|---|---|
| before enriching | don't pay twice for a person | `list_clean.py combine` |
| after merging exports | the same person in two tools | `list_clean.py combine` |
| before finding people | the same company under two names | `score_companies.py` merges these |
| before the upload | the last chance to take someone out | `list_clean.py ready` |

## How two rows become one
- **People:** the same LinkedIn profile, then the same email. `www.`, a country prefix, capitals, a last slash and `?locale=` don't make a new person. Two different profiles on a shared address such as info@ stay two people.
- **Companies:** the same website, then the same company page. A name counts only when there is nothing else, because two companies can share one.
- A blank is filled from the other row. A checked email replaces an unchecked one and brings its own status. The one it replaced stays under "Other emails", so an opt-out from that address still counts.
- Rows with nothing to compare stay in, and the script says how many. Look at them by eye.

## Before scoring
Take out what isn't a company: test rows, "self-employed", franchise branches that belong to one owner. Look at the largest and the smallest numbers: a five-person firm with $2 billion is a typing error somewhere.

## The last check
`ready` needs three things: the never-contact list, the cap per company, and the fields the email uses.

```
python3 scripts/list_clean.py ready matched.csv --never-contact never-contact.csv --cap 3 --needs first_name,company_name,"AI - Signal" --out ready.csv --dropped dropped.csv
```

- The never-contact list takes emails, whole domains and LinkedIn URLs, in any column. A row with only a name stops the run, because it would protect nobody.
- Put customers, open deals, partners and competitors on it too, not only opt-outs.
- Read `dropped.csv`. A big group there says what to fix upstream.
- Then a person reads 20 rows of `ready.csv` against the real companies.
