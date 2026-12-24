# Score companies

A score is a way to agree on who comes first, and to see why. It isn't a forecast.

## Build the model
1. Read the client's calls and won deals. What did the best ones have in common that others lacked?
2. Choose four to six groups. The one that shows the tension gets the most points (`tension-and-insight.md`).
3. Copy `templates/scoring-model.json`. Put in real words, bands and thresholds. The groups must add up to `max`; the script checks.
4. Give a blank a few points, not zero: missing data isn't a bad fit. When more than half of a company's groups are blank it lands in "Check" and is ranked by a person.
5. Write the "never" rules as `disqualify`, each with a reason the client would recognise.
6. Score 50. The client reads ten from each tier without seeing the scores. Where they disagree, change the model and raise its version.
7. Then score the rest.

`examples/scoring-model.json` is a finished one, and `examples/companies.csv` scores with it as is.

## Usual groups
| Group | Points | Type | Notes |
|---|---|---|---|
| what makes them need it | 25 to 35 | range or contains | sites, tools in use, team make-up. The part another agency wouldn't have |
| size | 15 to 25 | range | give the middle band the most if the biggest ones never buy |
| industry | 15 to 20 | match | core, neighbouring, other. Use the words your data uses |
| something changed | 10 to 20 | contains | bought, opened, merged, hired |
| money | 0 to 15 | range | skip it if revenue is mostly guesses |
| owner | 0 to 10 | match | only if it changed who bought before |

A range takes the first band that fits, so put the best band first or make them not overlap. `contains` adds up every match, to the group's `max`.

## Reading the result
- `score_reason` shows every group's points. Keep the column: it is what the client will ask about.
- If the script says a field has no values, those points are the same for everyone. Get the data or drop the group.
- A top tier over 40% of the list doesn't tell anyone where to start. As a first aim: the top tier is what you can treat one by one, often 10 to 20%.
- T1 gets research and a written line each. T2 gets the version for its group. T3 waits for a signal. Low, DQ and Check get nothing.
- Score again when new data arrives, and compare tiers with replies after the first 500 people. If T3 replies as often as T1, the model is wrong, however sensible it looked.
