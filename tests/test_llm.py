import httpx

from tenderradar.db.models import CompanyRow, TenderRow
from tenderradar.matching.llm import judge

ANSWER = '{"score": 82, "reasons": ["Bon secteur"], "red_flags": []}'


def fake(request: httpx.Request) -> httpx.Response:
    return httpx.Response(200, json={"choices": [{"message": {"content": ANSWER}}]})


def test_judge_reads_the_score() -> None:
    company = CompanyRow(
        name="Test company",
        services="Nettoyage de bureaux",
        regions=["FR1"],
        cpv_codes=[],
        certifications=[],
        excluded_words=[],
    )
    tender = TenderRow(
        title="Nettoyage", search_text="Nettoyage", buyer="Ville", places=["FR101"]
    )
    http = httpx.Client(transport=httpx.MockTransport(fake))
    verdict = judge(http, company, tender)
    assert verdict is not None
    assert verdict.score == 82
    assert verdict.reasons == ["Bon secteur"]
    assert verdict.red_flags == []
