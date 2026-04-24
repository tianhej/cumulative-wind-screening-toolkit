# Cumulative Wind Screening Toolkit

This repository supports the manuscript *Screening cumulative context:
AI-derived infrastructure records for wind energy projects* and provides a
reusable screening workflow for early-stage environmental impact assessment
(EIA).

The repository has two purposes:

1. Reproduce the manuscript's main figures and summary outputs from
   non-restricted derived products.
2. Provide a lightweight screening toolkit that practitioners can reuse with
   updated wind-infrastructure records or local registry data.

## What This Toolkit Does

The workflow converts point-based wind infrastructure records into a common
screening grid. It then summarizes:

- within-grid wind count;
- neighboring wind count within a configurable radius;
- first observed build-out timing, if supplied;
- bounded versus unbounded neighboring context, if country or jurisdiction
  fields are supplied;
- a first-pass reading prompt for screening and scoping.

The toolkit is designed for standard geospatial formats. It does not require a
specific GIS platform.

## Repository Layout

```text
config/
  default_screening_config.yml
data/derived/
  reading_key.csv
  corridor_watchlist.csv
  paper_result_summary.csv
  file_audit_summary.csv
docs/
  data_sources.md
  field_dictionary.md
  screening_checklist.md
paper_replication/
  figures/
  reports/
scripts/
  build_screening_layers.py
screening_toolkit/examples/
  example_wind_points.csv
```

## Quick Start

Install the Python requirements:

```bash
pip install -r requirements.txt
```

Run the generic screening-layer builder on a point file with longitude and
latitude columns:

```bash
python scripts/build_screening_layers.py \
  --input screening_toolkit/examples/example_wind_points.csv \
  --output-dir outputs/example \
  --lon-column lon \
  --lat-column lat \
  --country-column country \
  --year-column first_observed_year
```

The script writes:

- `screening_grid.gpkg`: grid layer with counts and boundary diagnostics;
- `screening_grid.csv`: tabular grid output with centroid coordinates;
- `screening_summary.csv`: compact summary for reporting.

## Data Availability

This release does not redistribute third-party upstream data. Global
Renewables Watch, Global Energy Monitor, and official registry inputs should be
obtained from their original providers under their own access and licensing
terms.

The included derived tables and scripts document how screening products can be
rebuilt when upstream records are updated.

## Citation

If you use this toolkit, please cite the accompanying manuscript and this
repository. A machine-readable citation file is provided in `CITATION.cff`.

## License

Code in this repository is released under the MIT License. Documentation and
non-restricted derived summary tables are released under CC BY 4.0 unless noted
otherwise. Third-party upstream datasets remain subject to their original
provider terms.

## Scope Note

The screening outputs are evidence prompts for early review. They do not make
approval decisions, replace receptor-specific assessment, or determine legal
project status.
