import json
import logging
import traceback

from contextlib import contextmanager
from time import perf_counter
from uuid import uuid4

from google.cloud import bigquery

from config.settings import Settings
from pipeline.extract import get_last_date
from pipeline.load import load_orders
from pipeline.run_sql import build_fact

LOGGER = logging.getLogger(__name__)


@contextmanager
def log_step(run_id, stage):
    started = perf_counter()
    status = "success"
    error_type = None
    try:
        yield
    except Exception as error:
        status = "failure"
        error_type = type(error).__name__
        raise
    finally:
        event = {
            "run_id": run_id,
            "stage": stage,
            "duration_ms": round((perf_counter() - started) * 1000),
            "status": status,
        }
        if error_type:
            event["error_type"] = error_type 
            print(traceback.format_exc().capitalize())
        LOGGER.log(
            logging.ERROR if status == "failure" else logging.INFO, json.dumps(event)
        )


def run():

    run_id = uuid4().hex
    with log_step(run_id, "configuration"):
        settings = Settings.from_env()

    with log_step(run_id, "client"):
        client = bigquery.Client(project=settings.project, location=settings.location)

    with log_step(run_id, "watermark"):
        last_date = get_last_date(client, settings)

    with log_step(run_id, "ingestion"):
        load_orders(client, settings, last_date)

    with log_step(run_id, "analytics"):
        build_fact(client, settings)


def main():
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    try:
        run()
    except Exception:
        # The failing stage already recorded sanitized diagnostics.
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
