from sqlalchemy import func, and_, or_, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from tenderradar.db.models import CompanyRow, TenderRow, MatchRow
from tenderradar.matching.llm import LlmVerdict


def find_matches(session:Session, company_id:int, limit:int, offset:int)-> tuple[list[tuple[MatchRow, TenderRow]], int]:

        no_deadline = TenderRow.deadline.is_(None)
        valid_deadline = TenderRow.deadline >= func.current_date()
        valid_tender=or_(no_deadline,valid_deadline)
        no_duplicate=TenderRow.duplicate_of.is_(None)
        conditions=and_(MatchRow.company_id==company_id ,MatchRow.score>=50,valid_tender,no_duplicate)
        total = session.scalars(
            select(func.count()).select_from(MatchRow).join(TenderRow, MatchRow.tender_id == TenderRow.id)
            .where(conditions)
        ).one()
        rows = session.execute(
            select(MatchRow, TenderRow)
            .join(TenderRow, MatchRow.tender_id == TenderRow.id)
            .where(conditions)
            .order_by(MatchRow.score.desc(),TenderRow.deadline.asc().nulls_last(), MatchRow.id)
            .limit(limit)
            .offset(offset)
            ).all()
        return [(m,t) for m,t in rows],total

def upsert_match(session, company_id, tender_id, verdict: LlmVerdict, text_hash: str | None) -> None:
    statement = insert(MatchRow).values(
    company_id=company_id,
    tender_id=tender_id,
    score=verdict.score,
    reasons=verdict.reasons,
    red_flags=verdict.red_flags,
    text_hash=text_hash,
    )

    session.execute(
    statement.on_conflict_do_update(index_elements=["company_id", "tender_id"],
                                    set_={
                                        "score": statement.excluded.score,
                                        "reasons": statement.excluded.reasons,
                                        "red_flags": statement.excluded.red_flags,
                                        "text_hash": statement.excluded.text_hash,
                                    },

    )
    )


