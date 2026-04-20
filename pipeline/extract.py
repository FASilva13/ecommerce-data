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
    """
    Busca novos registros com uma janela de segurança de 3 dias
    para garantir que IDs deletados ou atrasados sejam capturados.
    """
    # Se não houver data (primeira carga), traz tudo.
    # Se houver, retrocede 3 dias para cobrir "buracos".
    if last_date:
        lookback_clause = f"""
        WHERE created_at >= TIMESTAMP_SUB(TIMESTAMP('{last_date}'), INTERVAL 3 DAY)
        AND order_id NOT IN (
            SELECT order_id 
            FROM `{PROJECT_ID}.{DATASET}.{TABLE}`
            WHERE created_at >= TIMESTAMP_SUB(TIMESTAMP('{last_date}'), INTERVAL 3 DAY)
        )
        """
    else:
        lookback_clause = ""

    query = f"""
    SELECT * FROM `{SOURCE_TABLE}`
    {lookback_clause}
    """

    return client.query(query).to_dataframe()
