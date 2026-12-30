# 📊 Data Pilot — Dashboard Inteligente de Vendas

Projeto desenvolvido em Python com o objetivo de transformar dados comerciais em informações estratégicas para apoiar a tomada de decisões.

O Data Pilot apresenta indicadores de desempenho, análises de clientes, visualizações interativas e um assistente inteligente integrado à Inteligência Artificial.

## 🎯 Objetivo do projeto

Desenvolver uma aplicação capaz de analisar dados de vendas, identificar padrões comerciais e apresentar informações relevantes de maneira simples e visual.

## 🚀 Funcionalidades

- **Indicadores de desempenho:** receita total, pedidos concluídos, ticket médio, clientes únicos, taxa de cancelamento e receita por cliente.
- **Evolução mensal:** acompanhamento da receita ao longo dos meses.
- **Análise por categoria:** comparação do faturamento entre categorias de produtos.
- **Análise inteligente de clientes:** identificação de clientes ativos, média de pedidos, faturamento médio e ranking dos principais clientes.
- **Análise por cidade:** visualização do faturamento e desempenho comercial por localização.
- **Visualização dos dados:** consulta aos registros processados e distribuição dos pedidos por status.
- **Assistente inteligente:** integração com Inteligência Artificial para responder perguntas sobre os indicadores comerciais.

## 🛠️ Tecnologias utilizadas

- Python
- Pandas
- Streamlit
- Plotly
- OpenRouter API
- Git e GitHub

## 📁 Estrutura do projeto

```text
Data-pilot/
│
├── data/
│   └── sales.csv
│
├── data_processed/
│   └── sales_clean.csv
│
├── src/
│   ├── app.py
│   ├── preprocess.py
│   ├── metrics.py
│   ├── customers.py
│   └── llm.py
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## ⚙️ Como executar o projeto

### 1. Clone o repositório

```bash
git clone URL_DO_REPOSITORIO
```

### 2. Entre na pasta do projeto

```bash
cd Data-pilot
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Configure as variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto:

```env
OPENROUTER_API_KEY=sua_chave_aqui
OPENROUTER_MODEL=openrouter/free
```

### 5. Prepare os dados

```bash
python src/preprocess.py
```

### 6. Execute o dashboard

```bash
streamlit run src/app.py
```

A aplicação será disponibilizada localmente pelo Streamlit.

## 📈 Aprendizados e desenvolvimento

Durante o desenvolvimento deste projeto, foram trabalhados conceitos importantes de:

- Manipulação e preparação de dados com Pandas.
- Limpeza e padronização de informações.
- Análise exploratória de dados.
- Criação de indicadores de desempenho (KPIs).
- Agrupamento e agregação de dados.
- Visualização de dados com Plotly.
- Desenvolvimento de aplicações com Streamlit.
- Integração com APIs de Inteligência Artificial.
- Organização de projetos Python em módulos.
- Versionamento de código com Git e GitHub.

## 👨‍💻 Autor

Projeto desenvolvido por **Jorge Soares da Silva**, como parte da minha jornada de aprendizado e desenvolvimento profissional na área de Ciência de Dados.

Meu objetivo é continuar evoluindo tecnicamente, desenvolvendo soluções que transformem dados em informações úteis para empresas e pessoas.

