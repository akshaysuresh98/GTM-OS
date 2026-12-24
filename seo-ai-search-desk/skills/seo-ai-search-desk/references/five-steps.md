# The five steps

## 1. Audit, ranked by clicks at stake
Export 28 days of clicks per page. For each crawl issue, add up the clicks of the pages it touches and sort by that. An issue on pages nobody visits goes to the bottom, however red the tool paints it.

**Can the AI crawlers get in?** Three layers, all of which can say no:
1. **robots.txt:** `seo_checks.py robots` reads it. Two kinds matter differently. Crawlers that feed answers (OAI-SearchBot, Claude-SearchBot, PerplexityBot, Bingbot): blocking them takes you out of those answers. Crawlers that gather training data (GPTBot, ClaudeBot, CCBot): your choice. Fetchers acting for a person (ChatGPT-User, Perplexity-User) may not follow robots.txt at all. Google-Extended covers Gemini; it changes nothing in Google Search, AI Overviews or AI Mode, which follow Googlebot and Search Console's own control.
2. **The CDN or firewall:** many block AI bots by default. Look in its bot settings and its log for the crawler's name and a 200, 403 or 429. That log is the proof. Fetching a page yourself with the bot's name in the user agent is only a hint: a firewall that checks IP addresses will turn you away and let the real one in.
3. **The page:** turn JavaScript off and read it. If the answer isn't in the HTML, some crawlers won't see it.

## 2. Keywords into pages
Keywords share a page when the top ten results share at least four pages. One cluster, one page, named after its biggest keyword. A gap counts when two competitors rank for it and it fits something you sell. Extend a page that already ranks in the top 20 before writing a new one.

## 3. Content
**The brief, one page:** the reader and what they need to decide; the question, answered in the first two sentences; the cluster; what the top results all cover, and the one thing they miss that you know; sections as questions; your own data, quote or screenshot; three pages to link from and two to link to; what must not be claimed; who checks the facts.

**Refresh** a page that lost 20% or more of its clicks between two equal windows, and only for the cause:
| The check says | Do |
|---|---|
| lost rank | compare with what overtook it; update what aged; add what is missing |
| less demand | leave it, or aim it at the question people ask now |
| fewer clicks at the same rank | title and description only, or accept that an answer box took them |
| seasonal | nothing; put a date in the calendar |

Change the published date only when the content really changed.

**Titles and descriptions:** change them alone, ten pages a round, and read again after 28 days. **Internal links:** three to five a round, from pages with clicks to pages just off the first page, with words that say what is there.

**Structured data:** mark up only what a visitor can see: Organization, Product, Article, Breadcrumb, Video, Review where they're real. Google stopped showing FAQ results on 7 May 2026, so FAQ markup earns nothing there now; leaving old markup in place does no harm. Test every template before it ships.

**Pages from a pattern** (one per city, tool or use): only when each has data of its own that would help even with the template text removed. Publish twenty, wait a month, then decide.

## 4. AI answers
Ten questions, the words buyers use, three fresh chats per assistant, every week. When a competitor is named in two of three:
- **You have a page:** move the answer to the first two sentences under a heading that is the question, name who it's for and when it isn't, add a sourced figure and the date.
- **You don't:** write one.
- **They cite a list or a directory:** get your entry there right.
- **They say something wrong about you:** find the page it came from and correct that.

## 5. The monthly read, one page
Two equal windows, last 28 days against the 28 before, and the same days last year if the business is seasonal. Clicks, impressions, average position. The five biggest movers each way, each with the cause the data shows. What last month's changes did. AI answers: named in how many runs, up or down. Three fixes for next month, with the clicks behind each. If nothing moved, say that in the first line.
