# Where the records live

## Choose
| | A file on this computer | Your own Supabase project |
|---|---|---|
| Set up | nothing | 10 minutes |
| Good for | one person, or a first client | two or more people on the same clients |
| Costs | nothing | their plan |
| Who can read it | whoever has the computer | whoever holds the secret key |

Both hold the same seven tables: clients, lists, companies, contacts, campaigns, lessons and sessions. Campaign numbers are dated CSV files in the client's folder, so anyone can open them. No table holds keys, and none should: a key lives in `.env` on one computer.

No Python? The same columns work as tabs in a sheet. The headings are in `templates/schema.sql`.

## Set up Supabase
The person does this, in their own account.
1. Make a new project. Don't reuse one that serves an app.
2. Paste `templates/schema.sql` into the SQL editor and run it.
3. Put `GTM_STORE=supabase`, `SUPABASE_URL` and `SUPABASE_KEY` in `.env`. Use the **secret** key (`sb_secret_...`, or the older `service_role` one, which Supabase is retiring in 2027).
4. Run `gtm_db.py clients`. "No clients yet" means it works.

The schema switches row security on for every table and adds no policies. The public key then reads nothing, even if it gets out. Don't add a policy that says `using (true)`: it opens the table to everyone who has the public key, and that key is made to be public. If you ever build a page on top of these tables, write policies for signed-in users first.

The secret key skips row security. It never goes in a page, a chat, a shared document or a repository. If it does, replace it in the dashboard the same hour.

## How writing works
Every command that adds or changes something prints what it would do and a code, and stops. The code belongs to that exact change in that exact place. Once the person has said yes, the same command with `--yes CODE` does it. If anything changed in between, the code no longer fits and there is a new preview to show.

Nothing here deletes. To remove a person who asks for it, do it by hand, in the records and in every list and tool their data went to, and keep only their address on the never-contact list.

## People's data
You hold names, work emails and sometimes phone numbers of people who didn't ask for it. Keep what a campaign needs, note where it came from, and clear out lists nobody has used for a year. In the EU and UK people can ask what you hold and have it removed. Decide who answers that before the first load.
