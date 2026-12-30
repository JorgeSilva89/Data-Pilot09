
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

ARQUIVO_ORIGINAL = BASE_DIR / "data" / "sales.csv"
PASTA_DESTINO = BASE_DIR / "data_processed"
ARQUIVO_LIMPO = PASTA_DESTINO / "sales_clean.csv"


def preparar_dados():

    df = pd.read_csv(ARQUIVO_ORIGINAL)

    df["data"] = pd.to_datetime(df["data"])

    df["status"] = df["status"].str.strip().str.lower()

    df = df.drop_duplicates()

    df["receita"] = df["quantidade"] * df["preco_unitario"]

    PASTA_DESTINO.mkdir(parents=True, exist_ok=True)

    df.to_csv(
        ARQUIVO_LIMPO,
        sep=";",
        decimal=",",
        index=False
    )

    print("Preparação dos dados concluída!")
    print(f"Total de registros: {len(df)}")
    print(f"Arquivo salvo em: {ARQUIVO_LIMPO}")


if __name__ == "__main__":
    preparar_dados()
