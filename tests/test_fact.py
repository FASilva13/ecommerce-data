import sqlite3
from datetime import datetime

import pytest

from config.settings import Settings
from pipeline.run_sql import render_fact_query


@pytest.fixture
def fact_rows(environment):
    settings = Settings.from_env()
    orders = settings.raw_orders
    items = settings.source("order_items")
    products = settings.source("products")
    users = settings.source("users")

    with sqlite3.connect(":memory:") as connection:
        connection.row_factory = sqlite3.Row
        connection.create_function(
            "TIMESTAMP_DIFF",
            3,
            lambda end, start, _part: (
                int(
                    (
                        datetime.fromisoformat(end) - datetime.fromisoformat(start)
                    ).total_seconds()
                    / 86400
                )
                if end and start
                else None
            ),
        )
        connection.executescript(f"""
            CREATE TABLE `{orders}` (order_id INTEGER, status TEXT);
            INSERT INTO `{orders}` VALUES (10, 'Complete'), (99, 'Processing');

            CREATE TABLE `{items}` (
                id INTEGER, order_id INTEGER, user_id INTEGER, product_id INTEGER,
                created_at TEXT, shipped_at TEXT, delivered_at TEXT, status TEXT,
                sale_price REAL
            );
            INSERT INTO `{items}` VALUES
                (99, 10, 1, 1, '2026-04-01', NULL, '2026-04-03', 'Complete', 12.50),
                (11, 10, 1, 1, '2026-04-01', NULL, NULL, 'Returned', 7.25),
                (12, 99, 2, 2, '2026-04-02', NULL, NULL, 'Processing', 20.00),
                (13, 100, 1, 1, '2026-04-02', NULL, NULL, 'Processing', 9.00);

            CREATE TABLE `{products}` (id INTEGER, name TEXT, category TEXT, brand TEXT);
            INSERT INTO `{products}` VALUES (1, 'Produto A', 'Categoria A', 'Marca A');

            CREATE TABLE `{users}` (
                id INTEGER, first_name TEXT, last_name TEXT, gender TEXT, country TEXT
            );
            INSERT INTO `{users}` VALUES (1, 'Fixture', 'A', 'X', 'BR');
        """)
        # SQLite treats the date part as a string supplied to the local shim.
        query = render_fact_query(settings).replace(", DAY)", ", 'DAY')")
        return connection.execute(query).fetchall()


def test_grain_and_item_order_relationship(fact_rows):
    actual = {row["order_item_id"]: row["order_id"] for row in fact_rows}
    assert actual == {99: 10, 11: 10, 12: 99}
    assert len(fact_rows) == len(actual)


def test_quantity_and_amount_reconcile(fact_rows):
    assert len(fact_rows) == 3
    assert len({row["order_id"] for row in fact_rows}) == 2
    assert sum(row["sale_price"] for row in fact_rows) == pytest.approx(39.75)


def test_status_and_delivery_are_distinct(fact_rows):
    items = {row["order_item_id"]: row for row in fact_rows}
    assert items[11]["order_status"] == items[11]["status"] == "Complete"
    assert items[11]["item_status"] == "Returned"
    assert items[99]["delivery_days"] == 2
    assert items[11]["delivery_days"] is None
    assert items[12]["product_name"] is None
