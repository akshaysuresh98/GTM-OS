# The board: three tables

Build these in Notion, Airtable, a spreadsheet or a CRM view. The agents read and write them; a person changes the statuses that matter. Field names can change, as long as the role prompts use the same ones.

## Accounts
| Field | Type | Notes |
|---|---|---|
| Company | title | |
| Website | url | |
| Domain | text | from `signal_queue.py`; the key with Signal link |
| Signal type | select | Funding, New leader, Hiring, Other |
| Signal | text | under 20 words, with the date |
| Signal date | date | |
| Signal link | url | a page that was opened |
| Contact name, Contact title, Contact profile | text, text, url | |
| Contact email | email | only if published by the person |
| Fit | select | Strong, Good, Weak |
| Tier | select | 1, 2, 3 |
| Group | select | Work, Holdout |
| Status | select | New, Researched, Drafted, In outreach, Engaged, Booked, Not now, Closed |
| Found | date | |
| play_id | text | |

The one-page brief goes in the row's page body or a long-text field.

## Drafts
| Field | Type | Notes |
|---|---|---|
| Name | title | starts with `CHECK:` when the scorer gives up |
| Account | relation | |
| Type | select | First email, LinkedIn message, LinkedIn post, Reply, Follow-up, AI answer report |
| Status | select | Writing, Needs review, Rewrite, Approved, In mailbox, Sent, Rejected |
| Score | number | from the draft gate |
| Rewrites | number | at most 2 |
| Subject, To | text, email | |
| Created | date | |
| Approver notes | text | |
| play_id | text | |

The draft goes in the body, with the score lines and edit note under it. Add a board view grouped by Status: that is the approver's daily screen.

## Pipeline
| Field | Type | Notes |
|---|---|---|
| Name | title | |
| Account | relation | |
| Contact email | email | |
| Stage | select | Contacted, Replied, Referral, Talking, Call offered, Booked, Not now, Lost |
| Channel | select | Email, LinkedIn |
| Last touch, Next follow-up | date, date | |
| Follow-ups sent | number | at most 2 |
| Thread subject, Next step | text, text | |
| Call date | date | |
| play_id | text | |

Add a board view grouped by Stage. If the client has a CRM, keep this board for approvals and sync only Booked and Lost outcomes to the CRM, after a person approves the write.
