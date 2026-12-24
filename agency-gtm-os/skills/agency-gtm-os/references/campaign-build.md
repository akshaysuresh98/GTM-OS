# Build a campaign, from the first call to what you learned

**Write the email first, then build the list that makes it true.** Copy comes before list building, so every filter exists because a sentence in the email needs it. It is also the cheap order: everything up to phase 4 is free.

| Phase | What happens | Leaves behind | Costs |
|---|---|---|---|
| 0. Start | Name the campaign after its angle. Who, and why now? Write the tension in two lines (`tension-and-insight.md`). | `brief.md` | nothing |
| 1. Context | Read context.md, the client's calls, past numbers and lessons (`gtm_db.py lessons`). Note buyers' own words with the source. | `context-notes.md` | nothing |
| 2. Angles | Five to ten angles. Mark each as insight or shared pain. Rank by how strong the tension is and whether the data can be found. | `emails.md` | nothing |
| 3. Copy | One first email for each of the best three to five angles, then follow-ups for the top two (`cold-email.md`). | `emails.md` | nothing |
| 4. List rules | Company, people and signal filters, and who is left out. Each filter names the sentence that needs it. | `list-rules.md` | nothing |
| **A person says yes** | to the copy, the list rules and the most the list may cost | their name and the date in `brief.md` | |
| 5. List | Find companies, score them, find people, clean, then enrich, on 25 to 50 companies first. | files in `lists/` | credits |
| 6. Personal lines | Only the variables the email uses, from sources that were opened. | columns in the list | maybe credits |
| 7. Check | `list_clean.py ready`, then a person reads 20 rows and five finished emails. | `ready.csv` and who was dropped | nothing |
| **A person says yes** | to the finished emails, the final list and the launch date | `gtm_db.py set-campaign --status live --approved-by` | |
| 8. Launch | The person uploads the file, sends themselves a test, reads it on a phone, and launches small. | the live campaign | the sending tool |
| 9. Learn | Numbers after 7, 14 and 30 days, and the replies themselves. | the weekly report, lessons | nothing |

## Before anyone approves the copy
Read each email against these. One no sends it back.

1. Could it only have been written to this kind of company?
2. Is the tension real, and could the reader check it?
3. Is every figure and name in the client's proof table or on a page that was opened?
4. Does it work with the client's name taken out, as something worth reading?
5. Does each sentence earn the next one?
6. One question at the end, about their situation, easy to answer in a line?
7. No "I noticed", "hope this finds you well" or "just following up"?
8. Under the length limit, one idea, no more than one link, and none in the first email?
9. Does each follow-up bring something new?
10. Does it say who is writing, and is there a way to say no that will be honoured?
11. Does it read well on a phone, out loud?

Then `scripts/draft_gate.py check` and `scripts/slop_check.py`. A script can't judge questions 1, 2 and 4. A person does.

## Start small
- 25 to 50 companies before the whole list. If the emails that bounce, or the lines that read wrong, are more than one in thirty, stop and fix the source.
- Two first emails against each other, not ten. With 200 people each you can see a big difference, not a small one.
- Raise the daily volume only while bounces and opt-outs stay inside the client's limits.

## Learn from it
- Look at numbers with `campaign_numbers.py trend`, then read every human reply. Sort replies by reason, not only by yes or no.
- Change one thing at a time, and write down what you expect before you see the result.
- A lesson says what was tried, on whom, the counts and what to do next. "The bakery angle works" isn't one. "Finance heads at groups that bought a site this year: 31 of 320 replied, 17 wanted to talk" is.
- Log it as observed. It becomes validated with a second campaign or 500 people, and proven with both. Before writing new copy, read the proven and the disproven ones.
- Lessons stay with their client. What you take to another client is the question to test, never the client's numbers or name.
