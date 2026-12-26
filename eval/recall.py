import json
from pathlib import Path

from sqlalchemy import select

from tenderradar.db.models import CompanyRow, TenderRow
from tenderradar.db.session import SessionLocal
from tenderradar.matching.retrieval import candidates

CUTOFFS = [20, 50, 100, 200]

def main()->None:
    labels = json.loads(Path("eval/labels.json").read_text(encoding="utf-8"))
    res=[]
    wanted = {
        (row["company"], row["source"], row["source_id"])
        for row in labels
        if row["fits"]
    }

    with SessionLocal() as session:
        for company in session.scalars(select(CompanyRow)):
            good = {key for key in wanted if key[0] == company.name}
            if not good:
                continue
            print(f"{company.name} ({len(good)} labelled fits)")
            for n in CUTOFFS:
                tenders = (
                    session.get(TenderRow, i) for i in candidates(session, company, n)
                )
                found = {(company.name, t.source, t.source_id) for t in tenders}
                kept=len(good & found)
                print(f"  recall@{n:>3} = {kept / len(good):.0%}")
if __name__=="__main__":
    main()






