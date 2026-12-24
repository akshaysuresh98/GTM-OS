# Find companies (Apollo as the example)

Start from the list rules, not from the tool. Any company database or a hand-made sheet works: the later steps only need a name and a website.

## By hand, in the app
1. Industry, size and country first.
2. Look at the count. 500 to 2,000 companies suits one campaign. Under 500, loosen one filter. Over 5,000, split it by situation.
3. Add the filter that shows the tension: sites, technology, open jobs, growth, funding date.
4. Open 20 results. If five or more are wrong, fix the filters before exporting anything.
5. Export, then `score_companies.py`.

## Through the API
Checked against [Apollo's docs](https://docs.apollo.io/) in December 2026. Plans and prices change, so check yours.

| Call | Gives | Credits |
|---|---|---|
| `POST /api/v1/mixed_people/api_search` | people, without email or phone | none |
| `POST /api/v1/mixed_companies/search` | companies, up to 100 a page | 1 a page |
| `GET /api/v1/organizations/enrich` | one company in full | 1 |
| `POST /api/v1/people/bulk_match` | up to 10 people with emails | 1 each, 8 more when it returns a mobile number |

- The key goes in the `x-api-key` header, from the environment. Never in a command you save or a chat.
- Both searches stop at 50,000 results (500 pages of 100). Narrow the filters instead of paging on.
- In the company search, `organizations` holds companies new to you. The ones saved in your workspace come back as accounts. Read both, or you lose rows.
- Filters worth knowing: `organization_num_employees_ranges[]` ("51,200"), `organization_locations[]`, `q_organization_keyword_tags[]`, `revenue_range[min]`, `currently_using_any_of_technology_uids[]`, `q_organization_job_titles[]`, `latest_funding_date_range[min]`, and `organization_headcount_growth_past_n_months` together with its range.
- A 429 means wait. Don't run it again in a loop.
- **Ask before each paid step:** "This is 14 pages, 14 credits. Go?" Search first, enrich only the companies that scored.

## Filters that stand in for ones that don't exist
| You want | Try |
|---|---|
| sells to small companies | keywords "small business", "freelancers"; uses Stripe, QuickBooks or Calendly |
| already does outbound | open jobs for SDRs; uses a sending or sequencing tool |
| lives on referrals | 10 to 200 people, no one in sales, growth gone flat |
| many sites | store or plant pages, "locations" in the description, a facilities or regional manager role |
| software for one industry | industry is software, keyword is the industry. The industry filter alone finds the buyers, not the sellers |

## What the data gets wrong
- Industry is what the company chose on its own profile. "IT services" hides everything.
- Revenue of private companies is a guess, worst under $10M. Use headcount for small ones.
- Technology means scripts seen on the website. Tools used inside a company don't show.
- Headcount lags by months in fast-growing companies.
- A job filter shows open jobs. A company that hired last week has gone from it.
