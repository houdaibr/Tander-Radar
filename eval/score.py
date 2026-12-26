import json
from pathlib import Path

from sqlalchemy import select

from tenderradar.db.models import CompanyRow, MatchRow, TenderRow
from tenderradar.db.session import SessionLocal


def main() -> None:
    wanted = 0  # you said yes
    shown = 0  # the AI said yes
    right = 0  # both said yes
    labels = json.loads(Path("eval/labels.json").read_text(encoding="utf-8"))

    with SessionLocal() as session:
        for label in labels:
            company = session.scalars(
                select(CompanyRow).where(CompanyRow.name == label["company"])
            ).one()
            tender = session.scalars(
                select(TenderRow).where(
                    TenderRow.source == label["source"],
                    TenderRow.source_id == label["source_id"],
                )
            ).one()
            match = session.scalars(
                select(MatchRow).where(
                    MatchRow.company_id == company.id,
                    MatchRow.tender_id == tender.id,
                )
            ).one_or_none()

            if label["fits"]:
                wanted += 1
            if match is not None and match.score >= 50:
                shown += 1
                if label["fits"]:
                    right += 1

    precision = right / shown
    recall = right / wanted
    print(f"precision = {precision:.0%}  ({right}/{shown})")
    print(f"recall    = {recall:.0%}  ({right}/{wanted})")


if __name__ == "__main__":
    main()
