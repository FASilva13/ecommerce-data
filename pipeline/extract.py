from google.cloud import bigquery
from config.settings import PROJECT_ID, DATASET, TABLE, SOURCE_TABLE

client = bigquery.Client()

def get_last_loaded_date():
    query = f"""
        SELECT MAX(created_at) as last_date
        FROM `{PROJECT_ID}.{DATASET}.{TABLE}`
    """
    try:
        df = client.query(query).to_dataframe()
        return df['last_date'][0]
    except:
        return None

def extract_data(last_date):
    if last_date:
        query = f"""
            SELECT *
            FROM `{SOURCE_TABLE}`
            WHERE created_at > TIMESTAMP('{last_date}')
        """
    else:
        query = f"""
            SELECT *
            FROM `{SOURCE_TABLE}`
        """

    df = client.query(query).to_dataframe()
    return df