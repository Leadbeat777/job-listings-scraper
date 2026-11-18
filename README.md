# Job Listings Scraper

A small Python script that collects listings from a web page and saves them to a CSV. It is built for a weekly competitor-monitoring task: HR teams want to know which skills and salaries competitors are advertising, without opening pages one by one.

The script currently runs against [quotes.toscrape.com](https://quotes.toscrape.com/), a public practice site built for scraping exercises. Live jobs boards block scrapers, so the sandbox stands in for them. The structure is the same: a repeated card per item, fields inside each card, and a next-page link.

## What it does

Each quote card is treated as one listing. It extracts four fields, plus the page it came from:

| Field | Meaning on a jobs board |
|---|---|
| `text` | Listing title or summary |
| `author` | Employer name |
| `author_url` | Link to the employer or listing page |
| `tags` | Skills or categories |
| `source_page` | Results page the listing came from |

The script follows the "next" link through every page (up to `--max-pages`) and waits between requests.

## Usage

Standard library only, so nothing needs to be installed.

```powershell
python scrape_listings.py --out listings.csv
python scrape_listings.py --max-pages 3 --delay 2 --out listings.csv
```

| Option | Default | Purpose |
|---|---|---|
| `--url` | `https://quotes.toscrape.com/` | Start page |
| `--max-pages` | `10` | Stop after this many pages |
| `--delay` | `1.0` | Seconds between page requests |
| `--out` | `listings.csv` | Output file |

## Testing

```powershell
python -m unittest test_scrape_listings -v
```

The tests use an inline HTML fixture, so they run without network access. They cover field extraction, cards with no tags, the next-page link, and the last page.

A live check on the practice site returned 100 listings across 10 pages, with every text, author and author URL filled. Three cards have no tags on the site itself, and the CSV records them as empty.

## Adapting this for a live jobs board

Before writing any code for a client's board, I would confirm access and then make these changes.

1. **Confirm access in writing.** Ask the client to show the agreement or the API terms that permit this use. If the board offers an official API or data feed, use that instead of scraping HTML. It is more reliable and usually the permitted route.
2. **Replace the selectors.** The `ListingParser` class matches `div.quote`, `span.text`, `small.author` and `a.tag`. A jobs board uses different class names, so inspect the page and update the parser for each field: title, employer, location, salary, posting date, and skills.
3. **Extract the real fields.** Salary is the most valuable field for this use. It is often missing or written in mixed formats ("KES 80k-100k", "negotiable", "per month" vs "per annum"). Normalise it into a numeric minimum and maximum with a currency and period column, and keep the raw string too.
4. **Handle pagination and rendering.** Many boards load results with JavaScript. If the plain HTML has no listings, the page must be rendered in a headless browser, or the site's internal JSON endpoint should be used (after the access check above).
5. **Respect the site's limits.** Use a descriptive `User-Agent` with a contact address. Keep the delay between requests generous, cache pages, and run weekly rather than continuously. Stop on HTTP 429 or 403 responses and do not try to get around them.
6. **Deduplicate across weeks.** Store a stable listing ID (the posting URL or job ID) and only report new or changed postings. This keeps the weekly report clean.
7. **Add a report step.** Summarise by employer, skill and salary band, and output a clean CSV or spreadsheet for the HR team.
8. **Monitor and alert.** Log the number of listings per run. A sudden drop to zero usually means the site layout changed, and the run should fail loudly rather than produce an empty report.

## Ethical and legal checks first

These are the checks I would complete before building anything against a live site.

**Legal and contractual**

- **Terms of service.** Read the board's terms. Many prohibit automated collection. If they do, use an official API or licensed data, or do not proceed.
- **Robots.txt.** Check the site's `robots.txt` and respect any disallowed paths. The practice site has no robots file, which is why it is suitable for demos. A live site will almost certainly have one.
- **Copyright and database rights.** Job descriptions are copyrighted text, and a compiled database can carry separate rights. Collect and report only the structured fields needed for analysis (title, salary, skills, employer). Do not republish full descriptions.
- **Personal data.** Some listings name recruiters or hiring managers, and some CVs or profiles may be visible. Kenya's Data Protection Act, 2019 applies to personal data processed in Kenya. Exclude personal contact details, and do not store or share them without a lawful basis.
- **Computer misuse.** Accessing a system beyond its permitted use can breach computer misuse laws. Keep to public pages, do not log in with someone else's credentials, and do not bypass CAPTCHAs or access controls.
- **Competition law.** Monitoring public salary and hiring data is generally lawful, but do not use it to coordinate pay or hiring with competitors, which can breach competition rules.

**Ethical**

- **Load on the site.** A scraper that hits a small site hard can slow it for everyone. Keep the request rate low and run on a schedule.
- **Transparency in the report.** Record where each figure came from and when it was collected, so the HR team can check it.
- **Accuracy.** Scraped salaries are often estimates or ranges. Label them that way in the report and avoid presenting them as confirmed pay.

## Pricing note: weekly competitor report for an HR consultancy

This is what I would charge an HR consultancy for running the monitor each week and delivering a clean report. The figures are estimates in KES for a mid-size consultancy, to be adjusted once the board's access terms and layout are known.

| Item | Estimate (KES) |
|---|---|
| **Setup fee (one-off)** | |
| Confirm access and terms, choose data source, and build the parser for the target boards | 40,000 to 60,000 |
| Normalise salary and skills data, deduplication and report template | 20,000 to 30,000 |
| Installation, handover and training | 10,000 to 15,000 |
| **Setup total** | **70,000 to 105,000** |
| **Monthly retainer (recurring)** | |
| Weekly run, monitoring for layout changes and fixes | 15,000 to 20,000 |
| Clean weekly report delivered by email or shared spreadsheet | included |
| Layout-change repairs (up to 2 hours per month) | included |
| **Retainer per month** | **15,000 to 20,000** |

Separate the setup fee from the retainer on the invoice. If a board changes its layout or access terms, the work to fix it is billed separately beyond the included hours.

## Files

- `scrape_listings.py`: the scraper
- `test_scrape_listings.py`: parser tests
- `listings.csv`: sample output from the practice site (100 rows)
- `README.md`: this file
