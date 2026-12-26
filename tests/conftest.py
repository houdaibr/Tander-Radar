from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete
from sqlalchemy.orm import Session

from tenderradar.api.main import app
from tenderradar.db.models import TenderRow, MatchRow, CompanyRow
from tenderradar.db.session import engine, get_session


@pytest.fixture
def session() -> Iterator[Session]:

    with engine.connect() as connection:
        transaction = connection.begin()
        with Session(bind=connection) as session:

            session.execute(delete(MatchRow))
            session.execute(delete(CompanyRow))
            session.execute(delete(TenderRow))
            yield session
        transaction.rollback()


@pytest.fixture
def client(session: Session) -> Iterator[TestClient]:
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app)
    app.dependency_overrides.clear()
