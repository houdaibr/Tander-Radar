from datetime import UTC, date, datetime

from sqlalchemy.orm import Session

from tenderradar.db.duplicates import mark_duplicates
from tenderradar.db.models import TenderRow

DEADLINE = datetime(2027, 1, 15, 12, 0, tzinfo=UTC)


def save(session: Session, source: str, title: str, buyer: str) -> TenderRow:
    row = TenderRow(
        source=source,
        source_id=f"{source}-{title}",
        title=title,
        buyer=buyer,
        notice_type="APPEL_OFFRE" if source == "boamp" else "cn-standard",
        published_on=date(2026, 12, 1),
        url="https://example.test",
        deadline=DEADLINE,
        places=["FRJ23"],
        cpv_codes=[],
        linked_ids=[],
        raw={},
    )
    session.add(row)
    session.flush()
    return row


def test_a_ted_twin_points_to_its_boamp_notice(session: Session) -> None:
    ted = save(session, source="ted", title="IR", buyer="Airbus")
    boamp = save(session, source="boamp", title="IR", buyer="Airbus")
    res = mark_duplicates(session)
    assert res == 1
    session.refresh(ted)
    assert ted.duplicate_of == boamp.id


def test_a_different_tender_is_not_a_duplicate(session: Session) -> None:
    ted = save(session, source="ted", title="IT", buyer="Capgeimini")
    save(session, source="boamp", title="Space", buyer="Airbus")
    res = mark_duplicates(session)
    assert res == 0
    session.refresh(ted)
    assert ted.duplicate_of is None
