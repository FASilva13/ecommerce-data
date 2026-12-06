# Arquitetura

## Versão original

```mermaid
flowchart LR
    S["TheLook · orders"] --> P["Python · DataFrame e deduplicação"]
    R["BigQuery · raw.orders"] -->|Watermark e IDs| P
    P -->|Append| R
    R --> Q["SQL analítico"]
    A["TheLook · order_items, products, users"] --> Q
    Q --> F["BigQuery · fct_order_items"] --> L["Looker Studio"]
```

O watermark usava `MAX(created_at)` com três dias de lookback. O SQL fazia
`orders.order_id = order_items.id`. Uma falha na modelagem era impressa e
suprimida. Pedidos eram a única fonte materializada em raw.

## Etapa 1

```mermaid
flowchart LR
    C["CLI Python · configuração e logs JSON"] --> I["BigQuery · bootstrap e MERGE de pedidos"]
    S["TheLook · orders"] --> I
    I --> R["BigQuery · raw.orders"]
    R --> Q["SQL · candidato com grão de item"]
    A["TheLook · order_items, products, users"] --> Q
    Q --> T["ASSERT · chave não nula e única"]
    T --> F["BigQuery · fct_order_items"]
    F -.-> L["Looker Studio · interface existente"]
```

| Problema identificado | Correção |
| --- | --- |
| Associação entre IDs de entidades diferentes | A consulta parte de itens e cruza `order_items.order_id` com `orders.order_id`. |
| Grão não verificado | O candidato temporário passa por `ASSERT` de unicidade e nulidade antes da substituição da fato. |
| Falha analítica suprimida | O erro se propaga até a CLI e resulta em código de saída 1. |
| Qualquer falha no watermark causava carga histórica | Apenas uma tabela ausente em dataset existente ou watermark nulo permite bootstrap. |
| Configuração fixa e clientes globais | A CLI valida o ambiente e cria um cliente com projeto e localização explícitos. |
| DataFrame e append | O BigQuery deduplica o lote por chave e insere pedidos ainda ausentes com `MERGE`. |
| Logs textuais e falta de testes | Eventos JSON por etapa e CI local ao runner cobrem os contratos principais. |

O `INNER JOIN` preserva o escopo de pedidos presentes em raw. Itens de pedidos
ausentes ficam fora da fato. Produtos e usuários são enriquecimentos opcionais.
O `MERGE` é apenas de inserção. Atualizações de pedidos já copiados, exclusões
na origem e chegadas fora da janela continuam pendentes de reconciliação.
A janela permanece em três dias e a execução deve ser serializada. A carga aceita
o campo `ingestion_date` legado em `DATETIME` ou `TIMESTAMP`. Duplicatas legadas
podem bloquear a publicação pelo `ASSERT`, exigindo diagnóstico e reparo autorizados.

Os testes locais executam o SELECT de modelagem em SQLite com fixtures e uma
adaptação para `TIMESTAMP_DIFF` usando datas ISO. Eles verificam junções,
cardinalidade e reconciliação das fixtures. Tipos, coerções, semântica completa
de timestamps, `MERGE`, DDL e `ASSERT` dependem de integração com GoogleSQL.
Os testes Python simulam clientes e jobs, com bloqueio de conexões de socket.
