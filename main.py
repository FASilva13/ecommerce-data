from pipeline.extract import extract_data
from pipeline.transform import transform
from pipeline.load import load_data
from pipeline.extract import get_last_loaded_date

def run():
    print("Iniciando carregamento de dados...")
    last_date = get_last_loaded_date()
    df = extract_data(last_date)
    if df.empty:
        print("Sem novos dados para atualização")
        return

    df = transform(df)
    load_data(df)

    print(f"{len(df)} de registros carregados na tabela")

if __name__ == "__main__":
    run()