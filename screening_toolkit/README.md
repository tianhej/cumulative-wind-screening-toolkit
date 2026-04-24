# Screening Toolkit

This folder provides a reusable workflow for turning point-based wind records
into a screening grid and first-pass review prompts.

The bundled example is deliberately small. It is meant to demonstrate file
format and workflow behavior, not to reproduce the manuscript results.

Run from the repository root:

```bash
python scripts/build_screening_layers.py \
  --input screening_toolkit/examples/example_wind_points.csv \
  --output-dir screening_toolkit/examples/output \
  --lon-column lon \
  --lat-column lat \
  --country-column country \
  --year-column first_observed_year \
  --quarter-column first_observed_quarter
```

Outputs:

- `screening_grid.gpkg`: standard geospatial layer;
- `screening_grid.csv`: tabular version of the occupied grid cells;
- `screening_summary.csv`: compact reporting summary.
