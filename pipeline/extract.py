from google.api_core.exceptions import NotFound


def get_last_date(client, settings):
    """Return the latest creation time or None for an absent/empty destination."""
    try:
        client.get_table(settings.raw_orders)
    except NotFound:
        client.get_dataset(f"{settings.project}.{settings.raw_dataset}")
        return None

    job = client.query(
        f"SELECT MAX(created_at) AS last_date FROM `{settings.raw_orders}`"
    )
    return next(iter(job.result())).last_date
