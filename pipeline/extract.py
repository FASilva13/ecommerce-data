from google.cloud import bigquery
from config.settings import PROJECT_ID, DATASET, TABLE, SOURCE_TABLE

client = bigquery.Client()


def get_last_date():
    """Busca apenas a data da última carga para servir de âncora."""
    query = f"SELECT MAX(created_at) as last_date FROM `{PROJECT_ID}.{DATASET}.{TABLE}`"
    try:
        query_job = client.query(query)
        result = query_job.to_dataframe()
        return result['last_date'][0] if not result.empty else None
    except Exception as e:
        print(f"Aviso: Tabela de destino não encontrada ou vazia: {e}")
        return None


def extract_data(last_date):
    if last_date:
        # A lógica do NOT IN garante que não pegamos o que já foi inserido no mesmo segundo
        where_clause = f"""
        WHERE created_at >= TIMESTAMP('{last_date}') 
        AND order_id NOT IN (
            SELECT order_id 
            FROM `{PROJECT_ID}.{DATASET}.{TABLE}` 
            WHERE created_at >= TIMESTAMP('{last_date}')
        )
        """
    else:
        where_clause = ""

    query = f"""
    SELECT * FROM `{SOURCE_TABLE}`
    {where_clause}
    """

    return client.query(query).to_dataframe()
