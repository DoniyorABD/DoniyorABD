# Inventory reconciliation

**Private project · Interactive reconstruction**  
Python · SQL · pandas

Inventory teams need to explain why the warehouse count exceeds the quantity available to sell. I separate unavailable batches from reservations and flag any remaining gap.

Compare the counts, then inspect the batches and the reservations.

[Stock report](stock1.md)　 / 　[Batch details](stock2.md)　 / 　**Reservations**

![Reservations. Unexplained difference — 0 units.](assets/stock3.svg)

Only the active order reduces availability. Subtract 80 and 32 from 1,240 and the result matches the sales report exactly.

[↻ Start over](stock1.md) · [Back to profile](https://github.com/DoniyorABD)

<details>
<summary>View the sample data as a table</summary>

| Order | State | Units | Excluded |
| --- | --- | --- | --- |
| R-21 | Reserved | 32 | 32 |
| R-22 | Canceled | 16 | 0 |
| Net deduction | Active only | 32 | 32 |

</details>

## How it works

```mermaid
graph TD
    A["Warehouse batches"]
    B["Cutoff and eligibility"]
    C["Active orders"]
    D["Available units"]
    E["Compare with sales"]
    F["Flag differences"]
    G["Publish report"]
    A --> B
    B --> D
    C --> D
    D --> E
    E -->|Mismatch| F
    E -->|Match| G
```

This simplified diagram and the demo screens use fictional data. The source and production environment are private.

[Regional price alerts](prices1.md) · [Sales analytics](reports1.md) · [Repository analytics](analysis1.md)
