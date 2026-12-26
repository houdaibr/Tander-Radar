import logging
import time
from collections.abc import Callable, Iterator
from datetime import date, timedelta
from itertools import batched
from typing import Any

import httpx

from tenderradar.collector import boamp, ted
from tenderradar.db.checkpoint_repository import get_checkpoint, save_checkpoint
from tenderradar.db.duplicates import mark_duplicates
from tenderradar.db.session import SessionLocal
from tenderradar.db.tender_repository import upsert_tenders
from tenderradar.domain.tender import Tender

log = logging.getLogger(__name__)
FIRST_RUN_DAYS = 7
BATCH_SIZE = 500
Fetch = Callable[[date], Iterator[dict[str, Any]]]
ToTender = Callable[[dict[str, Any]], Tender]


def collect(source: str, fetch: Fetch, to_tender: ToTender) -> None:
    started = time.monotonic()
    inserted = updated = 0
    last_day: date | None = None
    with SessionLocal() as session:
        since = get_checkpoint(session, source) or date.today() - timedelta(
            days=FIRST_RUN_DAYS
        )
        for batch in batched(fetch(since), BATCH_SIZE):
            tenders = [to_tender(record) for record in batch]
            new, changed = upsert_tenders(session, tenders)
            inserted += new
            updated += changed
            newest = max(t.published_on for t in tenders)
            last_day = max(last_day, newest) if last_day else newest

        if last_day:
            save_checkpoint(session, source, last_day)
        session.commit()
    log.info(
        "%s: since %s, %d inserted, %d updated, %.1fs",
        source,
        since,
        inserted,
        updated,
        time.monotonic() - started,
    )


def main() -> None:
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s"
    )
    with httpx.Client(timeout=30) as http:
        collect("boamp", boamp.BoampClient(http).fetch_since, boamp.to_tender)
        collect("ted", ted.TedClient(http).fetch_since, ted.to_tender)
    with SessionLocal() as session:
        log.info("duplicates: %d marked", mark_duplicates(session))
        session.commit()
