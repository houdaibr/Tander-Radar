from collections.abc import Iterator
from datetime import date, datetime
from decimal import Decimal
from typing import Any

import httpx

from tenderradar.collector.retry import send_with_retry
from tenderradar.domain.tender import Tender

BASE_URL = "https://api.ted.europa.eu/v3/notices/search"
PAGE_SIZE = 100
FIELDS = [
    "publication-number",
    "notice-title",
    "buyer-name",
    "notice-type",
    "publication-date",
    "deadline-receipt-tender-date-lot",
    "place-of-performance",
    "classification-cpv",
    "estimated-value-lot",
    "title-lot",
    "description-proc",
    "description-lot",
    "contract-nature",
    "duration-period-value-lot",
    "duration-period-unit-lot",
    "selection-criterion-description-lot",
    "award-criterion-description-lot",
    "document-url-lot",
]


class TedClient:
    def __init__(self, http: httpx.Client) -> None:
        self.http = http

    def fetch_since(self, since: date) -> Iterator[dict[str, Any]]:
        page = 1
        while True:
            body = {
                "query": "place-of-performance=FRA"
                f" AND publication-date>={since.strftime('%Y%m%d')}",
                "fields": FIELDS,
                "limit": PAGE_SIZE,
                "page": page,
            }
            request = self.http.build_request("POST", BASE_URL, json=body)
            response = send_with_retry(self.http, request)
            notices = response.json()["notices"]
            yield from notices
            if len(notices) < PAGE_SIZE:
                return
            page += 1


def unique(values: list[str]) -> list[str]:
    return list(dict.fromkeys(values))


def pick_language(texts: dict[str, Any]) -> Any:
    for language in ("fra", "eng"):
        if language in texts:
            return texts[language]
    return next(iter(texts.values()), "")


def to_tender(notice: dict[str, Any]) -> Tender:
    number = notice["publication-number"]
    lot_values = [Decimal(v) for v in notice.get("estimated-value-lot", [])]
    total_value = sum(lot_values, Decimal(0))
    deadlines = notice.get("deadline-receipt-tender-date-lot", [])
    return Tender(
        source="ted",
        source_id=number,
        title=pick_language(notice.get("notice-title", {})),
        buyer=pick_language(notice.get("buyer-name", {}))[0],
        notice_type=notice["notice-type"],
        published_on=date.fromisoformat(notice["publication-date"][:10]),
        deadline=datetime.fromisoformat(min(deadlines)[:10]) if deadlines else None,
        places=unique(notice.get("place-of-performance", [])),
        cpv_codes=unique(notice.get("classification-cpv", [])),
        estimated_value=total_value or None,
        url=f"https://ted.europa.eu/en/notice/-/detail/{number}",
        raw=notice,
    )
