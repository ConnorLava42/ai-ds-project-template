---
paths:
  - "src/**"
  - "tests/**"
---
- Functions take and return DataFrames/arrays; no I/O inside transformation functions. Keep
  reading/writing files at the edges (scripts, `sources/` fetchers).
- Type hints on public functions; short docstring stating units and expected index/timezone.
- Tests use tiny inline DataFrames or fixtures in `tests/fixtures/` (a few KB at most), never
  files from `data/`. Network calls are never made in tests.
- When fixing a bug, first add a test that reproduces it.
