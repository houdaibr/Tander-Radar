from datetime import UTC, date, datetime, timedelta

from sqlalchemy.orm import Session
from starlette.testclient import TestClient

from tenderradar.db.models import TenderRow


def save(
    session: Session,
    title: str,
    days_left: int | None = 10,
    notice_type: str = "APPEL_OFFRE",
    places: list[str] | None = None,
) -> int:

    deadline = datetime.now(UTC) + timedelta(days=days_left) if days_left else None

    row = TenderRow(
        source="boamp",
        source_id=title,
        title=title,
        buyer="Ville de Test",
        notice_type=notice_type,
        published_on=date(2026, 12, 1),
        url="https://example.test",
        deadline=deadline,
        places=places or ["FR101"],
        cpv_codes=[],
        linked_ids=[],
        raw={"secret": "big record"},
    )
    session.add(row)
    session.flush()
    return row.id


def titles(client: TestClient, query="") -> list[str]:
    response = client.get(f"/tenders{query}")
    assert response.status_code == 200

    return [item["title"] for item in response.json()["items"]]


def test_list_shows_closest_deadline_first(
    client: TestClient, session: Session
) -> None:
    save(session, "Earliest appel d'offre", 3)
    save(session, "farest appel d'offre", 7)
    save(session, "no deadline", days_left=None)
    answers = titles(client)
    assert answers == ["Earliest appel d'offre", "farest appel d'offre", "no deadline"]


def test_list_hides_closed_tenders_and_award_results(
    client: TestClient, session: Session
) -> None:
    save(session, "open")
    save(session, "ted open", notice_type="cn-standard")
    save(session, "closed", days_left=-2)
    save(session, "award", notice_type="ATTRIBUTION")
    answers = titles(client)
    assert answers == ["open", "ted open"]


def test_list_filters_by_region_department_or_all_france(
    client: TestClient, session: Session
) -> None:

    save(session, "Toulouse", places=["FRJ23"])
    save(session, "Montpellier", places=["FRJ13"])
    save(session, "Paris", places=["FR101", "FRA"])
    save(session, "France", places=["FRA"])
    save(session, "Unknown", places=["FRZZZ", "FRA"])
    everywhere = ["France", "Unknown"]

    assert titles(client, "?place=FRJ") == ["Toulouse", "Montpellier", *everywhere]
    assert titles(client, "?place=FRJ23") == ["Toulouse", *everywhere]


def test_list_filters_by_deadline(client: TestClient, session: Session) -> None:
    save(session, "invalid", 3)
    save(session, "valid", 12)
    in_ten_days = date.today() + timedelta(days=10)
    answers = titles(client, f"?deadline_after={in_ten_days}")
    assert answers == ["valid"]
    save(session, "no deadline", days_left=None)
    answers2 = titles(client, f"?deadline_after={in_ten_days}")

    assert answers2 == ["valid", "no deadline"]


def test_list_returns_one_page_and_the_total(
    client: TestClient, session: Session
) -> None:

    for day in 1, 2, 3:
        save(session, f"day {day}", days_left=day)
    body = client.get("/tenders?page=2&size=2").json()
    assert body["total"] == 3
    assert [item["title"] for item in body["items"]] == ["day 3"]


# - `test_list_refuses_a_page_that_is_too_big`: **validation**. `size=101` → 422.


def test_list_refuses_a_page_that_is_too_big(client: TestClient) -> None:

    assert client.get("/tenders?size=200").status_code == 422


def test_detail_returns_the_tender_without_raw(
    client: TestClient, session: Session
) -> None:
    tender_id = save(session, "Toulouse")

    response = client.get(f"/tenders/{tender_id}")

    assert response.status_code == 200
    assert response.json()["source_id"] == "Toulouse"
    assert "raw" not in response.json()


def test_detail_of_an_unknown_tender_is_404(
    client: TestClient, session: Session
) -> None:
    assert client.get("/tenders/0").status_code == 404
