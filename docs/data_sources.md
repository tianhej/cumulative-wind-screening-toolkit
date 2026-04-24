# Data Sources

This toolkit distinguishes upstream source records from derived screening
outputs.

## Upstream Inputs

Users should obtain upstream inputs from their original providers:

- Global Renewables Watch (GRW): monitored wind infrastructure presence,
  timing, and country attribution.
- Global Energy Monitor (GEM): public wind inventory used as a sparse
  comparator in selected windows.
- Official registry exports: examples include Germany's
  Marktstammdatenregister and the Danish Energy Agency wind register.
- Public EIA files: official project documents used for document-side audit.

The release package does not redistribute upstream third-party datasets.

## Derived Outputs Included Here

The `data/derived/` folder contains compact, non-restricted summary tables:

- `paper_result_summary.csv`: headline results reported in the manuscript.
- `corridor_watchlist.csv`: top affected cross-border wind corridors.
- `reading_key.csv`: record-to-question classes used in Figure 6.
- `file_audit_summary.csv`: public-file audit summary used in Table 2.

## Rebuilding With Updated Data

The generic script `scripts/build_screening_layers.py` can be run on any
point-based wind infrastructure file with longitude and latitude fields. If a
country or jurisdiction field is supplied, the script also computes a bounded
versus unbounded neighboring-context diagnostic.
