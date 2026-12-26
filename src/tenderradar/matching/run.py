import logging
import time

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from tenderradar.db.match_queries import upsert_match
from tenderradar.db.models import CompanyRow, MatchRow, TenderRow
from tenderradar.db.session import SessionLocal
from tenderradar.matching.embeddings import refresh_texts, embed_tenders, embed_companies
from tenderradar.matching.llm import judge
from tenderradar.matching.retrieval import candidates

log = logging.getLogger(__name__)
N_CANDIDATES = 50

def judged_hashes(session:Session, company_id: int) -> dict[int, str | None]:
    rows = session.execute(
        select(MatchRow.tender_id, MatchRow.text_hash).where(
            MatchRow.company_id == company_id
        )
    ).all()
    return dict(rows)

def main()->None:
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s"
    )
    started = time.monotonic()
    judged = unchanged = failed = 0
    with SessionLocal() as session, httpx.Client() as http:
        log.info("texts refreshed: %d", refresh_texts(session))
        session.commit()
        log.info("companies embedded: %d", embed_companies(session, http))
        log.info("tenders embedded: %d", embed_tenders(session, http))
        session.commit()
        for company in session.scalars(select(CompanyRow)):
            done=judged_hashes(session,company.id)
            for tender_id in candidates(session,company,N_CANDIDATES):
                tender=session.get(TenderRow,tender_id)
                if tender is None:
                    continue
                if done.get(tender_id)==tender.text_hash:
                    unchanged+=1
                    continue
                verdict=judge(http,company,tender)
                if verdict is None:
                    failed+=1
                    continue
                upsert_match(
                    session, company.id, tender_id, verdict, tender.text_hash
                )
                session.commit()
                judged += 1
    log.info(
        "matching: %d judged, %d unchanged, %d failed, %.1fs",
        judged,
        unchanged,
        failed,
        time.monotonic() - started,
        )



