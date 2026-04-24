#!/usr/bin/env python3
"""Build reusable cumulative wind screening layers from point records.

The script accepts a point-based wind infrastructure file and creates a
standard screening grid with within-grid counts, neighboring counts, and
optional bounded-versus-unbounded context diagnostics.

Example:
    python scripts/build_screening_layers.py \
      --input screening_toolkit/examples/example_wind_points.csv \
      --output-dir outputs/example \
      --lon-column lon \
      --lat-column lat \
      --country-column country \
      --year-column first_observed_year
"""

from __future__ import annotations

import argparse
import warnings
from pathlib import Path

warnings.filterwarnings("ignore", message="Pandas requires version.*")

import geopandas as gpd
import pandas as pd
from shapely.geometry import box


DEFAULT_PROJECTION = "ESRI:54009"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Input CSV, GeoPackage, or GeoJSON point file.")
    parser.add_argument("--output-dir", required=True, help="Directory for output files.")
    parser.add_argument("--lon-column", default="lon", help="Longitude column for CSV input.")
    parser.add_argument("--lat-column", default="lat", help="Latitude column for CSV input.")
    parser.add_argument("--country-column", default=None, help="Optional country or jurisdiction column.")
    parser.add_argument("--year-column", default=None, help="Optional first-observed year column.")
    parser.add_argument("--quarter-column", default=None, help="Optional first-observed quarter column.")
    parser.add_argument("--cell-km", type=float, default=10.0, help="Grid-cell size in kilometers.")
    parser.add_argument("--radius-km", type=float, default=30.0, help="Neighboring radius in kilometers.")
    parser.add_argument("--projection", default=DEFAULT_PROJECTION, help="Equal-area projected CRS.")
    return parser.parse_args()


def read_points(path: Path, lon_col: str, lat_col: str) -> gpd.GeoDataFrame:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        df = pd.read_csv(path)
        missing = [c for c in (lon_col, lat_col) if c not in df.columns]
        if missing:
            raise ValueError(f"Missing coordinate columns in CSV: {missing}")
        gdf = gpd.GeoDataFrame(
            df,
            geometry=gpd.points_from_xy(df[lon_col], df[lat_col]),
            crs="EPSG:4326",
        )
    else:
        gdf = gpd.read_file(path)
        if gdf.crs is None:
            raise ValueError("Input geospatial file has no CRS; assign EPSG:4326 or another valid CRS first.")
        gdf = gdf.to_crs("EPSG:4326")
    return gdf


def build_grid(points_projected: gpd.GeoDataFrame, cell_m: float, radius_m: float, crs: str) -> gpd.GeoDataFrame:
    minx, miny, maxx, maxy = points_projected.total_bounds
    minx -= radius_m
    miny -= radius_m
    maxx += radius_m
    maxy += radius_m
    xs = list(range(int(minx // cell_m) - 1, int(maxx // cell_m) + 2))
    ys = list(range(int(miny // cell_m) - 1, int(maxy // cell_m) + 2))

    rows = []
    for ix in xs:
        for iy in ys:
            left = ix * cell_m
            bottom = iy * cell_m
            rows.append(
                {
                    "grid_id": f"G{ix}_{iy}",
                    "geometry": box(left, bottom, left + cell_m, bottom + cell_m),
                }
            )
    return gpd.GeoDataFrame(rows, crs=crs)


def modal_value(series: pd.Series) -> object:
    values = series.dropna()
    if values.empty:
        return pd.NA
    return values.mode().iloc[0]


def summarize_within_grid(
    grid: gpd.GeoDataFrame,
    points: gpd.GeoDataFrame,
    country_col: str | None,
    year_col: str | None,
    quarter_col: str | None,
) -> gpd.GeoDataFrame:
    joined = gpd.sjoin(points, grid[["grid_id", "geometry"]], how="left", predicate="within")
    counts = joined.groupby("grid_id").size().rename("wind_count")
    grid = grid.merge(counts, on="grid_id", how="left")
    grid["wind_count"] = grid["wind_count"].fillna(0).astype(int)

    if country_col and country_col in joined.columns:
        modal = joined.groupby("grid_id")[country_col].apply(modal_value).rename("grid_country")
        grid = grid.merge(modal, on="grid_id", how="left")
    else:
        grid["grid_country"] = pd.NA

    if year_col and year_col in joined.columns:
        first_year = joined.groupby("grid_id")[year_col].min().rename("first_observed_year")
        grid = grid.merge(first_year, on="grid_id", how="left")
    else:
        grid["first_observed_year"] = pd.NA

    if quarter_col and quarter_col in joined.columns:
        first_quarter = joined.groupby("grid_id")[quarter_col].min().rename("first_observed_quarter")
        grid = grid.merge(first_quarter, on="grid_id", how="left")
    else:
        grid["first_observed_quarter"] = pd.NA

    return grid


def summarize_neighbors(
    grid: gpd.GeoDataFrame,
    points: gpd.GeoDataFrame,
    radius_m: float,
    country_col: str | None,
) -> gpd.GeoDataFrame:
    buffers = grid[["grid_id", "grid_country", "geometry"]].copy()
    buffers["geometry"] = grid.geometry.centroid.buffer(radius_m)
    joined = gpd.sjoin(points, buffers, how="inner", predicate="within")

    unbounded = joined.groupby("grid_id").size().rename("unbounded_neighbor_wind_count")
    grid = grid.merge(unbounded, on="grid_id", how="left")
    grid["unbounded_neighbor_wind_count"] = grid["unbounded_neighbor_wind_count"].fillna(0).astype(int)

    if country_col and country_col in points.columns:
        same = joined[joined[country_col].astype(str) == joined["grid_country"].astype(str)]
        bounded = same.groupby("grid_id").size().rename("bounded_neighbor_wind_count")
        grid = grid.merge(bounded, on="grid_id", how="left")
        grid["bounded_neighbor_wind_count"] = grid["bounded_neighbor_wind_count"].fillna(0).astype(int)
    else:
        grid["bounded_neighbor_wind_count"] = pd.NA

    if country_col and country_col in points.columns:
        hidden = grid["unbounded_neighbor_wind_count"] - grid["bounded_neighbor_wind_count"]
        grid["crossborder_hidden_neighbor_wind_count"] = hidden.clip(lower=0).astype(int)
        denom = grid["unbounded_neighbor_wind_count"].where(grid["unbounded_neighbor_wind_count"] > 0)
        grid["crossborder_hidden_share"] = (
            grid["crossborder_hidden_neighbor_wind_count"] / denom
        ).fillna(0.0)
    else:
        grid["crossborder_hidden_neighbor_wind_count"] = pd.NA
        grid["crossborder_hidden_share"] = pd.NA

    return grid


def assign_prompt(row: pd.Series) -> str:
    hidden = row.get("crossborder_hidden_neighbor_wind_count", 0)
    share = row.get("crossborder_hidden_share", 0)
    if pd.isna(hidden) or hidden <= 0:
        return "Use as mapped background unless local pathways require review."
    if share >= 0.5:
        return "Open cross-border referral and cumulative baseline questions."
    return "Check whether neighboring build-out affects study-area framing."


def write_outputs(grid: gpd.GeoDataFrame, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    projected_centroids = gpd.GeoSeries(grid.geometry.centroid, crs=grid.crs).to_crs("EPSG:4326")
    grid_wgs84 = grid.to_crs("EPSG:4326").copy()
    grid_wgs84["center_lon"] = projected_centroids.x.values
    grid_wgs84["center_lat"] = projected_centroids.y.values
    grid_wgs84["boundary_screening_prompt"] = grid_wgs84.apply(assign_prompt, axis=1)

    keep = grid_wgs84[grid_wgs84["wind_count"] > 0].copy()
    keep.to_file(output_dir / "screening_grid.gpkg", layer="screening_grid", driver="GPKG")

    csv = keep.drop(columns="geometry")
    csv.to_csv(output_dir / "screening_grid.csv", index=False)

    summary = pd.DataFrame(
        [
            {"metric": "occupied_grids", "value": int((keep["wind_count"] > 0).sum())},
            {"metric": "total_wind_features", "value": int(keep["wind_count"].sum())},
            {
                "metric": "grids_with_crossborder_hidden_context",
                "value": int((keep["crossborder_hidden_neighbor_wind_count"].fillna(0) > 0).sum()),
            },
            {
                "metric": "median_neighbor_wind_count",
                "value": float(keep["unbounded_neighbor_wind_count"].median()) if len(keep) else 0,
            },
        ]
    )
    summary.to_csv(output_dir / "screening_summary.csv", index=False)


def main() -> None:
    args = parse_args()
    input_path = Path(args.input)
    output_dir = Path(args.output_dir)
    cell_m = args.cell_km * 1000
    radius_m = args.radius_km * 1000

    points = read_points(input_path, args.lon_column, args.lat_column)
    points_projected = points.to_crs(args.projection)
    grid = build_grid(points_projected, cell_m, radius_m, args.projection)
    grid = summarize_within_grid(
        grid,
        points_projected,
        args.country_column,
        args.year_column,
        args.quarter_column,
    )
    grid = summarize_neighbors(grid, points_projected, radius_m, args.country_column)
    write_outputs(grid, output_dir)


if __name__ == "__main__":
    main()
