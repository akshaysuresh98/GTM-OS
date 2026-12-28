# Compliance and safety for outreach

The rules every GTM-OS skill follows when it prepares something for a person outside your company: a cold email, a LinkedIn note or message, a DM to someone who commented, a call list, a message to a creator or an investor. Each of those skills carries a copy of this page, so it holds when one skill is installed alone. Where a skill says something stricter, the stricter rule holds.

This page is a working default, not legal advice. The law depends on where the reader is, so a named person on your side decides.

## Four rules that never bend
1. **No list, no outreach.** Nobody is drafted for, exported or handed over until the file has been checked against a never-contact list. A missing or unreadable list stops the work.
2. **A person sends.** Agents and scripts research, draft and check. A person approves each message, or each batch they have read, and does the sending or starts it.
3. **A no is final, everywhere, the same day.** It stops every channel, every play and every sender.
4. **Nothing pretends.** No false sender, no fake "Re:", no made-up connection, figure or customer, no hiding that a message is commercial.

## 1. The never-contact list
One file, `never-contact.csv`, one person or company a row: an email, a domain, a LinkedIn address or a company name, plus a `reason` and a `date`. An email, a domain or a LinkedIn address matches best. A company name only matches the same spelling.

Who goes on it: anyone who asked to stop or complained, hard bounces, customers, open deals someone else owns, partners, competitors, and anyone a legal request names.

```
email,domain,linkedin,reason,date
ada@one.example,,,asked to stop,2026-12-03
,two.example,,customer,2026-11-20
,,linkedin.com/in/joe-park,asked to stop,2026-12-10
```

- **Check it twice:** before drafting, and again just before a person sends or uploads. People say no in between.
- `python3 scripts/outreach_guard.py contacts people.csv --never never-contact.csv --out cleared.csv` does the check. Only the people in `cleared.csv` go further. Exit 1 lists who was held back and why. Exit 2 means the list can't be used, and nothing was written.
- **Nobody on it yet?** Only a person can say that. The file then holds one line: `none,THEIR NAME,DATE`. An agent never writes that line for them.
- **Keep the entry when you delete the person.** Without it, the next export brings them back. Keep only what it takes to recognise them.

## 2. Cold email
Every first email says who is writing, for which company and from where, has an honest subject, and gives a working way to say no.

- `python3 scripts/outreach_guard.py email first-email.txt --name "SENDER" --company "COMPANY" --address "POSTAL ADDRESS" --footer footer.txt` checks those parts on the email as it will be sent, signature included.
- An opt-out line people can answer ("Tell me to stop and I won't write again.") is fine for one-to-one volumes, if someone reads the replies. Bulk senders need an unsubscribe link.
- Two or three emails in all. Any reply from the person stops the sequence.
- Never guess an address. Verify one before you use it.

| Reader in | What to check first (read December 2026) |
|---|---|
| US | The CAN-SPAM Act covers business email too: true sender and subject, a valid postal address, an opt-out that works for 30 days, and a no honoured within 10 business days. [FTC guide](https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business) |
| UK | You don't need consent to email a company or an LLP. Sole traders and some partnerships count as individuals, and need consent or the soft opt-in. Either way, say who you are and how to opt out. [ICO on business marketing](https://ico.org.uk/for-organisations/direct-marketing-and-privacy-and-electronic-communications/business-to-business-marketing/) |
| UK, by DM | The same rules cover direct messages on social media, so don't send cold DMs to a sole trader without consent. [ICO on electronic mail](https://ico.org.uk/for-organisations/direct-marketing-and-privacy-and-electronic-communications/guide-to-pecr/electronic-and-telephone-marketing/electronic-mail-marketing/) |
| Canada | Consent, express or implied, unless a business exemption fits, and you have to be able to prove it. Your details and the unsubscribe have to work for 60 days, and a no counts within 10 business days. [CRTC questions and answers](https://crtc.gc.ca/eng/com500/faq500.htm) |
| EU | Rules differ by country, and some want consent first even for a business address. Write down which country's rule you checked, and who checked it. |

## 3. LinkedIn
- **No script touches LinkedIn.** Nothing logs in, visits profiles, scrapes, connects, sends, likes or comments, and no skill asks you to install a tool that does. LinkedIn's [User Agreement](https://www.linkedin.com/legal/user-agreement) and its page on [prohibited software](https://www.linkedin.com/help/linkedin/answer/a1341387/prohibited-software-and-extensions) are the source: read the current version yourself, because LinkedIn doesn't let agents read them.
- **Where names come from:** your CRM, a Sales Navigator list a person made, or a licensed data provider.
- **Stay small:** 15 invites a day and 80 a week as a ceiling, two people per account a day, and nobody reached in the past 90 days. LinkedIn's own limits vary by account and change.
- **No surveillance lines.** Mention what someone published, never that you saw them look, like or click.

## 4. People's details
- **Collect less.** Name, role, company, one way to reach them, the public reason for writing and its link. No health, family, politics, religion or anything else private, even when it's public.
- **Say where you got it.** In the UK and the EU, someone whose details came from elsewhere has to be told, at the latest when you first write to them: who you are, why, and the source. [GDPR, article 14](https://gdpr-info.eu/art-14-gdpr/)
- **An objection to marketing has no exceptions** there either. Stop, and keep only the never-contact entry. [ICO on the right to object](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/individual-rights/individual-rights/right-to-object/)
- **Delete on a date.** Our default: exports and drafts after 90 days, and people who never answered 12 months after the last touch. Put your own numbers in your privacy notice, and keep to them.
- **Keep lists out of git.** Real exports, trackers and never-contact lists live in a private folder. GTM-OS's own `.gitignore` skips CSV files outside the sample folders for that reason.

## What a person decides, every time
The list and who is on it, each message or batch, the launch, any write to a CRM, anything that costs money, and which country's rules apply. A yes covers what they saw. A changed list or text needs a new one.

## If something goes wrong
Someone who said no got a message: stop that play, apologise once, add them to the list, and find which copy of the list was old. A complaint or a legal request goes to a person the same day, not to an agent.
