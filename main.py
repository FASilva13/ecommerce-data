from pipeline.extract import extract_data, get_last_loaded_date
from pipeline.transform import transform
from pipeline.load import load_data
from pipeline.run_sql import run_sql_file


def run():
    print("Iniciando carregamento de dados...")
    last_date = get_last_loaded_date()
    df = extract_data(last_date)
    if df.empty:
        print("Sem novos dados para atualização")
    else:
        df = transform(df)
        load_data(df)
        print(f"{len(df)} de registros carregados na tabela")

    sql_files = [
        "sql/analytics/fct_order_items.sql"
    ]
    for file in sql_files:
        run_sql_file(file)

if __name__ == "__main__":
    run()