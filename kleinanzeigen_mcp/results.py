"""Clean-up of upstream's search results before they reach the model.

Upstream fetches result pages 1..page_count concurrently and concatenates
them without checking for repeats, so the same listing can come back more
than once:

* Kleinanzeigen redirects a page past the last one to the last page:
  ``/s-seite:4`` of a three-page search lands on ``.../seite:3/...`` with
  HTTP 200 and that page's listings. Asking for more pages than exist
  therefore returns the last page again for every extra page — a five-page
  request for a three-page search came back with 111 results, 70 unique.
* A listing pushed onto the next page by a new ad while the pages load
  appears on both.
"""

from __future__ import annotations

from typing import Any


def dedupe_listings(listings: list[Any]) -> tuple[list[Any], int]:
    """Drop repeated listings, keeping the first occurrence and the order.

    Listings are matched on ``id``; entries without one are kept as they are.
    Returns the remaining listings and how many were dropped.
    """
    seen: set[str] = set()
    out: list[Any] = []
    for listing in listings:
        key = listing.get("id") if isinstance(listing, dict) else None
        if key is not None:
            if key in seen:
                continue
            seen.add(key)
        out.append(listing)
    return out, len(listings) - len(out)
