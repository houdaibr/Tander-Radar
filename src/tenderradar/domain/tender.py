from dataclasses import field
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from pydantic.dataclasses import dataclass


@dataclass
class Tender:
    source: str
    source_id: str
    title: str
    buyer: str
    url: str
    notice_type: str
    published_on: date
    deadline: datetime | None = None
    places: list[str] = field(default_factory=list)
    cpv_codes: list[str] = field(default_factory=list)
    linked_ids: list[str] = field(default_factory=list)
    estimated_value: Decimal | None = None
    raw: dict[str, Any] = field(default_factory=dict)


tender = Tender(
    source="ted",
    source_id="1",
    title="menage",
    buyer="KPMG",
    url="http://menage/ps",
    notice_type="notification",
    published_on=date(2026, 1, 1),
)
print(tender)
