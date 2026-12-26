from datetime import date

from sqlalchemy import ColumnElement, any_, func, literal, or_, select
from sqlalchemy.orm import Session

from tenderradar.db.models import TenderRow


def names_place(place: str) -> ColumnElement[bool]:
    code = func.unnest(TenderRow.places).column_valued("code")
    return select(code).where(code.startswith(place, autoescape=True)).exists()


def in_place(place: str) -> ColumnElement[bool]:
    matches = names_place(place)
    if not place.startswith("FR"):
        return matches
    only_france = TenderRow.places == ["FRA"]
    unknown_in_france = literal("FRZZZ") == any_(TenderRow.places)
    return or_(matches, only_france, unknown_in_france)


def is_call() -> ColumnElement[bool]:
    """A notice a company could bid on. The two sources name it differently."""
    return or_(
        TenderRow.notice_type == "APPEL_OFFRE",  # boamp
        TenderRow.notice_type.startswith("cn-"),  # ted
    )


def find_tenders(
    session: Session,
    place: str | None,
    deadline_after: date | None,
    limit: int,
    offset: int,
) -> tuple[list[TenderRow], int]:
    no_deadline = TenderRow.deadline.is_(None)
    valid_deadline = TenderRow.deadline >= func.current_date()
    no_duplicate = TenderRow.duplicate_of.is_(None)
    conditions = [is_call(), or_(no_deadline, valid_deadline), no_duplicate]
    if place:
        conditions.append(in_place(place))
    if deadline_after:
        conditions.append(or_(no_deadline, TenderRow.deadline >= deadline_after))
    total = session.scalars(
        select(func.count()).select_from(TenderRow).where(*conditions)
    ).one()
    rows = session.scalars(
        select(TenderRow)
        .where(*conditions)
        .order_by(TenderRow.deadline.asc().nulls_last(), TenderRow.id)
        .limit(limit)
        .offset(offset)
    ).all()
    return list(rows), total
