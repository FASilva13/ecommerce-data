from pipeline.extract import extract_data, get_last_date  # Ajustado o nome aqui
from pipeline.transform import transform
from pipeline.load import load_data
from pipeline.run_sql import run_sql_file


def run():
    print("--- Iniciando ETL ---")

    # 1. Busca o ponto de partida (última data na tabela de destino)
    last_date = get_last_date()

    if last_date:
        print(f"Buscando novos registros a partir de: {last_date}")
    else:
        print("Tabela de destino vazia. Iniciando carga histórica total.")

    # 2. Extração (já com a lógica de filtrar IDs existentes se houver last_date)
    df = extract_data(last_date)

    if df is None or df.empty:
        print("Sem novos dados para processar.")
    else:
        print(f"{len(df)} novos registros encontrados. Iniciando Transformação...")

        # 3. Transformação
        df_transformed = transform(df)

        # 4. Carga
        load_data(df_transformed)
        print(f"{len(df_transformed)} registros carregados com sucesso!")

    # 5. Processamento Analytics (Modelagem SQL)
    print("--- Executando Modelagem SQL ---")
    sql_files = [
        "sql/analytics/fct_order_items.sql"
    ]
    for file in sql_files:
        try:
            run_sql_file(file)
            print(f"✔️ {file} executado.")
        except Exception as e:
            print(f"❌ Erro ao executar {file}: {e}")


if __name__ == "__main__":
    run()