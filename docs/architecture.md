# Architecture map

This map uses the `codebase-design` vocabulary: module, interface, implementation, seam, adapter, depth, leverage, and locality.

## Modules

| Module | Interface | Implementation | Seam value |
|---|---|---|---|
| `bdb2027.files` | Streaming row iteration with columns, filters, and converters | CSV selection, key conversion, and row validation | Callers do not parse CSV rows |
| `bdb2027.tables` | Small-table loaders keyed by stable ids | Competition table layout and join filters | Analysis code does not repeat key logic |
| `bdb2027.tracking` | Filtered tracking-row iteration | Per-season paths, entity filters, and play-pair filtering | Column selection and early filters reduce memory use |
| `bdb2027.drill_phases` | Attempt grouping and phase summaries | Heading math, smoothing, turn detection, and speed features | Tests use one public measurement seam |
| `bdb2027.first_link` | Join features to outcomes and write a report | Outcome aggregation, correlation, and CSV output | The workshop exercise has one deep path |
| `bdb2027.data_map` | Inspect files and write the data map | Schema checks, counts, join checks, and Markdown output | Facilitators can validate clones quickly |
| `bdb2027.fixtures` | Write synthetic fixture files | Fictional competition-shaped CSV data | Tests do not need licensed data |
| `bdb2027.web.service` | Run first-link experiments and return plain data | Option discovery, experiment execution, and result caching | The web adapter stays thin and tests do not need HTTP |
| `bdb2027.web.app` | FastAPI routes and static files | HTTP translation and error mapping | The service stays independent from FastAPI |

## Design review

1. The interfaces are small enough for beginners.
2. The implementation hides the memory-risk work.
3. The tests cross the same interfaces as callers.
4. The scripts are thin adapters over modules.
5. Keep future analysis in a module before you expose it in a script.

## Change rule

Do not add a new public function when an existing module can hide the behavior. Add one adapter only when two real callers need different behavior.
