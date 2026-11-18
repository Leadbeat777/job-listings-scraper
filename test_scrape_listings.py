import unittest

from scrape_listings import ListingParser

PAGE = """
<div class="quote" itemscope>
  <span class="text" itemprop="text">“First quote.”</span>
  <span>by <small class="author">Author One</small>
  <a href="/author/Author-One">(about)</a></span>
  <div class="tags">Tags:
    <a class="tag" href="/tag/a/">a</a>
    <a class="tag" href="/tag/b/">b</a>
  </div>
</div>
<div class="quote" itemscope>
  <span class="text" itemprop="text">“Second quote, no tags.”</span>
  <span>by <small class="author">Author Two</small>
  <a href="/author/Author-Two">(about)</a></span>
  <div class="tags">Tags:</div>
</div>
<nav><ul><li class="next"><a href="/page/2/">Next</a></li></ul></nav>
"""


class ListingParserTests(unittest.TestCase):
    def setUp(self):
        self.parser = ListingParser()
        self.parser.feed(PAGE)

    def test_extracts_each_listing_with_its_fields(self):
        first, second = self.parser.listings
        self.assertEqual(first["text"], "“First quote.”")
        self.assertEqual(first["author"], "Author One")
        self.assertEqual(first["author_url"], "/author/Author-One")
        self.assertEqual(first["tags"], ["a", "b"])

    def test_card_without_tags_has_empty_tag_list(self):
        self.assertEqual(self.parser.listings[1]["tags"], [])

    def test_finds_next_page_link(self):
        self.assertEqual(self.parser.next_href, "/page/2/")

    def test_last_page_has_no_next_link(self):
        parser = ListingParser()
        parser.feed(PAGE.split("<nav>")[0])
        self.assertIsNone(parser.next_href)


if __name__ == "__main__":
    unittest.main()
