# Regional price alerts

**Private project · Interactive reconstruction**  
Python · PostgreSQL · Telegram

A regional price change is easy to miss in a full catalog export. I compare each price with its previous value for the same region and product, then send an alert only when something changes.

Compare the three regions and open the alert to see what the recipient would receive.

[Regional scan](prices1.md)　 / 　**Central history**　 / 　[Alert preview](prices3.md)

![Central history. Change per unit — +1,200 UZS.](assets/prices2.svg)

Each hourly check compares against the last saved value. The 11:15 check does not repeat the alert.

[Next view →](prices3.md) · [Back to profile](https://github.com/DoniyorABD)

<details>
<summary>View the sample data as a table</summary>

| Time | Previous | Current | Change |
| --- | --- | --- | --- |
| 09:15 | 24,000 | 24,000 | 0% |
| 10:15 | 24,000 | 25,200 | +5% |
| 11:15 | 25,200 | 25,200 | 0% |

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
