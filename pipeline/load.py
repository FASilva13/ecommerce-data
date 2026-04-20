from google.cloud import bigquery
from config.settings import PROJECT_ID, DATASET, TABLE

client = bigquery.Client()

def load_data(df):
    table_id = f"{PROJECT_ID}.{DATASET}.{TABLE}"

    job_config = bigquery.LoadJobConfig(
        write_disposition="WRITE_APPEND"
    )

    job = client.load_table_from_dataframe(
        df,
        table_id,
        job_config=job_config
    )

    job.result()