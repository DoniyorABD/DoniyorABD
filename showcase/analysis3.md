# Repository analytics

**Private project · Interactive reconstruction**  
Rust · TypeScript · Next.js

Two code counters can return different totals for the same project. I compare file sets and counting rules before treating the difference as a change in the codebase.

Find the source of the mismatch, then compare the counters under matching rules.

[Raw counts](analysis1.md)　 / 　[File rules](analysis2.md)　 / 　**Aligned counts**

![Aligned counts. Remaining gap — 0 lines.](assets/analysis3.svg)

With identical exclusions, the two counters agree. The example is fictional and contains no private file names.

[↻ Start over](analysis1.md) · [Back to profile](https://github.com/DoniyorABD)

<details>
<summary>View the sample data as a table</summary>

| Scope | Tool A | Tool B | Gap |
| --- | --- | --- | --- |
| Application | 7,920 | 7,920 | 0 |
| Generated | 0 | 0 | 0 |
| Total | 7,920 | 7,920 | 0 |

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
