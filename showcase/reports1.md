# Sales analytics

**Private project · Interactive reconstruction**  
Power BI · DAX · Python

When sales rise, a finance team needs to know which region and product drove the change. I build reports that let analysts drill into the totals and check them against the source.

Follow the increase from the company total to a product, then reconcile it with the sales records.

**Regions**　 / 　[North products](reports2.md)　 / 　[Source check](reports3.md)

![Regions. Net sales vs prior period — +12%.](assets/reports1.svg)

North accounts for the full increase. All amounts are illustrative reporting units.

[Next view →](reports2.md) · [Back to profile](https://github.com/DoniyorABD)

<details>
<summary>View the sample data as a table</summary>

| Region | Prior | Current | Delta |
| --- | --- | --- | --- |
| North | 50,000 | 62,000 | +12,000 |
| South | 50,000 | 50,000 | 0 |
| Total | 100,000 | 112,000 | +12,000 |

</details>

## How it works

```mermaid
graph TD
    A["Sales records"]
    B["Model measures"]
    C["Region filter"]
    D["Calculate totals"]
    E["Source validation"]
    F["Show report"]
    G["Flag variance"]
    A --> B
    B --> D
    C --> D
    D --> E
    E -->|Match| F
    E -->|Mismatch| G
```

This simplified diagram and the demo screens use fictional data. The source and production environment are private.

[Inventory reconciliation](stock1.md) · [Regional price alerts](prices1.md) · [Repository analytics](analysis1.md)
