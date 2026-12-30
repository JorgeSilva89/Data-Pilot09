
import os
import json
import pandas as pd

from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI


# ==========================================
# 1. CONFIGURAÇÕES
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("OPENROUTER_API_KEY")

MODEL = os.getenv(
    "OPENROUTER_MODEL",
    "openrouter/free"
)


# ==========================================
# 2. CONEXÃO COM A OPENROUTER
# ==========================================

def criar_cliente():

    if not API_KEY:
        raise ValueError(
            "Chave OPENROUTER_API_KEY não encontrada. "
            "Configure o arquivo .env."
        )

    return OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=API_KEY
    )


# ==========================================
# 3. LOCALIZAÇÃO DA COLUNA DE CATEGORIA
# ==========================================

def localizar_coluna_categoria(df):

    alternativas = [
        "categoria",
        "category"
    ]

    for coluna in alternativas:

        if coluna in df.columns:
            return coluna

    return None


# ==========================================
# 4. CÁLCULO DOS INDICADORES
# ==========================================

def calcular_indicadores(df):

    pedidos_concluidos = df[
        df["status"] == "concluido"
    ].copy()

    pedidos_cancelados = df[
        df["status"] == "cancelado"
    ].copy()

    # --------------------------------------
    # INDICADORES GERAIS
    # --------------------------------------

    receita_total = float(
        pedidos_concluidos["receita"].sum()
    )

    total_pedidos = len(
        pedidos_concluidos
    )

    total_clientes = 0

    for coluna in [
        "cliente_id",
        "id_cliente",
        "cliente",
        "customer_id"
    ]:

        if coluna in df.columns:

            total_clientes = int(
                df[coluna].nunique()
            )

            break

    ticket_medio = (
        receita_total / total_pedidos
        if total_pedidos else 0
    )

    taxa_cancelamento = (
        len(pedidos_cancelados) / len(df) * 100
        if len(df) else 0
    )

    receita_por_cliente = (
        receita_total / total_clientes
        if total_clientes else 0
    )

    # --------------------------------------
    # ANÁLISE POR CATEGORIA
    # --------------------------------------

    coluna_categoria = localizar_coluna_categoria(df)

    categorias = []

    categoria_maior_receita = None
    categoria_menor_receita = None

    melhor_ticket = None
    pior_ticket = None

    diferenca_tickets = 0
    diferenca_percentual_tickets = 0

    if coluna_categoria:

        dados_categoria = pedidos_concluidos.copy()

        dados_categoria[coluna_categoria] = (
            dados_categoria[coluna_categoria]
            .fillna("Não informado")
            .astype(str)
            .str.strip()
            .replace("", "Não informado")
        )

        agrupamento = (
            dados_categoria
            .groupby(coluna_categoria)
            .agg(
                receita=("receita", "sum"),
                pedidos=("receita", "size")
            )
            .reset_index()
        )

        # Calcula os indicadores de cada categoria.

        for _, linha in agrupamento.iterrows():

            receita = float(linha["receita"])

            pedidos = int(linha["pedidos"])

            ticket = (
                receita / pedidos
                if pedidos else 0
            )

            participacao_receita = (
                receita / receita_total * 100
                if receita_total > 0 else 0
            )

            participacao_pedidos = (
                pedidos / total_pedidos * 100
                if total_pedidos > 0 else 0
            )

            # Simulação de aumento de 10% no ticket.

            novo_ticket = ticket * 1.10

            receita_projetada = (
                novo_ticket * pedidos
            )

            aumento_receita = (
                receita_projetada - receita
            )

            categorias.append({

                "categoria": str(
                    linha[coluna_categoria]
                ),

                "receita": round(receita, 2),

                "pedidos_concluidos": pedidos,

                "ticket_medio": round(ticket, 2),

                "participacao_receita": round(
                    participacao_receita, 2
                ),

                "participacao_pedidos": round(
                    participacao_pedidos, 2
                ),

                "simulacao_aumento_10_porcento": {

                    "novo_ticket_medio": round(
                        novo_ticket, 2
                    ),

                    "receita_projetada": round(
                        receita_projetada, 2
                    ),

                    "aumento_receita": round(
                        aumento_receita, 2
                    )
                }
            })

        # Ordena categorias por faturamento.

        categorias.sort(
            key=lambda item: item["receita"],
            reverse=True
        )

        if categorias:

            categoria_maior_receita = categorias[0]

            categoria_menor_receita = categorias[-1]

            # Ordena categorias por ticket médio.

            categorias_por_ticket = sorted(
                categorias,
                key=lambda item: item["ticket_medio"]
            )

            pior_ticket = categorias_por_ticket[0]

            melhor_ticket = categorias_por_ticket[-1]

            diferenca_tickets = (
                melhor_ticket["ticket_medio"]
                - pior_ticket["ticket_medio"]
            )

            diferenca_percentual_tickets = (
                diferenca_tickets
                / pior_ticket["ticket_medio"] * 100
                if pior_ticket["ticket_medio"] > 0
                else 0
            )

    # --------------------------------------
    # SIMULAÇÃO GLOBAL
    # --------------------------------------

    receita_projetada_global = receita_total * 1.10

    aumento_receita_global = (
        receita_projetada_global - receita_total
    )

    # --------------------------------------
    # RESULTADO FINAL
    # --------------------------------------

    return {

        "indicadores_gerais": {

            "receita_total": round(
                receita_total, 2
            ),

            "pedidos_concluidos": total_pedidos,

            "ticket_medio": round(
                ticket_medio, 2
            ),

            "clientes_unicos": total_clientes,

            "taxa_cancelamento": round(
                taxa_cancelamento, 2
            ),

            "receita_por_cliente": round(
                receita_por_cliente, 2
            )
        },

        "analise_por_categoria": {

            "coluna_encontrada": coluna_categoria,

            "categorias": categorias,

            "maior_faturamento": categoria_maior_receita,

            "menor_faturamento": categoria_menor_receita,

            "melhor_ticket_medio": melhor_ticket,

            "pior_ticket_medio": pior_ticket,

            "diferenca_tickets": round(
                diferenca_tickets, 2
            ),

            "diferenca_percentual_tickets": round(
                diferenca_percentual_tickets, 2
            )
        },

        "simulacao_global": {

            "aumento_ticket_percentual": 10,

            "receita_atual": round(
                receita_total, 2
            ),

            "receita_projetada": round(
                receita_projetada_global, 2
            ),

            "aumento_receita": round(
                aumento_receita_global, 2
            ),

            "pedidos_mantidos": total_pedidos
        }
    }


# ==========================================
# 5. FERRAMENTA DISPONIBILIZADA À IA
# ==========================================

FERRAMENTAS = [

    {

        "type": "function",

        "function": {

            "name": "consultar_indicadores",

            "description": (
                "Consulta indicadores comerciais calculados "
                "pelo Python. Retorna receita, pedidos, ticket "
                "médio geral e por categoria, participação "
                "percentual, melhores e piores categorias e "
                "simulações de aumento de ticket médio."
            ),

            "parameters": {

                "type": "object",

                "properties": {},

                "required": [],

                "additionalProperties": False
            }
        }
    }
]


# ==========================================
# 6. CONSULTA À INTELIGÊNCIA ARTIFICIAL
# ==========================================

def consultar_ia(pergunta, df):

    cliente = criar_cliente()

    mensagens = [

        {

            "role": "system",

            "content": """
Você é o assistente inteligente do Data Pilot,
especializado em análise de dados comerciais.

Sua função é interpretar os indicadores calculados
pelo Python e apresentar análises em português brasileiro.

REGRAS OBRIGATÓRIAS:

1. Utilize exclusivamente os dados retornados
   pela ferramenta consultar_indicadores.

2. Nunca invente números ou resultados.

3. Nunca refaça ou altere cálculos fornecidos pelo Python.

4. Não apresente cálculos próprios como se fossem
   indicadores oficiais.

5. Para perguntas sobre ticket médio por categoria,
   utilize o campo ticket_medio.

6. Para identificar o melhor e o pior ticket,
   utilize os campos melhor_ticket_medio e pior_ticket_medio.

7. Para comparações, utilize os campos de diferença
   entre os tickets calculados pelo Python.

8. Para simulações, utilize os valores de
   simulacao_aumento_10_porcento ou simulacao_global.

9. Toda simulação deve ser identificada como projeção,
   nunca como resultado efetivamente realizado.

10. Nas simulações de aumento de ticket médio,
    considere que a quantidade de pedidos permanece constante.

11. Não confunda receita com lucro.
    Os dados não fornecem necessariamente custos e margens.

12. Não afirme que uma categoria é mais lucrativa
    sem informações sobre seus custos.

13. Não invente explicações sobre o comportamento
    dos clientes. Apresente hipóteses como possibilidades,
    nunca como fatos comprovados.

14. Se uma informação não estiver disponível,
    informe claramente essa limitação.

FORMATAÇÃO DAS RESPOSTAS:

- Escreva em português brasileiro.
- Utilize títulos objetivos.
- Utilize tabelas para comparações.
- Formate valores monetários como R$ 1.234,56.
- Apresente percentuais com duas casas decimais.
- Evite caracteres especiais desnecessários.
- Não utilize tags HTML como <br>.
- Preserve espaços e acentuação.
- Seja claro, profissional e objetivo.
"""
        },

        {

            "role": "user",

            "content": pergunta
        }
    ]

    # --------------------------------------
    # PRIMEIRA CHAMADA
    # --------------------------------------

    resposta = cliente.chat.completions.create(

        model=MODEL,

        messages=mensagens,

        tools=FERRAMENTAS,

        tool_choice="required"
    )

    mensagem = resposta.choices[0].message

    # --------------------------------------
    # EXECUÇÃO DA FERRAMENTA
    # --------------------------------------

    if mensagem.tool_calls:

        mensagens.append(
            mensagem.model_dump(
                exclude_none=True
            )
        )

        for chamada in mensagem.tool_calls:

            if chamada.function.name == "consultar_indicadores":

                resultado = calcular_indicadores(df)

                mensagens.append({

                    "role": "tool",

                    "tool_call_id": chamada.id,

                    "content": json.dumps(
                        resultado,
                        ensure_ascii=False
                    )
                })

        # ----------------------------------
        # RESPOSTA FINAL
        # ----------------------------------

        resposta_final = cliente.chat.completions.create(

            model=MODEL,

            messages=mensagens
        )

        return (
            resposta_final.choices[0].message.content
            or "Não foi possível gerar uma análise."
        )

    return mensagem.content or (
        "Não foi possível gerar uma análise."
    )
