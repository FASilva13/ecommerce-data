# Roadmap

| Fase | Escopo | Critério de aceite |
| --- | --- | --- |
| 0. Preservação | Manter `master` estável e desenvolver em `develop`. Propor `v1.0.0` para `049a426558d303f8255691a9fe50f7600aa8819e`. | Base histórica confirmada. Criação da tag depende de autorização. |
| 1. Reliability & Quality | Corrigir o grão, externalizar configuração, propagar falhas, adicionar testes locais e CI. | Suite offline aprovada e premissas de métricas documentadas. |
| 2. Ingestão e integração | Validar GoogleSQL, esquema e custos em ambiente pessoal autorizado. Introduzir controle de lotes, atualização por chave, backfill e reconciliação histórica das fontes. | Repetição e recuperação demonstradas, incluindo alterações tardias. |
| 3. Analytics Engineering | Adotar dbt Core e organizar Bronze, Silver e Gold. Validar fatos, dimensões e views de consumo. | Chaves e métricas reconciliadas antes da troca do dashboard. |
| 4. Operação opcional | Empacotar e avaliar Docker, Cloud Run Jobs, Scheduler e alertas. | Benefício operacional demonstrado e custos medidos antes de ativar agenda. |

Cada fase de integração, provisionamento ou publicação depende de autorização
específica. A Etapa 1 permanece validada apenas por verificações locais.
