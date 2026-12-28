# Before money goes in: the rules and the settings

Two checks that take an hour and save a week. The first is for every ad, page and creator script before launch. The second is for the account, when you take it over and once a quarter.

## 1. Will this ad be turned down, or get you into trouble?
Rules differ by platform, country and product, and they change. So this is a way to check, not the rules themselves. It isn't legal advice.

1. **Words.** Put the ad, the page headline and the script in a text file, one line each, and run `python3 scripts/ad_checks.py words`. It points at lines to look at. It can't approve anything.
2. **Claims.** List each one with its proof, the source and the date. No proof: a smaller claim that is true, or none.
3. **The platform's current rules** for your kind of product. Read them on the day, and write down the page and the date.
4. **Pictures and video.** The word check can't see them. Look for before and after, close-ups of a body, a face used without permission, and a product that looks different from the real one.
5. **The page behind the ad.** The same offer, the same price, the same product. Platforms review the page too.
6. **Verdict per ad:** ready, change this line, or ask someone who knows the law. A person signs it off.

| What gets ads turned down | Turned down | Try |
|---|---|---|
| says something personal about the reader | "Struggling with your anxiety?" | "Five-minute breathing exercises" |
| a health result you can't prove | "Ends back pain" | "A chair with a lower-back support you can adjust" |
| a result by a date | "Clear skin in 7 days" | "Use it once a day. Most people reorder in week six." (if your orders show that) |
| before and after on a body | two photos side by side | the product in use |
| urgency that isn't real | a timer that starts again | the true last day, or no deadline |
| praise you paid for, not labelled | a creator's "I just found this" | the platform's paid partnership label |

**What the sources say (read December 2026)**
- Meta: an ad may not state or imply that you know a reader's personal traits, such as age, religion, health or money trouble. [Personal attributes](https://transparency.meta.com/policies/ad-standards/objectionable-content/privacy-violations-personal-attributes/)
- Meta: ads for weight loss, supplements and cosmetic procedures may only be shown to adults, and side-by-side comparisons aren't allowed for weight loss. [Health and wellness](https://transparency.meta.com/policies/ad-standards/restricted-goods-services/health-wellness)
- Meta: review covers the text, the images, the targeting and the page the ad leads to, and breaking the rules can restrict the account as well as the ad. [Advertising standards](https://transparency.meta.com/policies/ad-standards/)
- US: have the evidence before you make a health claim, not after someone asks. [FTC guidance](https://www.ftc.gov/business-guidance/resources/health-products-compliance-guidance)
- UK: saying falsely that something is only available for a limited time is banned outright, and so are fake reviews and reviews that hide a reward. [CMA guidance](https://www.gov.uk/government/publications/unfair-commercial-practices-cma207/unfair-commercial-practices)

**If an ad is turned down:** read which rule was named, fix that, and ask for a review if the platform got it wrong. Don't load the same ad again under a new name: a pattern puts the whole account at risk.

## 2. Is the account set up right?
Most accounts lose money to a setting nobody looked at. Fill in the `now` column of `templates/account-settings.csv` from the account itself, change `wanted` where your business differs, and write a reason beside anything you leave different on purpose. Then:

`python3 scripts/ad_checks.py account --settings examples/account-settings.csv --platform-purchases 131 --store-orders 100`

| Setting | Start here | Why |
|---|---|---|
| Objective and event | sales, on the purchase event | an account asked for clicks finds people who click |
| Attribution setting | the same in every campaign, written down | results only compare when they're counted the same way |
| Audience in tests and growth | broad, with only the limits you need | the ad does the sorting |
| Recent buyers | left out of re-engagement | you'd pay to reach people who just bought |
| Creative enhancements | off | they change the ad you approved |
| Multi-advertiser ads | off | your ad appears beside other brands |
| Automatic rules | off, or listed with an owner | a forgotten rule stops a winner overnight |
| Purchase tracking | from the browser and the server, each order counted once | without it every other number is a guess |
| Time zone and currency | the same as the store | otherwise days and totals never match |
| Access | two admins from your company, two-step sign-in, nobody who has left | people lose accounts this way |
| Payment | a second method, and a spending limit | a failed card stops everything mid-sale |

Compare the purchase events the platform received with the store's orders for the same full days. Use the events page and not the ads report, which only counts sales it credits to ads. A gap over a tenth comes first: fix tracking before you judge a single ad.

Platforms rename settings and change what they count, so look at your own account's wording before you write "wanted". One recent case: since March 2026 Meta counts only clicks on a link as clicks, and moved likes, shares and saves to [a separate count](https://ppc.land/meta-rewrites-click-attribution-rules-finally-aligning-with-google-analytics/). Click results from before and after that don't compare.

Nothing here is changed by an agent. It hands over the list, and a person changes the account.
