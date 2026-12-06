import pytest

from config.settings import Settings


def test_reads_environment(environment, monkeypatch):
    monkeypatch.delenv("BQ_SOURCE_PROJECT")
    monkeypatch.delenv("BQ_SOURCE_DATASET")
    settings = Settings.from_env()
    assert settings.raw_orders == "test-project.raw_test.orders"
    assert settings.fact_order_items == "test-project.analytics_test.fct_order_items"
    assert settings.source("orders") == "bigquery-public-data.thelook_ecommerce.orders"


@pytest.mark.parametrize(
    ("variable", "value"),
    [
        ("BQ_PROJECT", None),
        ("BQ_LOCATION", ""),
        ("BQ_RAW_DATASET", "raw` ; drop table"),
    ],
)
def test_invalid_setting(environment, monkeypatch, variable, value):
    if value is None:
        monkeypatch.delenv(variable)
    else:
        monkeypatch.setenv(variable, value)
    with pytest.raises(ValueError, match=variable) as error:
        Settings.from_env()
    assert str(error.value) == f"Variável ausente ou inválida: {variable}"
