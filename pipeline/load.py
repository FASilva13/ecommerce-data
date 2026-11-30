from google.cloud import bigquery

ORDER_COLUMNS = (
    "order_id",
    "user_id",
    "status",
    "gender",
    "created_at",
    "returned_at",
    "shipped_at",
    "delivered_at",
    "num_of_item",
)


def load_orders(client, settings, last_date):
    columns = ", ".join(ORDER_COLUMNS)
    if last_date is None:
        client.query(f"""
            CREATE TABLE IF NOT EXISTS `{settings.raw_orders}` AS
            SELECT {columns}, CURRENT_TIMESTAMP() AS ingestion_date
            FROM `{settings.source("orders")}`
            WHERE FALSE
        """).result()

    schema = client.get_table(settings.raw_orders).schema
    ingestion_type = next(
        (field.field_type for field in schema if field.name == "ingestion_date"), None
    )
    ingestion_clock = {
        "DATETIME": "CURRENT_DATETIME('UTC')",
        "TIMESTAMP": "CURRENT_TIMESTAMP()",
    }.get(ingestion_type)
    if ingestion_clock is None:
        raise ValueError("raw.orders ingestion_date requires DATETIME or TIMESTAMP")

    selection = ", ".join(f"source.{column}" for column in ORDER_COLUMNS)
    window_filter = ""
    parameters = []
    if last_date is not None:
        window_filter = "WHERE created_at >= TIMESTAMP_SUB(@last_date, INTERVAL 3 DAY)"
        parameters.append(
            bigquery.ScalarQueryParameter("last_date", "TIMESTAMP", last_date)
        )

    job = client.query(
        f"""
        MERGE `{settings.raw_orders}` AS target
        USING (
            SELECT {columns}
            FROM `{settings.source("orders")}`
            {window_filter}
            QUALIFY ROW_NUMBER() OVER (
                PARTITION BY order_id
                ORDER BY created_at DESC, TO_JSON_STRING(STRUCT({columns})) DESC
            ) = 1
        ) AS source
        ON target.order_id = source.order_id
        WHEN NOT MATCHED AND source.order_id IS NOT NULL THEN
            INSERT ({columns}, ingestion_date)
            VALUES ({selection}, {ingestion_clock})
        """,
        job_config=bigquery.QueryJobConfig(query_parameters=parameters),
    )
    job.result()
