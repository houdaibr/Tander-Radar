from datetime import UTC, date, datetime, timedelta

from sqlalchemy.orm import Session
from starlette.testclient import TestClient

from tenderradar.db.models import CompanyRow, MatchRow, TenderRow


def save_company(session: Session) -> int:
    company = CompanyRow(
        name="Test company",
        services="Nettoyage de bureaux",
        regions=["FR1"],
        cpv_codes=[],
        certifications=[],
        excluded_words=[],
    )
    session.add(company)
    session.flush()
    return company.id


def save_match(
    session: Session, company_id: int, title: str, score: int, days_left: int = 10
) -> None:
    tender = TenderRow(
        source="boamp",
        source_id=title,
        title=title,
        buyer="Ville de Test",
        notice_type="APPEL_OFFRE",
        published_on=date(2026, 12, 1),
        url="https://example.test",
        deadline=datetime.now(UTC) + timedelta(days=days_left),
        places=["FR101"],
        cpv_codes=[],
        linked_ids=[],
        raw={},
    )

    session.add(tender)
    session.flush()
    match = MatchRow(
        company_id=company_id,
        tender_id=tender.id,
        score=score,
        reasons=["Bon secteur"],
        red_flags=[],
    )

    session.add(match)
    session.flush()


def titles(client: TestClient, company_id: int) -> list[str]:
    response = client.get(f"/companies/{company_id}/matches")
    assert response.status_code == 200
    return [item["tender"]["title"] for item in response.json()["items"]]


def test_matches_come_best_score_first(client: TestClient, session: Session):
    company_id = save_company(session)
    save_match(session, company_id, "best", 80, 10)
    save_match(session, company_id, "mid", 60, 11)
    assert titles(client, company_id) == ["best", "mid"]


def test_matches_under_50_are_hidden(session: Session, client: TestClient):
    company_id = save_company(session)
    save_match(session, company_id, "hidden", 30, 10)
    save_match(session, company_id, "shown", 50, 11)
    assert titles(client, company_id) == ["shown"]


def test_matches_of_closed_tenders_are_hidden(session: Session, client: TestClient):

    company_id = save_company(session)
    save_match(session, company_id, "hidden", 30, -3)
    save_match(session, company_id, "shown", 50, 11)
    assert titles(client, company_id) == ["shown"]


def test_matches_of_an_unknown_company_is_404(session: Session, client: TestClient):
    assert client.get("/companies/0/matches").status_code == 404
