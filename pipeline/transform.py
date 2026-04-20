from datetime import datetime

def transform(df):
    df['ingestion_date'] = datetime.utcnow()

    df = df.drop_duplicates()

    return df