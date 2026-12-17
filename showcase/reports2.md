# Sales analytics

**Private project · Interactive reconstruction**  
Power BI · DAX · Python

When sales rise, a finance team needs to know which region and product drove the change. I build reports that let analysts drill into the totals and check them against the source.

Follow the increase from the company total to a product, then reconcile it with the sales records.

[Regions](reports1.md)　 / 　**North products**　 / 　[Source check](reports3.md)

![North products. North sales increase — +12,000.](assets/reports2.svg)

Product A gained 15,000. Product B gave back 3,000, leaving a net increase of 12,000.

[Next view →](reports3.md) · [Back to profile](https://github.com/DoniyorABD)

<details>
<summary>View the sample data as a table</summary>

| Product | Prior | Current | Delta |
| --- | --- | --- | --- |
| A | 30,000 | 45,000 | +15,000 |
| B | 20,000 | 17,000 | -3,000 |
| Total | 50,000 | 62,000 | +12,000 |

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
