from sqlalchemy import func, select
from sqlalchemy.orm import Session

from tenderradar.db.demo_companies import save_demo_companies
from tenderradar.db.models import CompanyRow


def test_saving_the_demo_companies_twice_keeps_3_rows(session: Session):
    save_demo_companies(session)
    save_demo_companies(session)
    assert session.scalars(select(func.count()).select_from(CompanyRow)).one() == 3
