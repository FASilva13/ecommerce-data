from pathlib import Path
from string import Template

FACT_SQL = (
    Path(__file__).resolve().parents[1] / "sql" / "analytics" / "fct_order_items.sql"
)


def render_fact_query(settings):
    return (
        Template(FACT_SQL.read_text(encoding="utf-8"))
        .substitute(
            raw_orders=settings.raw_orders,
            order_items=settings.source("order_items"),
            products=settings.source("products"),
            users=settings.source("users"),
        )
        .strip()
    )


def build_fact(client, settings):
    query = render_fact_query(settings)
    client.query(f"""
        CREATE TEMP TABLE candidate AS
        {query};

        ASSERT (
            SELECT COUNT(*) = COUNT(DISTINCT order_item_id) FROM candidate
        ) AS 'order_item_id must be unique and non-null';

        CREATE OR REPLACE TABLE `{settings.fact_order_items}` AS
        SELECT * FROM candidate;
    """).result()
