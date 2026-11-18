"""Scrape listing pages into a CSV.

Practice target: https://quotes.toscrape.com/ (a public scraping sandbox).
Each quote card is treated as one "listing" with four fields:
text, author, author_url and tags.
"""

import argparse
import csv
import time
import urllib.request
from html.parser import HTMLParser
from urllib.parse import urljoin

USER_AGENT = "listing-scraper/1.0 (practice project; contact: owner)"
FIELDS = ["text", "author", "author_url", "tags", "source_page"]


class ListingParser(HTMLParser):
    """Collects quote cards and the next-page link from one HTML page."""

    def __init__(self):
        super().__init__()
        self.listings = []
        self.next_href = None
        self._current = None
        self._capture = None  # which field is currently collecting text
        self._depth_in_card = 0
        self._in_tags = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = (a.get("class") or "").split()

        if tag == "div" and "quote" in classes:
            self._current = {"text": "", "author": "", "author_url": "", "tags": []}
            self._depth_in_card = 1
            return
        if self._current is None:
            if tag == "li" and "next" in classes:
                self._capture = "next"
            elif tag == "a" and self._capture == "next":
                self.next_href = a.get("href")
            return

        if tag == "div":
            self._depth_in_card += 1
        elif tag == "span" and "text" in classes:
            self._capture = "text"
        elif tag == "small" and "author" in classes:
            self._capture = "author"
        elif tag == "a" and "tag" in classes:
            self._capture = "tag"
        elif tag == "a" and self._capture is None and a.get("href", "").startswith("/author/"):
            self._current["author_url"] = a["href"]

    def handle_endtag(self, tag):
        if self._current is None:
            if tag == "li":
                self._capture = None
            return
        if tag == "div":
            self._depth_in_card -= 1
            if self._depth_in_card == 0:
                self.listings.append(self._current)
                self._current = None
                self._capture = None
                return
        if tag in ("span", "small", "a"):
            self._capture = None

    def handle_data(self, data):
        if self._capture == "text" and self._current is not None:
            self._current["text"] += data
        elif self._capture == "author" and self._current is not None:
            self._current["author"] += data
        elif self._capture == "tag" and self._current is not None:
            self._current["tags"].append(data.strip())
        elif self._capture == "next":
            pass


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=20) as response:
        return response.read().decode("utf-8")


def scrape(start_url, max_pages, delay):
    rows = []
    url = start_url
    for page_number in range(1, max_pages + 1):
        html = fetch(url)
        parser = ListingParser()
        parser.feed(html)
        for listing in parser.listings:
            rows.append({
                "text": listing["text"].strip(),
                "author": listing["author"].strip(),
                "author_url": urljoin(url, listing["author_url"]) if listing["author_url"] else "",
                "tags": ", ".join(t for t in listing["tags"] if t),
                "source_page": url,
            })
        print(f"Page {page_number}: {len(parser.listings)} listings")
        if not parser.next_href:
            break
        url = urljoin(url, parser.next_href)
        time.sleep(delay)
    return rows


def write_csv(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description="Scrape listing pages into a CSV.")
    parser.add_argument("--url", default="https://quotes.toscrape.com/")
    parser.add_argument("--max-pages", type=int, default=10)
    parser.add_argument("--delay", type=float, default=1.0, help="Seconds to wait between pages")
    parser.add_argument("--out", default="listings.csv")
    args = parser.parse_args()

    rows = scrape(args.url, args.max_pages, args.delay)
    write_csv(rows, args.out)
    print(f"Saved {len(rows)} listings to {args.out}")


if __name__ == "__main__":
    main()
