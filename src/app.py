from customers import (
    calcular_dados_clientes,
    calcular_total_clientes,
    calcular_media_pedidos,
    calcular_faturamento_medio,
    analisar_clientes_por_cidade
)
import streamlit as st
import pandas as pd
import plotly.express as px
import unicodedata

from pathlib import Path


# ==========================================
# 1. CONFIGURAÇÃO
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

ARQUIVO_DADOS = (
    BASE_DIR / "data_processed" / "sales_clean.csv"
)

st.set_page_config(
    page_title="Data Pilot | Análise de Vendas",
    page_icon="📊",
    layout="wide"
)


# ==========================================
# 2. INTEGRAÇÃO COM A INTELIGÊNCIA ARTIFICIAL
# ==========================================

try:
    from llm import consultar_ia
    IA_DISPONIVEL = True

except Exception as erro:
    consultar_ia = None
    IA_DISPONIVEL = False
    ERRO_IA = str(erro)


# ==========================================
# 3. FUNÇÃO PARA PADRONIZAR TEXTOS
# ==========================================

def normalizar_texto(valor):

    if pd.isna(valor):
        return ""

    texto = str(valor).strip().lower()

    texto = unicodedata.normalize(
        "NFKD",
        texto
    )

    texto = "".join(
        caractere
        for caractere in texto
        if not unicodedata.combining(caractere)
    )

    return texto


# ==========================================
# 4. LOCALIZAÇÃO DAS COLUNAS
# ==========================================

def localizar_coluna(df, alternativas):

    for coluna in alternativas:

        if coluna in df.columns:
            return coluna

    return None


# ==========================================
# 5. CARREGAMENTO DOS DADOS
# ==========================================

@st.cache_data
def carregar_dados(caminho):

    df = pd.read_csv(
        caminho,
        sep=";",
        decimal=","
    )

    # Verifica as colunas essenciais

    colunas_obrigatorias = [
        "data",
        "status",
        "receita"
    ]

    faltantes = [
        coluna
        for coluna in colunas_obrigatorias
        if coluna not in df.columns
    ]

    if faltantes:
        raise ValueError(
            f"Colunas obrigatórias ausentes: {faltantes}"
        )

    # Tratamento das datas

    df["data"] = pd.to_datetime(
        df["data"],
        errors="coerce",
        dayfirst=True
    )

    # Padronização dos status

    df["status"] = df["status"].apply(
        normalizar_texto
    )

    # Padronização de possíveis variações

    mapa_status = {
        "concluido": "concluido",
        "concluida": "concluido",
        "finalizado": "concluido",
        "finalizada": "concluido",
        "completed": "concluido",

        "cancelado": "cancelado",
        "cancelada": "cancelado",
        "canceled": "cancelado",
        "cancelled": "cancelado"
    }

    df["status"] = df["status"].replace(
        mapa_status
    )

    # Tratamento da receita

    df["receita"] = pd.to_numeric(
        df["receita"],
        errors="coerce"
    ).fillna(0)

    return df


# Verifica se o arquivo existe

if not ARQUIVO_DADOS.exists():

    st.error(
        "Arquivo sales_clean.csv não encontrado."
    )

    st.info(
        "Execute primeiro: python src/preprocess.py"
    )

    st.stop()


# Carrega os dados

try:

    df = carregar_dados(
        str(ARQUIVO_DADOS)
    )

except Exception as erro:

    st.error(
        f"Erro ao carregar os dados: {erro}"
    )

    st.stop()


# ==========================================
# 6. IDENTIFICAÇÃO DAS COLUNAS
# ==========================================

COLUNA_CATEGORIA = localizar_coluna(
    df,
    ["categoria", "category"]
)

COLUNA_CLIENTE = localizar_coluna(
    df,
    [
        "cliente_id",
        "id_cliente",
        "cliente",
        "customer_id"
    ]
)
COLUNA_PEDIDO = localizar_coluna(
    df,
    ["pedido_id", "id_pedido", "order_id"]
)


# ==========================================
# 7. CABEÇALHO
# ==========================================

st.title("📊 Data Pilot")

st.subheader(
    "Dashboard Inteligente de Vendas"
)

st.caption(
    "Análise de desempenho comercial com Python "
    "e Inteligência Artificial."
)

st.divider()


# ==========================================
# 8. FILTRO POR CATEGORIA
# ==========================================

if COLUNA_CATEGORIA:

    categorias = sorted(
        df[COLUNA_CATEGORIA]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )

    categorias_selecionadas = st.multiselect(
        "Filtrar por categoria",
        options=categorias,
        default=categorias
    )

    df_filtrado = df[
        df[COLUNA_CATEGORIA]
        .astype(str)
        .isin(categorias_selecionadas)
    ].copy()

else:

    st.warning(
        "Coluna de categoria não encontrada. "
        "O dashboard será exibido sem filtro."
    )

    df_filtrado = df.copy()


# Mensagem quando não existem registros

if df_filtrado.empty:

    st.warning(
        "Nenhum registro encontrado para os filtros selecionados."
    )


# ==========================================
# 9. CÁLCULO DOS INDICADORES
# ==========================================

pedidos_concluidos = df_filtrado[
    df_filtrado["status"] == "concluido"
].copy()

pedidos_cancelados = df_filtrado[
    df_filtrado["status"] == "cancelado"
].copy()


# Receita total

receita_total = pedidos_concluidos[
    "receita"
].sum()


# Total de pedidos concluídos

total_pedidos = len(
    pedidos_concluidos
)


# Ticket médio

ticket_medio = (
    receita_total / total_pedidos
    if total_pedidos > 0 else 0
)


# Clientes únicos

total_clientes = (
    pedidos_concluidos[COLUNA_CLIENTE].nunique()
    if COLUNA_CLIENTE else 0
)


# Taxa de cancelamento

taxa_cancelamento = (
    len(pedidos_cancelados) / len(df_filtrado) * 100
    if len(df_filtrado) > 0 else 0
)


# Receita média por cliente

receita_por_cliente = (
    receita_total / total_clientes
    if total_clientes > 0 else 0
)


# ==========================================
# 10. EXIBIÇÃO DOS INDICADORES
# ==========================================

st.subheader(
    "Indicadores de desempenho"
)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Receita total",
    f"R$ {receita_total:,.2f}"
)

col2.metric(
    "Pedidos concluídos",
    f"{total_pedidos:,}"
)

col3.metric(
    "Ticket médio",
    f"R$ {ticket_medio:,.2f}"
)


col4, col5, col6 = st.columns(3)

col4.metric(
    "Clientes únicos",
    f"{total_clientes:,}"
)

col5.metric(
    "Taxa de cancelamento",
    f"{taxa_cancelamento:.2f}%"
)

col6.metric(
    "Receita por cliente",
    f"R$ {receita_por_cliente:,.2f}"
)


st.divider()


# ==========================================
# 11. EVOLUÇÃO MENSAL DA RECEITA
# ==========================================

st.subheader(
    "Evolução mensal da receita"
)

# Considera somente pedidos concluídos
# que possuem uma data válida.

df_mensal = pedidos_concluidos.dropna(
    subset=["data"]
).copy()


if not df_mensal.empty:

    df_mensal["mes"] = (
        df_mensal["data"]
        .dt.to_period("M")
        .astype(str)
    )

    receita_mensal = (
        df_mensal
        .groupby("mes", as_index=False)["receita"]
        .sum()
        .sort_values("mes")
    )

    fig_mensal = px.line(
        receita_mensal,
        x="mes",
        y="receita",
        markers=True,
        title="Receita por mês",
        labels={
            "mes": "Mês",
            "receita": "Receita (R$)"
        }
    )

    fig_mensal.update_layout(
        xaxis_title="Mês",
        yaxis_title="Receita (R$)",
        hovermode="x unified"
    )

    st.plotly_chart(
        fig_mensal,
        use_container_width=True
    )

else:

    st.info(
        "Não existem pedidos concluídos com datas válidas "
        "para exibir a evolução mensal."
    )


# ==========================================
# 12. RECEITA POR CATEGORIA
# ==========================================

st.subheader(
    "Receita por categoria"
)

if COLUNA_CATEGORIA:

    receita_categoria = (
        pedidos_concluidos
        .groupby(
            COLUNA_CATEGORIA,
            as_index=False
        )["receita"]
        .sum()
        .sort_values(
            "receita",
            ascending=False
        )
    )

    if not receita_categoria.empty:

        fig_categoria = px.bar(
            receita_categoria,
            x=COLUNA_CATEGORIA,
            y="receita",
            title="Desempenho por categoria",
            labels={
                COLUNA_CATEGORIA: "Categoria",
                "receita": "Receita (R$)"
            },
            text_auto=".2f"
        )

        fig_categoria.update_layout(
            xaxis_title="Categoria",
            yaxis_title="Receita (R$)",
            xaxis_tickangle=-25
        )

        st.plotly_chart(
            fig_categoria,
            use_container_width=True
        )

    else:

        st.info(
            "Não existem pedidos concluídos "
            "para exibir a receita por categoria."
        )




# ==========================================
# 13. ANÁLISE INTELIGENTE DE CLIENTES
# ==========================================

st.divider()

st.subheader("👥 Análise de clientes")

if COLUNA_CLIENTE and "cidade" in df_filtrado.columns:

    # Calcula os indicadores dos clientes
    clientes = calcular_dados_clientes(
        df_filtrado,
        coluna_cliente=COLUNA_CLIENTE,
        coluna_pedido=COLUNA_PEDIDO or "pedido_id"
    )

    cidades = analisar_clientes_por_cidade(
        df_filtrado.rename(
            columns={COLUNA_CLIENTE: "cliente_id"}
        )
    )

    # Indicadores gerais
    total_clientes_ativos = calcular_total_clientes(clientes)

    media_pedidos = calcular_media_pedidos(clientes)

    faturamento_medio = calcular_faturamento_medio(clientes)

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Clientes ativos",
        f"{total_clientes_ativos}"
    )

    col2.metric(
        "Média de pedidos por cliente",
        f"{media_pedidos:.2f}"
    )

    col3.metric(
        "Faturamento médio por cliente",
        f"R$ {faturamento_medio:,.2f}"
    )

    st.divider()

    # Ranking dos clientes
    col1, col2 = st.columns(2)

    with col1:

        st.markdown("### 🏆 Top 10 clientes")

        top_clientes = (
            clientes
            .head(10)
            .reset_index()
        )

        st.dataframe(
            top_clientes,
            use_container_width=True,
            hide_index=True,
            column_config={
                COLUNA_CLIENTE: "Cliente",
                "pedidos": "Pedidos",
                "faturamento": st.column_config.NumberColumn(
                    "Faturamento",
                    format="R$ %.2f"
                ),
                "ticket_medio": st.column_config.NumberColumn(
                    "Ticket médio",
                    format="R$ %.2f"
                )
            }
        )

    with col2:

        st.markdown("### 🏙️ Faturamento por cidade")

        receita_cidade = (
            cidades
            .reset_index()
            .sort_values(
                "faturamento",
                ascending=False
            )
        )

        fig_cidades = px.bar(
            receita_cidade,
            x="cidade",
            y="faturamento",
            title="Desempenho por cidade",
            labels={
                "cidade": "Cidade",
                "faturamento": "Faturamento (R$)"
            },
            text_auto=".2s"
        )

        fig_cidades.update_layout(
            xaxis_tickangle=-35,
            yaxis_title="Faturamento (R$)"
        )

        st.plotly_chart(
            fig_cidades,
            use_container_width=True
        )

    # Detalhamento por cidade
    with st.expander("Ver detalhes da análise por cidade"):

        st.dataframe(
            cidades.reset_index(),
            use_container_width=True,
            hide_index=True
        )

else:

    st.warning(
        "Não foi possível realizar a análise de clientes. "
        "Verifique as colunas de identificação do cliente e cidade."
    )

# ==========================================
# 14. VISUALIZAÇÃO DOS DADOS
# ==========================================



st.divider()

with st.expander("Visualizar dados processados"):

    st.write(
        f"Total de registros: {len(df_filtrado)}"
    )

    st.dataframe(
        df_filtrado,
        use_container_width=True
    )

with st.expander("Distribuição dos pedidos por status"):

    distribuicao_status = (
        df_filtrado["status"]
        .value_counts(dropna=False)
        .reset_index()
    )

    distribuicao_status.columns = [
        "Status",
        "Quantidade"
    ]

    st.dataframe(
        distribuicao_status,
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 15. ASSISTENTE INTELIGENTE DE VENDAS
# ==========================================

st.divider()

st.subheader(
    "🤖 Assistente inteligente de vendas"
)

st.write(
    "Faça perguntas sobre o desempenho comercial "
    "e receba interpretações dos indicadores."
)


# Verifica a disponibilidade da IA

if not IA_DISPONIVEL:

    st.warning(
        "O módulo de inteligência artificial não foi carregado."
    )

    st.caption(
        f"Detalhes técnicos: {ERRO_IA}"
    )


# Inicializa o histórico

if "historico_chat" not in st.session_state:

    st.session_state.historico_chat = []


# Exibe mensagens anteriores

for mensagem in st.session_state.historico_chat:

    with st.chat_message(
        mensagem["role"]
    ):

        st.markdown(
            mensagem["content"]
        )


# Campo para perguntas

pergunta = st.chat_input(
    "Ex.: Por que a taxa de cancelamento merece atenção?"
)


# Processa a pergunta

if pergunta:

    if not IA_DISPONIVEL:

        st.error(
            "A inteligência artificial está indisponível. "
            "Verifique o arquivo llm.py."
        )

    elif df_filtrado.empty:

        st.warning(
            "Selecione pelo menos uma categoria "
            "com registros para consultar a IA."
        )

    else:

        st.session_state.historico_chat.append({
            "role": "user",
            "content": pergunta
        })

        with st.chat_message("user"):

            st.markdown(pergunta)

        with st.chat_message("assistant"):

            with st.spinner(
                "Analisando os indicadores..."
            ):

                try:

                    resposta = consultar_ia(
                        pergunta=pergunta,
                        df=df_filtrado
                    )

                    st.markdown(resposta)

                    st.session_state.historico_chat.append({
                        "role": "assistant",
                        "content": resposta
                    })

                except Exception as erro:

                    st.error(
                        f"Não foi possível consultar a IA: {erro}"
                    )
