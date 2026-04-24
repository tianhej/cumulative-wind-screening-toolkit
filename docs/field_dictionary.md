# Field Dictionary

## Generic Screening Grid

| Field | Meaning |
|---|---|
| `grid_id` | Unique screening-grid identifier. |
| `wind_count` | Number of wind features assigned to the grid cell. |
| `neighbor_wind_count` | Wind features within the configured neighboring radius. |
| `grid_country` | Modal country or jurisdiction of features inside the grid cell, if supplied. |
| `first_observed_year` | Earliest observed year among features inside the grid cell, if supplied. |
| `bounded_neighbor_wind_count` | Neighboring wind count restricted to the grid's modal country or jurisdiction. |
| `unbounded_neighbor_wind_count` | Neighboring wind count ignoring country or jurisdiction boundaries. |
| `crossborder_hidden_neighbor_wind_count` | Difference between unbounded and bounded neighboring wind count. |
| `crossborder_hidden_share` | Hidden neighboring count divided by unbounded neighboring count. |
| `boundary_screening_prompt` | First-pass prompt for whether boundary truncation requires attention. |
| `center_lon` | Grid centroid longitude. |
| `center_lat` | Grid centroid latitude. |

## Reading Key

| Field | Meaning |
|---|---|
| `map_class` | Class name shown in the Figure 6 reading key. |
| `evidence_pattern` | Objective evidence pattern represented by the class. |
| `n_share` | Number and share reported for the manuscript layer. |
| `reading_prompt` | First review question opened by the evidence pattern. |

## Corridor Watchlist

| Field | Meaning |
|---|---|
| `rank` | Rank by affected grids in the manuscript diagnostic. |
| `corridor` | Country-pair corridor. |
| `affected_grids` | Occupied 10-km grids affected by boundary truncation. |
| `affected_surface_km2` | Affected screening surface, approximating each grid as 100 km2. |
| `note` | Interpretation note. |
