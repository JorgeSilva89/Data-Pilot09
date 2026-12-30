
import pandas as pd


# ==========================================
# 1. TOTAL DE CLIENTES
# ==========================================

def calcular_total_clientes(clientes):
    return clientes.shape[0]


# ==========================================
# 2. MÉDIA DE PEDIDOS POR CLIENTE
# ==========================================

def calcular_media_pedidos(clientes):

    if calcular_total_clientes(clientes) == 0:
        return 0

    return clientes["pedidos"].mean()


# ==========================================
# 3. FATURAMENTO MÉDIO POR CLIENTE
# ==========================================

def calcular_faturamento_medio(clientes):

    if calcular_total_clientes(clientes) == 0:
        return 0

    return clientes["faturamento"].mean()


# ==========================================
# 4. DADOS CONSOLIDADOS DOS CLIENTES
# ==========================================

def calcular_dados_clientes(
    df,
    coluna_cliente="cliente_id",
    coluna_pedido="pedido_id"
):

    """
    Calcula os principais indicadores de cada cliente.
    Considera somente pedidos concluídos.
    """

    pedidos = df[
        df["status"] == "concluido"
    ].copy()

    # Remove clientes sem identificação
    pedidos = pedidos.dropna(
        subset=[coluna_cliente]
    )

    if pedidos.empty:

        return pd.DataFrame(
            columns=[
                "pedidos",
                "faturamento",
                "ticket_medio"
            ],
            index=pd.Index([], name=coluna_cliente)
        )

    # Agrupamento por cliente
    if coluna_pedido in pedidos.columns:

        clientes = pedidos.groupby(coluna_cliente).agg(
            pedidos=(coluna_pedido, "nunique"),
            faturamento=("receita", "sum")
        )

    else:

        clientes = pedidos.groupby(coluna_cliente).agg(
            pedidos=("receita", "size"),
            faturamento=("receita", "sum")
        )

    # Ticket médio
    clientes["ticket_medio"] = (
        clientes["faturamento"] /
        clientes["pedidos"].replace(0, pd.NA)
    )

    clientes["ticket_medio"] = (
        clientes["ticket_medio"].fillna(0)
    )

    # Ordena pelo maior faturamento
    clientes = clientes.sort_values(
        by="faturamento",
        ascending=False
    )

    return clientes


# ==========================================
# 5. EXIBIR TOP CLIENTES
# ==========================================

def exibir_top_clientes(clientes, quantidade=10):

    print("\n===== TOP CLIENTES =====\n")

    print(
        clientes.head(quantidade)
        .round(2)
        .to_string()
    )


# ==========================================
# 6. ANÁLISE DE CLIENTES POR CIDADE
# ==========================================

def analisar_clientes_por_cidade(df):

    pedidos = df[
        df["status"] == "concluido"
    ].copy()

    pedidos = pedidos.dropna(
        subset=["cidade", "cliente_id"]
    )

    clientes_cidade = pedidos.groupby("cidade").agg(
        clientes=("cliente_id", "nunique"),
        faturamento=("receita", "sum")
    )

    clientes_cidade["faturamento_medio"] = (
        clientes_cidade["faturamento"] /
        clientes_cidade["clientes"].replace(0, pd.NA)
    )

    clientes_cidade["faturamento_medio"] = (
        clientes_cidade["faturamento_medio"].fillna(0)
    )

    return clientes_cidade.sort_values(
        by="faturamento",
        ascending=False
    )
