from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from tenderradar.api.schemas import MatchOut, MatchPage, TenderSummary
from tenderradar.db.match_queries import find_matches
from tenderradar.db.models import CompanyRow
from tenderradar.db.session import get_session

router = APIRouter(prefix="/companies", tags=["companies"])


@router.get("/{company_id}/matches")
def get_matches(
    company_id: int,
    session: Annotated[Session, Depends(get_session)],
    page: Annotated[int, Query(ge=1)] = 1,
    size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> MatchPage:
    if session.get(CompanyRow, company_id) is None:
        raise HTTPException(status_code=404, detail="company not found")
    offset = (page - 1) * size
    res, total = find_matches(session, company_id, size, offset)
    items = [
        MatchOut(
            tender=TenderSummary.model_validate(tender),
            score=match.score,
            reasons=match.reasons,
            red_flags=match.red_flags,
        )
        for match, tender in res
    ]
    return MatchPage(items=items, total=total)
