# EmailBison

The full reference is [EmailBison's own documentation](https://docs.emailbison.com/). This page is what to know before using it, checked there in December 2026.

- Every customer has their own address, the one they log in at. API calls go there with `Authorization: Bearer` and the key. Prefer an `api-user` key: it opens one workspace. A `super-admin` key opens far more than a campaign needs.
- One workspace per client. Leads, tags and variables don't cross over.
- Variables are upper case in **single** braces: `{FIRST_NAME}`, `{COMPANY}`. Other tools use double braces, so copy moved from another tool sends the raw text. A custom one has to exist in the workspace first.
- Give every step a wait of at least 1 day, the first one too. People who use it report that 0 is refused.
- A CSV holds 50,000 people at most. An upload takes some minutes, and people added to a live campaign can take five.
- `can_unsubscribe` is off until you switch it on. Switch it on, or write a clear way out into every email.
- The daily limits start at 1,000 emails and 1,000 new people per campaign. Set them to what the accounts can carry.
- Lists come back 15 to a page.

## Order of work
Campaign, settings, schedule, steps, sending accounts, people, a test email to yourself, read everything back, then **resume**, which is the launch. A person presses it, or says yes to that one call after seeing the campaign's name, the count and both emails.

These also reach people or can't be undone, so each needs its own yes: replying from the inbox, sending a new message, adding people to a live campaign, pushing to a follow-up campaign, any delete, and any change to a webhook.

## Numbers
Export the campaign stats, or read them with a date range, then:

```
python3 scripts/campaign_numbers.py add export.csv --client tallowmere --platform emailbison
```

- "Interested" is a mark someone sets on a reply. If nobody marks them, positive replies read as zero.
- Its percentages don't all use the same base. The script works from the counts, so bring those.
- Leave out automatic replies and your own sent messages when you read the inbox.

## Webhooks
"Contact replied" and "Contact unsubscribed" are the two worth having: the first to a person within the hour, the second to the never-contact list the same day. Test with the sample event and a test address before pointing one at anything live, and get a yes before switching it on.
