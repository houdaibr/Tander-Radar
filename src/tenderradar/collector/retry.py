import logging

import httpx
from tenacity import (
    before_sleep_log,
    retry,
    retry_if_exception,
    stop_after_attempt,
    wait_exponential_jitter,
)

log = logging.getLogger(__name__)


def is_temporary(error: BaseException) -> bool:
    if isinstance(error, httpx.TransportError):
        return True

    return (
        isinstance(error, httpx.HTTPStatusError)
        and (error.response.status_code == 429
        or error.response.status_code >= 500)
    )


@retry(
    retry=retry_if_exception(is_temporary),
    stop=stop_after_attempt(4),
    wait=wait_exponential_jitter(multiplier=5, max=60),
    before_sleep=before_sleep_log(log, logging.WARNING),
    reraise=True,
)
def send_with_retry(http: httpx.Client, request: httpx.Request) -> httpx.Response:
    response = http.send(request)
    response.raise_for_status()
    return response
