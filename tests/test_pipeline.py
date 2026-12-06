import importlib
import json
from datetime import datetime, timezone
from unittest.mock import Mock

import pytest
from google.api_core.exceptions import Forbidden, NotFound, ServiceUnavailable
from google.auth.exceptions import DefaultCredentialsError

import main
from config.settings import Settings
from pipeline.extract import get_last_date
from pipeline.load import load_orders


def test_imports_create_no_client():
    for module in (
        "config.settings",
        "pipeline.extract",
        "pipeline.load",
        "pipeline.run_sql",
        "main",
    ):
        importlib.reload(importlib.import_module(module))


def test_missing_table_is_bootstrap(environment):
    client = Mock()
    client.get_table.side_effect = NotFound("missing")
    assert get_last_date(client, Settings.from_env()) is None
    client.query.assert_not_called()


def test_missing_dataset_is_not_bootstrap(environment):
    client = Mock()
    client.get_table.side_effect = NotFound("missing table")
    client.get_dataset.side_effect = NotFound("missing dataset")
    with pytest.raises(NotFound, match="missing dataset"):
        get_last_date(client, Settings.from_env())
    client.query.assert_not_called()


@pytest.mark.parametrize(
    "error", [Forbidden, ServiceUnavailable, DefaultCredentialsError]
)
def test_metadata_errors_propagate(environment, error):
    client = Mock()
    client.get_table.side_effect = error("private backend detail")
    with pytest.raises(error):
        get_last_date(client, Settings.from_env())
    client.query.assert_not_called()


def test_existing_table_query_error_propagates(environment):
    client = Mock()
    client.query.return_value.result.side_effect = NotFound("table removed")
    with pytest.raises(NotFound):
        get_last_date(client, Settings.from_env())


@pytest.mark.parametrize(
    "watermark", [None, datetime(2026, 4, 20, tzinfo=timezone.utc)]
)
def test_existing_table_returns_watermark(environment, watermark):
    client = Mock()
    client.query.return_value.result.return_value = [Mock(last_date=watermark)]
    assert get_last_date(client, Settings.from_env()) == watermark


@pytest.mark.parametrize(
    ("field_type", "clock"),
    [("DATETIME", "CURRENT_DATETIME('UTC')"), ("TIMESTAMP", "CURRENT_TIMESTAMP()")],
)
def test_incremental_load_parameterizes_watermark(environment, field_type, clock):
    client = Mock()
    last_date = datetime(2026, 4, 20, tzinfo=timezone.utc)
    client.get_table.return_value.schema = [
        main.bigquery.SchemaField("ingestion_date", field_type)
    ]
    load_orders(client, Settings.from_env(), last_date)
    args, kwargs = client.query.call_args
    assert "MERGE" in args[0]
    assert "PARTITION BY order_id" in args[0]
    assert "@last_date" in args[0]
    assert clock in args[0]
    assert kwargs["job_config"].query_parameters[0].value == last_date
    client.query.return_value.result.assert_called_once()


def test_sql_failure_reaches_process_boundary(environment, monkeypatch, caplog):
    client = Mock()
    job = Mock()
    job.result.side_effect = ServiceUnavailable("sensitive payload")
    client.query.return_value = job
    monkeypatch.setattr(main.bigquery, "Client", lambda **kwargs: client)
    monkeypatch.setattr(main, "get_last_date", Mock(return_value=None))
    monkeypatch.setattr(main, "load_orders", Mock())
    with caplog.at_level("INFO"):
        assert main.main() == 1
    events = [json.loads(record.message) for record in caplog.records]
    assert events[-1]["stage"] == "analytics"
    assert events[-1]["status"] == "failure"
    assert events[-1]["error_type"] == "ServiceUnavailable"
    assert all(event["duration_ms"] >= 0 for event in events)
    assert len({event["run_id"] for event in events}) == 1
    assert "sensitive payload" not in caplog.text
    script = client.query.call_args.args[0]
    assert script.index("ASSERT") < script.index("CREATE OR REPLACE TABLE")
