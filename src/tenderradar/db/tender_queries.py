from datetime import date

from sqlalchemy import ColumnElement, any_, func, literal, or_, select
from sqlalchemy.orm import Session

from tenderradar.db.models import TenderRow


def in_place(place: str) -> ColumnElement[bool]:
    code = func.unnest(TenderRow.places).column_valued("code")
    matches = select(code).where(code.startswith(place, autoescape=True)).exists()
    if not place.startswith("FR"):
        return matches
    only_france = TenderRow.places == ["FRA"]
    unknown_in_france = literal("FRZZZ") == any_(TenderRow.places)
    return or_(matches, only_france, unknown_in_france)


def find_tenders(
    session: Session,
    place: str | None,
    deadline_after: date | None,
    limit: int,
    offset: int,
) -> tuple[list[TenderRow], int]:
    bomap_call = TenderRow.notice_type == "APPEL_OFFRE"
    ted_call = TenderRow.notice_type.startswith("cn-")
    no_deadline = TenderRow.deadline.is_(None)
    valid_deadline = TenderRow.deadline >= func.current_date()
    conditions = [or_(bomap_call, ted_call), or_(no_deadline, valid_deadline)]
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
