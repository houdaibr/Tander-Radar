from sqlalchemy import update, func
from sqlalchemy.orm import Session, aliased

from tenderradar.db.models import TenderRow

MIN_SIMILARITY = 0.4

def mark_duplicates(session:Session) -> int:
    boamp = aliased(TenderRow)
    statement=(update(TenderRow).where(TenderRow.source=="ted" ,
                                      TenderRow.notice_type.startswith("cn"),
                                      boamp.source == "boamp",
                                      boamp.notice_type == "APPEL_OFFRE",
                                      func.date(TenderRow.deadline) == func.date(boamp.deadline),
                                      func.similarity(TenderRow.buyer, boamp.buyer) > MIN_SIMILARITY,
                                      func.similarity(TenderRow.title, boamp.title) > MIN_SIMILARITY).values(duplicate_of=boamp.id)
                                        .returning(TenderRow.id))
    return len(session.scalars(statement).all())