import unittest

from kleinanzeigen_mcp.results import dedupe_listings


def _page(start: int, count: int) -> list[dict]:
    return [{"id": str(start + i), "title": f"listing {start + i}"} for i in range(count)]


class DedupeListingsTests(unittest.TestCase):
    def test_pages_past_the_last_repeat_the_last_page(self) -> None:
        # Five pages requested for a three-page search: Kleinanzeigen redirects
        # s-seite:4 and s-seite:5 to page 3, so page 3 arrives three times.
        last = _page(51, 20)
        listings = _page(1, 25) + _page(26, 25) + last + last + last
        deduped, dropped = dedupe_listings(listings)
        self.assertEqual([x["id"] for x in deduped], [str(i) for i in range(1, 71)])
        self.assertEqual(dropped, 40)

    def test_keeps_first_occurrence_of_a_listing_that_moved_pages(self) -> None:
        listings = [{"id": "1", "price": "700"}, {"id": "2"}, {"id": "1", "price": "650"}]
        deduped, dropped = dedupe_listings(listings)
        self.assertEqual(deduped, [{"id": "1", "price": "700"}, {"id": "2"}])
        self.assertEqual(dropped, 1)

    def test_entries_without_id_are_kept(self) -> None:
        listings = [{"title": "no id"}, {"title": "no id"}, "not a dict"]
        deduped, dropped = dedupe_listings(listings)
        self.assertEqual(deduped, listings)
        self.assertEqual(dropped, 0)

    def test_no_duplicates_is_unchanged(self) -> None:
        listings = _page(1, 25)
        self.assertEqual(dedupe_listings(listings), (listings, 0))


if __name__ == "__main__":
    unittest.main()
