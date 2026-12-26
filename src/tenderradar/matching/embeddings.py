import hashlib
import logging
from itertools import batched
from typing import Any

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from tenderradar.config import get_settings
from tenderradar.db.models import CompanyRow, TenderRow
from tenderradar.db.tender_queries import is_call
from tenderradar.matching.text import tender_text

log = logging.getLogger(__name__)
BATCH_SIZE = 32


def matchable() -> list[Any]:
    return [is_call(), TenderRow.duplicate_of.is_(None)]


def embed_texts(http: httpx.Client, texts: list[str]) -> list[list[float]]:
    setting = get_settings()
    vectors: list[list[float]] = []
    for batch in batched(texts, BATCH_SIZE):
        vector = http.post(
            f"{setting.ollama_url}/api/embed",
            json={"model": setting.embedding_model, "input": list(batch)},
            timeout=300,
        )
        vector.raise_for_status()
        vectors.extend(vector.json()["embeddings"])
    return vectors


def refresh_texts(session: Session) -> int:
    changed = 0
    for row in session.scalars(select(TenderRow).where(*matchable())):
        text = tender_text(row)
        digest = hashlib.md5(text.encode()).hexdigest()
        if digest != row.text_hash:
            row.search_text = text
            row.text_hash = digest
            row.embedding = None
            changed += 1
    return changed


def embed_tenders(session: Session, http: httpx.Client) -> int:
    ids = session.scalars(
        select(TenderRow.id).where(*matchable(), TenderRow.embedding.is_(None))
    ).all()
    done = 0
    for chunk in batched(ids, BATCH_SIZE):
        rows = session.scalars(select(TenderRow).where(TenderRow.id.in_(chunk))).all()
        texts = [row.search_text or row.title for row in rows]
        for row, vector in zip(rows, embed_texts(http, texts), strict=True):
            row.embedding = vector
        session.commit()
        done += len(rows)
        log.info("embedded %d/%d tenders", done, len(ids))
    return done


def company_text(company: CompanyRow) -> str:
    return f"{company.name}. {company.services}"


def embed_companies(session: Session, http: httpx.Client) -> int:

    rows = session.scalars(
        select(CompanyRow).where(CompanyRow.embedding.is_(None))
    ).all()
    if not rows:
        return 0
    texts = [company_text(r) for r in rows]

    for row, vector in zip(rows, embed_texts(http, texts)):
        row.embedding = vector
    return len(rows)
