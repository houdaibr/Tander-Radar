import pytest
from starlette.testclient import TestClient

from tenderradar.api.main import app


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)
