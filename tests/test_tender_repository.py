from datetime import date

from sqlalchemy import select

from tenderradar.db.models import TenderRow
from tenderradar.db.tender_repository import upsert_tenders
from tenderradar.domain.tender import Tender


# > - `test_upsert_inserts_then_updates_the_same_row(session)`: **insert, then update**.
# Upsert the tender → `(1, 0)`; upsert it again with a new title → `(0, 1)`;
# the table has 1 row, with the new title.
def make_tender(title: str) -> Tender:
    return Tender(
        source="boamp",
        source_id="TEST-1",
        title=title,
        buyer="Ville de Test",
        notice_type="APPEL_OFFRE",
        published_on=date(2026, 11, 27),
        url="https://example.test/1",
    )


def test_upsert_inserts_then_updates_the_same_row(session) -> None:
    assert upsert_tenders(session, [make_tender("Old title")]) == (1, 0)
    assert upsert_tenders(session, [make_tender("New title")]) == (0, 1)

    rows = session.scalars(
        select(TenderRow).where(TenderRow.source_id == "TEST-1")
    ).all()
    assert len(rows) == 1
    assert rows[0].title == "New title"
