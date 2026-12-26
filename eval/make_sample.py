import json
from pathlib import Path

from sqlalchemy import func, select

from tenderradar.db.models import CompanyRow, TenderRow
from tenderradar.db.session import SessionLocal
from tenderradar.matching.retrieval import candidates, open_conditions

OUT = Path("eval/labels.json")


def main() -> None:
    rows = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else []
    known = {(row["company"], row["source"], row["source_id"]) for row in rows}
    with SessionLocal() as session:
        for company in session.scalars(select(CompanyRow)):
            ids = candidates(session, company, 20)
            extras = session.scalars(
                select(TenderRow.id)
                .where(*open_conditions())
                .order_by(func.random())
                .limit(0 if known else 10)
            )
            for tender_id in dict.fromkeys([*ids, *extras]):
                tender = session.get(TenderRow, tender_id)
                if (company.name, tender.source, tender.source_id) in known:
                    continue
                rows.append(
                    {
                        "company": company.name,
                        "source": tender.source,
                        "source_id": tender.source_id,
                        "title": tender.title,
                        "url": tender.url,
                        "fits": None,
                    }
                )
    OUT.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    to_label = sum(row["fits"] is None for row in rows)
    print(f"{to_label} rows to label in {OUT}")


if __name__ == "__main__":
    main()
