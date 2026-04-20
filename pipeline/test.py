from google.cloud import bigquery

client = bigquery.Client()

query = """
SELECT COUNT(*) as total
FROM `bigquery-public-data.thelook_ecommerce.orders`
"""

df = client.query(query).to_dataframe()
print(df)