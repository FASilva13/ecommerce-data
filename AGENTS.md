# AGENTS.md

Este repositório demonstra um pipeline de e-commerce. Priorize correção dos
indicadores, reprocessamento seguro e execução reproduzível.

## Arquitetura

- Use Python para configuração, ingestão, controle de lotes e orquestração.
- Use SQL para transformações e testes analíticos no BigQuery. Quando o dbt for
  adotado, declare fontes Bronze e dependências com `ref`.
- Preserve uma linha por `order_item_id` na fato atual. Na futura fato de
  pedidos, preserve uma linha por `order_id`. Documente mudanças de grão.
- Use colunas explícitas nas fontes, UTC para timestamps técnicos e documente
  o fuso de datas de negócio.

## Incremental e publicação

- Identifique lotes por fonte e janela quando houver controle persistente.
- Remova duplicatas por chave e cubra reexecuções, atualizações tardias e backfills.
- Diferencie bootstrap de erros de consulta, IAM e autenticação.
- Registre o estado das etapas sem dados pessoais ou credenciais.
- Propague falhas e publique para consumo após verificações de qualidade.

## Validação e operação

- Use Python 3.12.x em ambiente virtual local e mantenha a CI na mesma série.

- Use fixtures determinísticas sem rede ou credenciais no CI.
- Cubra chaves, relacionamentos, contagens e valores em alterações analíticas.
- Separe resultados de testes locais das pendências de integração.
- Externalize configuração, use identidades dedicadas e permissões mínimas.
- Exclua segredos, perfis locais, bytecode e caches do versionamento.
- Trabalhe em `develop` e preserve `master` para a versão estável.
- Respeite o escopo autorizado antes de consultas reais, provisionamento,
  deploy, commit, push e tag.
- Atualize README, arquitetura e contratos de métricas quando houver impacto.
