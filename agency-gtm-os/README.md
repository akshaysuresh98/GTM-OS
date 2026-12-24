# Agency GTM OS: outbound for one or many clients, in one workspace

A folder for each client, ten steps from the first call to what you learned, fifteen short playbooks, and scripts that score, merge, check, record and read results. It prepares everything. A person approves what costs money, uploads, launches and replies. It is an adapted version of Frontal's GTM OS: see [Credits](#credits).

**context → angles → copy → list rules → companies → scores → people → checked emails → a person launches → numbers → lessons**

- **Copy before the list.** Write the email first, then build the list that makes it true. Everything before the list is free.
- **One folder per client.** What they sell, who buys, what may be claimed, who approves. Client work and keys stay out of git from the first minute.
- **Scores you can explain.** Your own model in a small file. Every company shows where its points came from, and one with too little data is set aside for a person.
- **A last check before upload.** Never-contact list, unverified and catch-all addresses, missing fields, repeats and a cap per company, each with the reason someone was dropped.
- **Shown first, then written.** Every command that changes the records prints the change and a code. It writes only when run again with that code, and the code fits only that change.
- **Records where you want them.** A file on your computer, or your own Supabase project with every table closed to the public key.
- **Numbers and memory.** Read-only results from Instantly, Lemlist and Smartlead, or an export from any tool. Lessons need counts behind them before they are called proven.

> Please read the [Disclaimer](#disclaimer) before using this with real people.

## Try it in two minutes

Python 3.9 or later, standard library only, no network access.

```bash
bash agency-gtm-os/examples/run-example.sh
```

It takes one made-up client from a raw company list to a checked contact file, two emails, two weeks of campaign numbers and a logged lesson, in a temporary folder.

## Use it

1. Install the skill: [skills/README.md](skills/README.md).
2. In the folder you want to work in, ask your agent: *"Set up the agency GTM OS here for our first client."* It asks six questions first and waits.
3. Fill the client's `context.md` together. Then: *"Build a campaign for them."*

Or run the scripts yourself:

```bash
S=agency-gtm-os/skills/agency-gtm-os/scripts
python3 $S/workspace.py start my-desk && python3 $S/workspace.py client my-desk "Client name"
python3 $S/score_companies.py companies.csv --model scoring-model.json --out scored.csv
python3 $S/list_clean.py combine apollo.csv clay.csv --out people.csv
python3 $S/list_clean.py match people.csv --companies scored.csv --tiers T1,T2 --out matched.csv
python3 $S/list_clean.py ready matched.csv --never-contact never-contact.csv --cap 3 --out ready.csv
python3 $S/gtm_load.py companies scored.csv --client "Client name" --list "January"        # shows it; writes with --yes CODE
python3 $S/campaign_numbers.py pull --client client-name --platform instantly              # read only
python3 $S/campaign_numbers.py trend --client client-name
```

## Which module when

| You want | Use |
|---|---|
| to run outbound for several companies, with lists, records and results in one place | this one |
| emails, call scripts or replies written well, and nothing else | [outbound-writing-desk](../outbound-writing-desk/) |
| a daily run for one company that finds fresh signals and drafts a scored first email | [signal-engine](../signal-engine/) |
| named agent roles from ICP to booked call | [icp-to-call-team](../icp-to-call-team/) or [full-funnel-sales-team](../full-funnel-sales-team/) |
| to know whether live plays beat a holdout | [campaign-dashboard](../campaign-dashboard/) |
| to raise money, with Clay, Sheets and Make | [investor-outreach](../investor-outreach/) |

They work together: signal-engine can feed the list, outbound-writing-desk can write the copy, and campaign-dashboard can judge the plays.

## What it leaves to people

Nothing here sends an email, adds a lead to a sending tool, launches, pauses or changes a CRM. The playbooks for Instantly and EmailBison name the calls that would, and an agent needs a yes to each one. The person signs in, puts keys in `.env`, and creates the Supabase project.

## Testing status

- **Tested:** 37 tests on made-up data, the example run, the skill installed on its own, and the Supabase schema on a local PostgreSQL 16, where the public role could read nothing.
- **Not tested:** a real Supabase project, live answers from Instantly, Lemlist or Smartlead (their fields come from each vendor's documentation in December 2026), and a full client run by an agent.

## Credits

Adapted from **[GTM OS](https://github.com/Frontal-so/gtm-os) by [Frontal](https://frontal.so)** (commit 26e80ad, July 2026), MIT License, copyright (c) 2026 Frontal. The notice is in [LICENSE-MIT.txt](skills/agency-gtm-os/LICENSE-MIT.txt) and stays with every copy. The workspace of client folders, the ten phases, the split into playbooks, the commands, the lessons store, much of the scoring, signal, waterfall and clean-up guidance, and the shape of the records come from there. Its first published version also said that portions were originally developed at ColdIQ. Frontal says that ColdIQ Agency became Frontal in 2026.

The tension and insight method in the original is Jordan Crawford's, and the [Cannonball GTM glossary](https://cannonballgtm.substack.com/p/the-cannonball-gtm-glossary-essential) explains its terms. It is described here in our own words, with our own examples.

**What is different here, and why**

| In the original | Here |
|---|---|
| Database policies that let anyone with the public key read and write every table, stored client API keys included | Every table is closed to the public key, and no table holds keys |
| Commands that commit and push client work to the main branch | Client work is out of git by default, a check looks for keys and client files, and nothing is pushed unless you ask |
| A launcher that stashes and pulls, and an onboarding script that collects keys | A script that only makes folders. You put keys in `.env` yourself |
| Loading and logging that write at once | A preview and a code first |
| An enrichment step that sends contact lists to a private server | Left out |
| A copy of EmailBison's own reference | A short page in our words, with a link to theirs |
| Real companies' emails quoted in full, and instructions for a scraper that isn't included | Made-up examples, and a way to use the ad library by hand |
| Campaign tracking that asked Instantly and Lemlist for fields they don't return | Rebuilt from the vendors' current documentation |
| Records only in Supabase | A local file by default, Supabase as an option |

## Disclaimer

Provided as is under GPL-3.0, with no warranty. All example people and companies are made up. You are responsible for email and data-protection law where the people you write to live (for example CAN-SPAM, GDPR, PECR and CASL), for your contracts with clients and data providers, and for each platform's terms. The limits and rates are starting points, not promises. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by Frontal, ColdIQ, Jordan Crawford or any tool vendor named here.
