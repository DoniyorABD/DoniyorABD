# Inventory reconciliation

**Private project · Interactive reconstruction**  
Python · SQL · pandas

Inventory teams need to explain why the warehouse count exceeds the quantity available to sell. I separate unavailable batches from reservations and flag any remaining gap.

Compare the counts, then inspect the batches and the reservations.

**Stock report**　 / 　[Batch details](stock2.md)　 / 　[Reservations](stock3.md)

![Stock report. Physical quantity — 1,240 units.](assets/stock1.svg)

The warehouse includes every unit. The sales report excludes quarantined stock and active reservations.

[Next view →](stock2.md) · [Back to profile](https://github.com/DoniyorABD)

<details>
<summary>View the sample data as a table</summary>

| Category | On shelf | Excluded | For sale |
| --- | --- | --- | --- |
| Released | 1,160 | 32 | 1,128 |
| Quarantined | 80 | 80 | 0 |
| Total | 1,240 | 112 | 1,128 |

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
