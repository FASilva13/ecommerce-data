import socket

import pytest
from google.cloud import bigquery


def pytest_sessionstart(session):
    guard = pytest.MonkeyPatch()
    session.config._offline_guard = guard

    def forbidden(*args, **kwargs):
        pytest.fail(
            "Unit tests must not create a real BigQuery client or open a connection"
        )

    guard.setattr(bigquery, "Client", forbidden)
    guard.setattr(socket.socket, "connect", forbidden)
    guard.setattr(socket.socket, "connect_ex", forbidden)


def pytest_sessionfinish(session):
    session.config._offline_guard.undo()


@pytest.fixture
def environment(monkeypatch):
    values = {
        "BQ_PROJECT": "test-project",
        "BQ_LOCATION": "US",
        "BQ_RAW_DATASET": "raw_test",
        "BQ_ANALYTICS_DATASET": "analytics_test",
        "BQ_SOURCE_PROJECT": "bigquery-public-data",
        "BQ_SOURCE_DATASET": "thelook_ecommerce",
    }
    for name, value in values.items():
        monkeypatch.setenv(name, value)
    return values
