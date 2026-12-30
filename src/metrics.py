
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

ARQUIVO_DADOS = BASE_DIR / "data_processed" / "sales_clean.csv"


def carregar_dados():
    return pd.read_csv(
        ARQUIVO_DADOS,
        sep=";",
        decimal=","
    )


def calcular_receita_total(df):
    pedidos = df[df["status"] == "concluido"]
    return pedidos["receita"].sum()


def calcular_pedidos_concluidos(df):
    pedidos = df[df["status"] == "concluido"]
    return pedidos["pedido_id"].nunique()


def calcular_ticket_medio(df):
    receita = calcular_receita_total(df)
    pedidos = calcular_pedidos_concluidos(df)

    if pedidos == 0:
        return 0

    return receita / pedidos


def calcular_clientes_unicos(df):
    pedidos = df[df["status"] == "concluido"]
    return pedidos["cliente_id"].nunique()


def calcular_taxa_cancelamento(df):
    total_pedidos = df["pedido_id"].nunique()

    pedidos_cancelados = df[
        df["status"] == "cancelado"
    ]["pedido_id"].nunique()

    if total_pedidos == 0:
        return 0

    return (pedidos_cancelados / total_pedidos) * 100


def calcular_receita_media_por_cliente(df):
    receita = calcular_receita_total(df)
    clientes = calcular_clientes_unicos(df)

    if clientes == 0:
        return 0

    return receita / clientes


if __name__ == "__main__":

    df = carregar_dados()

    print(f"Receita total: R$ {calcular_receita_total(df):,.2f}")
    print(f"Pedidos concluídos: {calcular_pedidos_concluidos(df)}")
    print(f"Ticket médio: R$ {calcular_ticket_medio(df):,.2f}")
    print(f"Clientes únicos: {calcular_clientes_unicos(df)}")
    print(f"Taxa de cancelamento: {calcular_taxa_cancelamento(df):.2f}%")
    print(f"Receita média por cliente: R$ {calcular_receita_media_por_cliente(df):,.2f}")
