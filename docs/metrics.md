# Métricas e grão

| Campo ou métrica | Definição na Etapa 1 |
| --- | --- |
| Grão | Uma linha por `order_item_id`, limitada a itens com pedido presente em raw. |
| Status | `order_status` vem de raw e `item_status` vem de itens. `status` mantém o alias de status do pedido para compatibilidade. |
| Receita bruta de itens | `SUM(sale_price)` dos itens no recorte. A fato preserva todos os status e não introduz filtros de cancelamento ou devolução. Receita líquida ou reconhecida exige regra aprovada. |
| Quantidade de pedidos | `COUNT(DISTINCT order_id)` dos itens no mesmo recorte. Pedidos sem itens na fato ficam fora. |
| Ticket médio | Receita bruta de itens no recorte dividida pelos pedidos distintos do mesmo recorte, com resultado nulo para denominador zero. Por categoria, a receita inclui apenas itens daquela categoria. |
| Prazo de entrega | `TIMESTAMP_DIFF(delivered_at, created_at, DAY)` do item, em dias inteiros transcorridos. Sem entrega, o resultado é nulo. |
| Data analítica | `DATE(order_items.created_at)`, em UTC, preservando a origem temporal da coluna anterior. |

As fórmulas representam o contrato documentado nesta etapa. A configuração e
os números do dashboard publicado precisam ser reconciliados em uma atividade
autorizada. A fato mantém os campos legados de consumo, inclusive nomes da fonte
de demonstração. Remover esses campos depende de uma migração do dashboard.
