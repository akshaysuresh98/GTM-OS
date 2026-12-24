# Instantly

Checked against [Instantly's API docs](https://developer.instantly.ai/) in December 2026. The scripts here only read from it. A person builds, uploads and launches in the app, or says yes to each call below when an agent makes it.

## Starting settings
| Setting | Start with | Why |
|---|---|---|
| Emails per account a day | 20 to 30, new accounts fewer | the account's reputation is the limit, not the tool |
| Campaign daily limit | accounts times that number | a very high limit removes your brake |
| Gap between emails | 10 to 15 minutes, plus a random wait | steady, not in bursts |
| Stop on reply | on, for the whole company | nobody gets a follow-up after answering |
| Text only, link and open tracking off | on, off, off | tracking adds links and a pixel. Opens are unreliable anyway |
| Unsubscribe header | on | an easy no beats a spam report |
| Schedule | the reader's working hours, not yours | |

With open tracking off there is no open rate. Judge on replies.

## Variables
`{{firstName}}`, `{{companyName}}`, `{{accountSignature}}`, and any column you upload under its own name. Before launch, search every step for `{{` and check each name against the file's headers. `list_clean.py ready --needs` drops rows where one is empty.

## The calls
The base is `https://api.instantly.ai/api/v2`, with `Authorization: Bearer` and the key. Make one key per use, with only the scopes it needs. Reading numbers doesn't need a key that can add leads.

| Call | Does | Kind |
|---|---|---|
| `GET /campaigns/analytics?id=` | counts per campaign. The parameter is `id`, not `campaign_id`; without it you get all of them | read |
| `GET /campaigns/{id}` | settings and steps | read |
| `POST /campaigns` | a new campaign, as a draft | **write** |
| `POST /leads/add` | up to 1,000 people into `campaign_id` or `list_id` | **write** |
| `POST /campaigns/{id}/activate` | starts sending | **write, reaches people** |
| `POST /campaigns/{id}/pause` | stops sending | **write** |

- Each step's delay is the wait before the **next** email.
- Extra fields go in `custom_variables`. Unknown fields are refused.
- `skip_if_in_workspace` leaves out anyone already in the workspace. Leave it on, unless the client decides otherwise.
- Use `America/Detroit` for US Eastern time: `America/New_York` isn't on the list.
- Email bodies are HTML. Write `&` as `&amp;` and `>` as `&gt;`.

## Before an agent makes a write call
Show the campaign's name, how many people, the first three rows, both emails as they will read, the schedule and the daily limit. Wait for a yes to exactly that. Then make the call once, read the answer, and report how many went in and how many were skipped. Activating is its own question, and pressing the button in the app is better.

## Reading the numbers
`campaign_numbers.py pull --platform instantly` keeps contacted, sent, unique human replies, opportunities (as positive replies), bounces and unsubscribes. Mark interested replies in the inbox every day, or the positive count stays at zero.
