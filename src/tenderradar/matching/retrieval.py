import re
from typing import Any

from sqlalchemy import String, bindparam, func, or_, select, text
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Session

from tenderradar.db.models import CompanyRow, TenderRow
from tenderradar.db.tender_queries import is_call, names_place

RRF_K = 60
PER_LIST = 200
MIN_WORD = 4
LOCAL_SHARE = 0.4  # 20 of 50
REMOTE_SHARE = 0.2  # 10 of 50

SHARED = (
    "cardinality(array(select unnest(tenders.cpv_codes)"
    " intersect select unnest(:codes)))"
)


def open_conditions() -> list[Any]:
    return [
        is_call(),
        TenderRow.duplicate_of.is_(None),
        or_((TenderRow.deadline.is_(None)), TenderRow.deadline >= func.current_date()),
    ]


def by_cpv(session: Session, company: CompanyRow, where: list[Any]) -> list[int]:
    if not company.cpv_codes:
        return []
    codes = bindparam("codes", value=company.cpv_codes, type_=ARRAY(String))
    return list(
        session.scalars(
            select(TenderRow.id)
            .where(*where, text(f"{SHARED} > 0").bindparams(codes))
            .order_by(text(f"{SHARED} desc").bindparams(codes), TenderRow.id)
            .limit(PER_LIST)
        )
    )


def keywords(company: CompanyRow) -> str:
    words = re.findall(rf"\w{{{MIN_WORD},}}", company.services.lower())
    return " OR ".join(dict.fromkeys([*words, *company.certifications]))


def by_text(session: Session, company: CompanyRow, where: list[Any]) -> list[int]:
    query = func.websearch_to_tsquery("french", keywords(company))
    rank = func.ts_rank(TenderRow.search_vector, query)
    return list(
        session.scalars(
            select(TenderRow.id)
            .where(*where, TenderRow.search_vector.op("@@")(query))
            .order_by(rank.desc(), TenderRow.id)
            .limit(PER_LIST)
        )
    )


def by_vector(session: Session, company: CompanyRow, where: list[Any]) -> list[int]:
    if company.embedding is None:
        return []
    return list(
        session.scalars(
            select(TenderRow.id)
            .where(*where, TenderRow.embedding.is_not(None))
            .order_by(TenderRow.embedding.cosine_distance(company.embedding))
            .limit(PER_LIST)
        )
    )


def fuse(rankings: list[list[int]], k: int = RRF_K) -> list[int]:
    scores: dict[int, float] = {}
    for ranking in rankings:
        for position, tender_id in enumerate(ranking, start=1):
            scores[tender_id] = scores.get(tender_id, 0.0) + 1 / (k + position)
    return sorted(scores, key=lambda i: (-scores[i], i))


def rank(session: Session, company: CompanyRow, where: list[Any]) -> list[int]:
    return fuse(
        [
            by_cpv(session, company, where),
            by_text(session, company, where),
            by_vector(session, company, where),
        ]
    )


def candidates(session: Session, company: CompanyRow, n: int) -> list[int]:
    anywhere = rank(session, company, open_conditions())
    if not company.regions:
        return anywhere[:n]
    here = or_(*(names_place(region) for region in company.regions))
    local = rank(session, company, [*open_conditions(), here])
    share = REMOTE_SHARE if company.works_remotely else LOCAL_SHARE
    return list(dict.fromkeys([*local[: round(n * share)], *anywhere]))[:n]
