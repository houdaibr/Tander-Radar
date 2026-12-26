from datetime import UTC, date, datetime, timedelta

from sqlalchemy.orm import Session

from tenderradar.db.models import CompanyRow, TenderRow
from tenderradar.matching.retrieval import candidates


def save_company(
    session: Session, regions: list[str], works_remotely: bool = False
) -> CompanyRow:
    company = CompanyRow(
        name="Test company",
        services="Nettoyage de bureaux",
        regions=regions,
        cpv_codes=["90910000"],
        certifications=[],
        excluded_words=[],
        works_remotely=works_remotely,
    )
    session.add(company)
    session.flush()
    return company


def save_tenders(session, place: str, count: int) -> None:
    for number in range(count):
        session.add(
            TenderRow(
                source="boamp",
                source_id=f"{place}-{number}",
                title="Nettoyage",
                buyer="Ville de Test",
                notice_type="APPEL_OFFRE",
                published_on=date(2026, 12, 1),
                url="https://example.test",
                deadline=datetime.now(UTC) + timedelta(days=10),
                places=[place],
                cpv_codes=["90910000"],
                linked_ids=[],
                raw={},
            )
        )
    session.flush()


def count_in_paris(session: Session, company: CompanyRow) -> int:
    ids = candidates(session, company, 10)
    assert len(set(ids)) == 10
    return sum(session.get_one(TenderRow, i).places == ["FR101"] for i in ids)


def test_a_company_that_works_on_site_gets_4_local_tenders_in_10(
    session: Session,
) -> None:
    company = save_company(session, ["FR1"], False)
    save_tenders(session, "FRK26", 10)

    save_tenders(session, "FR101", 10)
    counts = count_in_paris(session, company)
    assert counts == 4


def test_a_remote_company_gets_2_local_tenders_in_10(session: Session) -> None:
    company = save_company(session, ["FR1"], True)
    save_tenders(session, "FRK26", 10)

    save_tenders(session, "FR101", 10)
    counts = count_in_paris(session, company)
    assert counts == 2


def test_other_regions_fill_the_empty_local_places(session: Session) -> None:
    company = save_company(session, ["FR1"], False)
    save_tenders(session, "FRK26", 10)

    save_tenders(session, "FR101", 2)
    counts = count_in_paris(session, company)
    assert counts == 2


def test_a_company_without_regions_searches_everywhere(session: Session) -> None:
    company = save_company(session, [], False)
    save_tenders(session, "FRK26", 10)

    save_tenders(session, "FR101", 2)
    counts = count_in_paris(session, company)
    assert counts == 0
