---
description: Set up a new client, one step at a time
argument-hint: client name
---
Load the `agency-gtm-os` skill. The new client is: $ARGUMENTS

1. Run the skill's `workspace.py client . "<name>"`.
2. Go through `context.md` with the person, one section per message. Write down what they say. What they don't know stays blank, and goes on a list of questions for the client.
3. Ask for the never-contact list and, if they have them, a company list and a contact list. Load those with `/load`.
4. Ask which sending tool the client uses. The person puts the key in `.env` themselves, under the name in `.env.example`. They never paste it here.
5. Preview `gtm_db.py add-client` and write it after a yes.
6. End with what is ready, what is missing, and who has it.
