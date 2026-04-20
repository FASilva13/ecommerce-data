from google.cloud import bigquery

client = bigquery.Client()

def run_sql_file(file_path):
    with open(file_path, "r") as file:
        query = file.read()

    job = client.query(query)
    job.result()

    print(f"Executado: {file_path}")