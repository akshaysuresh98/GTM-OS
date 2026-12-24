# Find companies through the ads they run

A company running many ads has a budget, someone who makes them, and someone who answers for the result. That is a good signal for anyone who sells to consumer brands or their marketing teams. To study the ads themselves, use `creator-ads-library-method` or `ad-brief-workflow`.

## By hand, in the Meta Ad Library
1. Open the Ad Library, choose the country and "All ads", and search by keyword.
2. Search for what brands say in ads, not for product names. One phrase finds many kinds of brand: "free shipping", "subscribe and save", "try it risk free", "first order", "as seen on". Then add your market: "nursery", "collagen", "engagement ring".
3. Open each advertiser and note: page name, website, how many ads are live, how many are video, the oldest start date, the country.
4. Keep the ones with at least ten live ads, or one that has run for more than 30 days.
5. Do 30 to 60 minutes per market. That gives 40 to 80 brands, enough for a first campaign.

Save it as a CSV with the headers Company Name, Website, Live ads, Video ads, Oldest ad, Country. `score_companies.py` can use "Live ads" as a range group.

## Don't run a scraper on it
Meta's terms don't allow collecting data by automated means without its permission, and that includes a script that scrolls the page ([its explanation](https://developers.facebook.com/documentation/development/terms-and-policies/automated-data-collection), read December 2026). There is an official API. For ads that reached nobody in the EU it returns only those about social issues, elections or politics, so for most US brands the library page is the way.

TikTok, Google and LinkedIn have libraries too, each with its own rules and countries.

## After the list
Page names aren't company names. Find the legal company behind the site before scoring. Then compare with the client's customers and never-contact list, score, and look for the people who run growth, paid media or creative.

In the email, "you're running 40 video ads" is only a signal. What it means for the reader is the message.
