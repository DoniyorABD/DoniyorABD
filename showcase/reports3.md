# Sales analytics

**Private project · Interactive reconstruction**  
Power BI · DAX · Python

When sales rise, a finance team needs to know which region and product drove the change. I build reports that let analysts drill into the totals and check them against the source.

Follow the increase from the company total to a product, then reconcile it with the sales records.

[Regions](reports1.md)　 / 　[North products](reports2.md)　 / 　**Source check**

![Source check. Difference from source — 0.](assets/reports3.svg)

Both product totals match the source independently. This catches offsetting errors that a single grand total might conceal.

[↻ Start over](reports1.md) · [Back to profile](https://github.com/DoniyorABD)

<details>
<summary>View the sample data as a table</summary>

| Product | Report | Source | Variance |
| --- | --- | --- | --- |
| A | 45,000 | 45,000 | 0 |
| B | 17,000 | 17,000 | 0 |
| North | 62,000 | 62,000 | 0 |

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
