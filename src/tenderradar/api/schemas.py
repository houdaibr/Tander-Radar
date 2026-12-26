from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class TenderSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    source: str
    title: str
    buyer: str
    places: list[str]
    published_on: date
    deadline: datetime | None
    estimated_value: Decimal | None
    url: str


class TenderDetail(TenderSummary):
    source_id: str
    notice_type: str
    cpv_codes: list[str]
    linked_ids: list[str]


class TenderPage(BaseModel):
    items: list[TenderSummary]
    total: int


class MatchOut(BaseModel):
    tender: TenderSummary
    score: int
    reasons: list[str]
    red_flags: list[str]


class MatchPage(BaseModel):
    items: list[MatchOut]
    total: int
