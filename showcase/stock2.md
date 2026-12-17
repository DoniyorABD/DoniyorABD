# Inventory reconciliation

**Private project · Interactive reconstruction**  
Python · SQL · pandas

Inventory teams need to explain why the warehouse count exceeds the quantity available to sell. I separate unavailable batches from reservations and flag any remaining gap.

Compare the counts, then inspect the batches and the reservations.

[Stock report](stock1.md)　 / 　**Batch details**　 / 　[Reservations](stock3.md)

![Batch details. In quarantine — 80 units.](assets/stock2.svg)

B-11 was released before the cutoff. The other two batches account for 80 units of the gap.

[Next view →](stock3.md) · [Back to profile](https://github.com/DoniyorABD)

<details>
<summary>View the sample data as a table</summary>

| Batch | State | Quantity | Excluded |
| --- | --- | --- | --- |
| A-10 | On hold | 48 | 48 |
| B-11 | Released | 1,160 | 0 |
| C-12 | On hold | 32 | 32 |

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
