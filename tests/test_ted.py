import json
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any

import httpx

from tenderradar.collector.ted import TedClient, to_tender

FIXTURE = Path(__file__).parent / "fixtures" / "ted_page.json"


def load_page() -> dict[str, Any]:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_to_tender_picks_french_and_removes_duplicates() -> None:

    notice = {
        "publication-number": "824634-2026",
        "notice-title": {"eng": "Maintenance", "fra": "Maintenance informatique"},
        "buyer-name": {"fra": ["Paris Musées"]},
        "notice-type": "cn-standard",
        "publication-date": "2026-11-27+01:00",
        "deadline-receipt-tender-date-lot": ["2027-01-15+02:00", "2027-01-10+02:00"],
        "place-of-performance": ["FR101", "FRA", "FR101"],
        "classification-cpv": ["50312600", "50312600"],
        "estimated-value-lot": ["1000.50", "2000"],
    }
    ted = to_tender(notice)
    assert ted.title == "Maintenance informatique"
    assert ted.deadline is not None and ted.deadline.date() == date(2027, 1, 10)

    assert ted.places == ["FR101", "FRA"]
    assert ted.cpv_codes == ["50312600"]
    assert ted.estimated_value == Decimal("3000.50")
    assert ted.published_on == date(2026, 11, 27)
    assert ted.notice_type == "cn-standard"
    assert ted.buyer == "Paris Musées"
    assert ted.source_id == "824634-2026"


def test_to_tender_works_on_every_real_notice() -> None:
    pages = load_page()["notices"]
    for notice in pages:
        assert to_tender(notice).source == "ted"


def test_fetch_since_posts_the_query_and_stops_on_a_short_page() -> None:
    page = load_page()
    bodies: list[dict[str, Any]] = []

    def fake_server(request: httpx.Request) -> httpx.Response:
        bodies.append(json.loads(request.content))
        return httpx.Response(200, json=page)

    http = httpx.Client(transport=httpx.MockTransport(fake_server))
    notices = list(TedClient(http).fetch_since(date(2026, 11, 27)))
    assert (len(notices)) == len(page["notices"])
    assert len(bodies) == 1
    assert "publication-date>=20261127" in bodies[0]["query"]
