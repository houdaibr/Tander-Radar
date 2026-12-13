import httpx
import pytest
from tenacity import wait_none

from tenderradar.collector.retry import send_with_retry


def fake_client(statuses: list[int]) -> tuple[httpx.Client, list[httpx.Request]]:
    calls: list[httpx.Request] = []

    def fake_server(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        return httpx.Response(statuses[len(calls) - 1])

    return httpx.Client(transport=httpx.MockTransport(fake_server)), calls


no_wait = send_with_retry.retry_with(wait=wait_none())


def test_retries_a_server_error_then_succeeds() -> None:
    http, calls = fake_client([503, 200])
    request = http.build_request("GET", "https://example.test")
    response = no_wait(http, request)
    assert response.status_code == 200
    assert len(calls) == 2


def test_does_not_retry_a_client_error() -> None:

    http, calls = fake_client([400])
    request = http.build_request("GET", "https://example.test")
    with pytest.raises(httpx.HTTPStatusError):
        no_wait(http, request)
    assert len(calls) == 1


def test_gives_up_after_4_tries() -> None:
    http, calls = fake_client([500, 500, 500, 500])
    request = http.build_request("GET", "https://example.test")
    with pytest.raises(httpx.HTTPStatusError):
        no_wait(http, request)
    assert len(calls) == 4
