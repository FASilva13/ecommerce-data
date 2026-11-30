# E-commerce Data Pipeline

Projeto de portfólio de Data Engineering e Analytics Engineering. Processa
dados públicos do TheLook no BigQuery e disponibiliza uma fato de itens para
consumo analítico. A Etapa 1 da evolução 2.0 cobre Reliability & Quality.

## Fluxo e documentação

Python prepara os parâmetros, lê o watermark e executa a carga de pedidos no
BigQuery. O SQL parte dos itens, cruza os pedidos carregados e enriquece os
resultados com produtos e usuários. A chave do candidato é verificada antes da
publicação da tabela analítica.

- [Arquitetura original, arquitetura atual e correções](docs/architecture.md)
- [Grão, métricas e premissas](docs/metrics.md)
- [Roadmap da versão 2.0](docs/roadmap.md)

## Verificação local

Use Python 3.12.x em um ambiente virtual. No Windows, o ambiente criado com
`py -3.12 -m venv .venv` pode ser ativado com `.venv\Scripts\Activate.ps1`.

```sh
python3.12 -m venv .venv
# Ative o ambiente virtual para o seu shell.
python -m pip install -r requirements-dev.txt -c constraints.txt
python -m ruff check .
python -m pytest
```

Os testes usam SQLite e clientes simulados. CI executa o mesmo lint e a mesma
suíte sem credenciais de nuvem. Consulte as diferenças do SQLite na
[documentação de arquitetura](docs/architecture.md).

A série Python 3.12 também é a base avaliada para a futura adoção do dbt.
O pin de Protobuf 6 mantém compatibilidade com as dependências do adaptador
BigQuery avaliadas nesta etapa. dbt ainda fica fora das dependências do projeto.

## Configuração para integração autorizada

Use as variáveis de ambiente listadas em [`.env.example`](.env.example). O
processo lê o ambiente do sistema. Exporte os valores no shell antes de rodar
`python main.py`. `BQ_PROJECT` é o projeto de execução e de destino.
`BQ_RAW_DATASET` e `BQ_ANALYTICS_DATASET` devem existir na localização definida
em `BQ_LOCATION`. O TheLook público usa `BQ_SOURCE_PROJECT=bigquery-public-data`
e `BQ_SOURCE_DATASET=thelook_ecommerce`, que também são os padrões se as duas
variáveis estiverem ausentes. Confirme a compatibilidade de localização.

Em ambiente pessoal aprovado, use Application Default Credentials e uma
identidade com permissão para criar jobs, ler a origem e escrever nos datasets
de destino. Instale apenas o runtime com
`python -m pip install -r requirements.txt -c constraints.txt` quando lint e
testes estiverem fora do escopo da execução. A CLI emite logs JSON por etapa
e retorna código 1 em caso de falha. A etapa de integração com BigQuery está
pendente. A primeira carga pode consultar todo o histórico.

## Dashboard original

O [dashboard interativo original](https://datastudio.google.com/s/kXeSp-_jTeA)
apresenta vendas, ticket, volume de pedidos, status e recortes por categoria e
país. A captura registra a entrega original. A reconciliação das métricas
publicadas com a tabela corrigida pertence a uma etapa de integração.

![Captura do dashboard original](./screenshot-dashboard.png)
