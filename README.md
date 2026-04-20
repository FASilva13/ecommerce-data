# 🛒 E-commerce Data Pipeline (BigQuery)

Este projeto estabelece um pipeline de dados (ETL) robusto para processar informações de e-commerce, utilizando dados públicos e infraestrutura em nuvem. O foco principal é a extração de dados do **Google BigQuery**, transformação via **Python** e a criação de camadas analíticas em **SQL**.

## 🚀 Visão Geral do Fluxo

O pipeline foi desenhado para mover dados de um dataset público para um ambiente privado de Data Warehouse, permitindo total controle sobre as transformações e modelagem:

1.  **Extração:** Coleta de dados da tabela pública `bigquery-public-data.thelook_ecommerce.orders`.
2.  **Ingestão:** Carga dos dados brutos para um projeto/dataset próprio no Google Cloud Platform (GCP).
3.  **Transformação:** * Limpeza e padronização via Python.
    * Modelagem de tabelas fato (Analytics) via SQL diretamente no BigQuery.
4.  **Visualização:** Entrega final através de um dashboard interativo no **Looker Studio**.

## 🛠️ Tecnologias Utilizadas

* **Linguagem:** Python 3.x
* **Data Warehouse:** Google BigQuery (GCP)
* **Bibliotecas Principais:** * `google-cloud-bigquery`: Integração com a API do GCP.
    * `pandas`: Manipulação e limpeza de dados.
    * `python-dotenv`: Gerenciamento de variáveis de ambiente.
* **SQL:** Dialeto Standard SQL do BigQuery para transformações analíticas.

## 📂 Estrutura do Repositório

```text
├── config/
│   └── settings.py          # Configurações de autenticação e variáveis do GCP
├── pipeline/
│   ├── extract.py           # Script de extração (Public -> Local/Staging)
│   ├── transform.py         # Tratamento de dados com Python
│   ├── load.py              # Carga dos dados processados no destino
│   └── run_sql.py           # Orquestrador de scripts SQL no BigQuery
├── sql/
│   └── analytics/
│       └── fct_order_items.sql # Lógica de negócio da tabela fato
├── main.py                  # Ponto de entrada que executa o pipeline completo
└── README.md 
```

## 📊 Entrega Analítica & Dashboard

O resultado final do pipeline é consolidado na tabela **`fct_order_items`**, que serve como fonte de dados para o dashboard interativo no **Looker Studio**.

🔗 **[CLIQUE AQUI PARA ACESSAR O DASHBOARD INTERATIVO](https://datastudio.google.com/u/0/reporting/2ca31b0c-8bec-4407-8831-50f9711a8588/page/6zXD/edit)**

### 📸 Screenshot do Projeto
![Dashboard Preview](./screenshot-dashboard.png) 

**Principais métricas visualizadas:**
* Volume de vendas e Ticket Médio por período.
* Status de entrega (Entregue, Cancelado, Processando).
* Performance por categoria de produto.
* Análise de tendências e comportamento de compra.