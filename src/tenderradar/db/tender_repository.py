from dataclasses import asdict

from sqlalchemy import Boolean, func, literal_column
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from tenderradar.db.models import TenderRow
from tenderradar.domain.tender import Tender


def upsert_tenders(session: Session, tenders: list[Tender]) -> tuple[int, int]:
    unique = {(t.source, t.source_id): t for t in tenders}
    rows = [asdict(t) for t in unique.values()]
    if not rows:
        return 0, 0

    statement = insert(TenderRow).values(rows)
    columns_to_update = {
        name: statement.excluded[name]
        for name in rows[0]
        if name not in ("source", "source_id")
    }
    upsert = statement.on_conflict_do_update(
        index_elements=["source", "source_id"],
        set_={**columns_to_update, "updated_at": func.now()},
    ).returning(literal_column("xmax = 0", Boolean))

    was_inserted = session.scalars(upsert).all()
    inserted = sum(was_inserted)
    return inserted, len(was_inserted) - inserted
