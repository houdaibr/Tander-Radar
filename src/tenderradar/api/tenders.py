from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from tenderradar.api.schemas import TenderDetail, TenderPage, TenderSummary
from tenderradar.db.models import TenderRow
from tenderradar.db.session import get_session
from tenderradar.db.tender_queries import find_tenders

router = APIRouter(prefix="/tenders", tags=["tenders"])


@router.get("")
def list_tenders(
    session: Annotated[Session, Depends(get_session)],
    place: Annotated[str | None, Query(pattern="^[A-Z]{2}[A-Z0-9]{0,3}$")] = None,
    deadline_after: date | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> TenderPage:
    limit = size
    offset = (page - 1) * size
    rows, total = find_tenders(session, place, deadline_after, limit, offset)
    return TenderPage(
        items=[TenderSummary.model_validate(row) for row in rows], total=total
    )


@router.get("/{tender_id}")
def get_tender(
    tender_id: int, session: Annotated[Session, Depends(get_session)]
) -> TenderDetail:
    row = session.get(TenderRow, tender_id)
    if row is None:
        raise HTTPException(status_code=404, detail="tender not found")

    return TenderDetail.model_validate(row)
