from datetime import date

from sqlalchemy.orm import Session

from tenderradar.db.models import CheckpointRow


def get_checkpoint(session, source) -> date | None:
    row = session.get(CheckpointRow, source)
    return row.last_published_on if row else None


def save_checkpoint(session: Session, source: str, day: date) -> None:
    session.merge(CheckpointRow(source=source, last_published_on=day))
