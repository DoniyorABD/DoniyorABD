# Regional price alerts

**Private project · Interactive reconstruction**  
Python · PostgreSQL · Telegram

A regional price change is easy to miss in a full catalog export. I compare each price with its previous value for the same region and product, then send an alert only when something changes.

Compare the three regions and open the alert to see what the recipient would receive.

[Regional scan](prices1.md)　 / 　[Central history](prices2.md)　 / 　**Alert preview**

![Alert preview. Central / product P-108 — +5.0%.](assets/prices3.svg)

At 10:15, product P-108 rose from 24,000 to 25,200 UZS in Central. The impact scales with the order quantity. This demo sends no messages.

[↻ Start over](prices1.md) · [Back to profile](https://github.com/DoniyorABD)

<details>
<summary>View the sample data as a table</summary>

| Field | Before | After | Delta |
| --- | --- | --- | --- |
| Price (UZS) | 24,000 | 25,200 | +1,200 |
| For 10 units | 240,000 | 252,000 | +12,000 |
| For 50 units | 1,200,000 | 1,260,000 | +60,000 |

</details>

## How it works

```mermaid
graph TD
    A["ERP prices"]
    B["Normalize by region"]
    C["Price history"]
    D["Compare snapshots"]
    E["Price changed?"]
    F["Telegram alert"]
    G["Save check"]
    A --> B
    B --> D
    C --> D
    D --> E
    E -->|Yes| F
    E -->|No| G
```

This simplified diagram and the demo screens use fictional data. The source and production environment are private.

[Inventory reconciliation](stock1.md) · [Sales analytics](reports1.md) · [Repository analytics](analysis1.md)
