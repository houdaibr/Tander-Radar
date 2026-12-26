import json
from datetime import date
from pathlib import Path
from typing import Any

import httpx

from tenderradar.collector.boamp import BoampClient, read_cpv_codes, to_tender

FIXTURE = Path(__file__).parent / "fixtures" / "boamp_page.json"


def load_page() -> dict[str, Any]:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


# First fixture record → `source`, `source_id`, `title`, `buyer`, `published_on` and `raw` are correct.//
def test_to_tender_maps_the_main_fields() -> None:
    record = load_page()["results"][0]
    tender = to_tender(record)
    assert tender.source == "boamp"
    assert tender.source_id == record["idweb"]
    assert tender.title == record["objet"]
    assert tender.buyer == record["nomacheteur"]
    assert tender.published_on == date.fromisoformat(record["dateparution"])
    assert tender.raw == record


# > - `test_fetch_since_sends_the_date_and_stops_on_a_short_page`: **happy path of the client**, no internet (`MockTransport` answering the fixture). Gets the 5 records in 1 call, and the `where` parameter has the date.


def test_fetch_since_sends_the_date_and_stops_on_a_short_page() -> None:
    page = load_page()
    requests: list[httpx.Request] = []

    def fake_server(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json=page)

    http = httpx.Client(transport=httpx.MockTransport(fake_server))
    records = list(BoampClient(http).fetch_since(date(2026, 11, 27)))

    assert len(records) == len(page["results"])
    assert len(requests) == 1
    assert requests[0].url.params["where"] == "dateparution>=date'2026-11-27'"


def test_read_cpv_codes_from_an_old_format_notice():
    donnees = {
        "natureMarche": {"codeCPV": {"objetPrincipal": {"classPrincipale": "24000000"}}}
    }
    record = {"donnees": json.dumps(donnees)}
    assert read_cpv_codes(record) == ["24000000"]


def test_read_cpv_codes_from_an_eforms_notice():
    main = {"cbc:ItemClassificationCode": {"@listName": "cpv", "#text": "90700000"}}
    extra = {"cbc:ItemClassificationCode": {"@listName": "cpv", "#text": "90711000"}}
    donnees = {
        "EFORMS": {
            "cac:MainCommodityClassification": main,
            "cac:AdditionalCommodityClassification": [extra, main],
        }
    }
    record = {"donnees": json.dumps(donnees)}
    assert read_cpv_codes(record) == ["90700000", "90711000"]


def test_read_cpv_codes_without_donnees():
    record = {"donnees": json.dumps({})}
    assert read_cpv_codes(record) == []
