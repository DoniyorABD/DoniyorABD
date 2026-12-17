# Repository analytics

**Private project · Interactive reconstruction**  
Rust · TypeScript · Next.js

Two code counters can return different totals for the same project. I compare file sets and counting rules before treating the difference as a change in the codebase.

Find the source of the mismatch, then compare the counters under matching rules.

[Raw counts](analysis1.md)　 / 　**File rules**　 / 　[Aligned counts](analysis3.md)

![File rules. Generated files in sample — 2 groups.](assets/analysis2.svg)

The difference consists of 220 client lines and 104 lines of generated types. Exclude both groups from the application total.

[Next view →](analysis3.md) · [Back to profile](https://github.com/DoniyorABD)

<details>
<summary>View the sample data as a table</summary>

| File group | Lines | Tool A | Tool B |
| --- | --- | --- | --- |
| Client stubs | 220 | Included | Excluded |
| Schema types | 104 | Included | Excluded |
| Total | 324 | Included | Excluded |

</details>

## How it works

```mermaid
graph TD
    A["Repository snapshot"]
    B["Count with A"]
    C["Count with B"]
    D["Align file sets"]
    E["Compare rules"]
    F["Show totals"]
    G["Investigate gap"]
    A --> B
    A --> C
    B --> D
    C --> D
    D --> E
    E -->|Match| F
    E -->|Mismatch| G
```

This simplified diagram and the demo screens use fictional data. The source and production environment are private.

[Inventory reconciliation](stock1.md) · [Regional price alerts](prices1.md) · [Sales analytics](reports1.md)
