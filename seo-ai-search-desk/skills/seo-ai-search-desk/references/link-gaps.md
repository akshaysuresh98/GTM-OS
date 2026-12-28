# Sites that link to competitors and not to you

A site that links to two of your competitors already writes about what you sell. It's the easiest link to ask for, and a list of twenty beats a list of two thousand. Once a quarter, or when a page you care about sits behind a competitor with better links.

## Make the list
1. Export the links to your site and to three to five competitors from the link tool you have. Put them in one file, one row per link: `site, links_to, page, about`.
2. Run `python3 scripts/seo_checks.py linkgap --links examples/seo-links.csv --us tallowmere.example --competitors kestrel.example,arbolt.example`. It stops when your own links or a competitor's are missing, because the list would be wrong without them.
3. **Open every page on it.** Drop the ones nobody would miss: scraped copies, pages that list everything, sites in a language your buyers don't read, pages that sell links.
4. Write down why the page links to them: a figure, a tool, a guide, a quote, a partnership.

## Match each page to something you have
| The page is | It links because | You can offer |
|---|---|---|
| a "best tools" list | the writer compared a few | access, facts and an honest line on who you're not for |
| a resources page | a guide helped its readers | your guide, if it's better or newer |
| an integrations or partner page | the products connect | the integration, once it really works |
| a podcast or interview | a person had something to say | a named person and three things they'd say |
| an article quoting a figure | it needed a source | your own data, with how you got it |

Nothing to offer yet? Write "nothing yet". That is the next content brief, not a pitch.

## Ask
A person picks the ten best. Each pitch goes to whoever wrote or looks after that page, and says something only someone who read it could say.

> Subject: your contract tools list
>
> Hi Ana, your list of contract tools helped two of our customers choose, and the note on scanned files is the part they mention. We make one for manufacturers with several sites and it isn't on there. I've put the facts you compare on, and who it doesn't suit, on one page. Would you like it for the next update?
>
> Sam Reyes, Tallowmere, 12 Example Street, Columbus. Tell me if you'd rather not hear from me.

One message, one follow-up a week later, then stop. It's still a message to a stranger, so the checks under "Before anyone is written to" in SKILL.md come first.

## What not to do
Google treats these as link spam: paying for a link that is meant to raise your ranking, sending a product in return for one, and swapping links on a large scale. A link you paid for as advertising is fine when it carries `rel="sponsored"` or `rel="nofollow"`. [Google's spam policies](https://developers.google.com/search/docs/essentials/spam-policies) (read December 2026)

## Read it next quarter
Asked, answered, linked. Then look at the page the link points to: did it move, and did anyone arrive through the link? A link that sends readers is worth having whatever the rankings do.
