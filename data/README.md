# Data

The notebook reads three small files from this folder and never downloads anything itself.

## haiyan_2013_track.csv (required)

Haiyan's track, one row per 6-hourly position, from its first position at tropical-depression strength (25 kt, 3 Nov 2013 06:00 UTC) to its last position in IBTrACS (11 Nov 06:00 UTC).

| Column | Meaning |
|---|---|
| `iso_time` | Time of the position, UTC |
| `name`, `season` | Storm name and year |
| `lat`, `lon` | Center position, degrees north and east |
| `wind_kt` | Maximum 1-minute sustained wind, knots (JTWC) |
| `pres_hpa` | Minimum central pressure, hPa |
| `poci_hpa` | Pressure of the outermost closed isobar, hPa |
| `roci_nm` | Radius of the outermost closed isobar, nautical miles (roughly the edge of the whole storm) |
| `rmw_nm` | Radius of maximum winds, nautical miles (roughly the eyewall) |
| `r34_ne_nm`, `r34_se_nm`, `r34_sw_nm`, `r34_nw_nm` | How far 34-knot (gale-force) winds reach in each quadrant, nautical miles; blank before the storm reached 34 kt |
| `source` | Where this version came from |

1 nautical mile = 1.852 km. The notebook converts all radii to km.

**Current version:** `ibtracs_v04r01_main`, the IBTrACS final best track (JTWC fields). `prepare_data.py` falls back to the JTWC b-deck if IBTrACS is not available.

**Sources**
- IBTrACS v04r01, western North Pacific file: https://www.ncei.noaa.gov/data/international-best-track-archive-for-climate-stewardship-ibtracs/v04r01/access/csv/ibtracs.WP.list.v04r01.csv. Dataset DOI: 10.25921/82ty-9e16. Reference: Knapp et al. (2010), Bull. Amer. Meteor. Soc. 91, 363-376, doi 10.1175/2009BAMS2755.1.
- JTWC b-deck for 31W (fallback): https://hurricanes.ral.ucar.edu/repository/data/bdecks_open/2013/bwp312013.dat

## champi_2026_track.csv (required for the comparison)

Typhoon Champi's track (JTWC working best track for 29W, 14 to 24 Oct 2026), copied unchanged from the Champi repository, `champi-2026-typhoon-runway`. Same columns as above. It is provisional and will be updated when Champi's final best track is released.

## land_wpac.geojson

Coastlines for the maps and for distances to the Philippine and Taiwanese coasts, cut down to the western Pacific.

**Original source:** Natural Earth 1:50m land, public domain
https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_land.geojson

## How the Haiyan track file was made

The notebook does not need this step; the processed file already ships here. For the record, `prepare_data.py` built it from the IBTrACS western North Pacific file as follows:

1. Keep Haiyan's rows (name HAIYAN, season 2013) and the JTWC fields (`USA_LAT`, `USA_LON`, `USA_WIND`, `USA_PRES`, `USA_POCI`, `USA_ROCI`, `USA_RMW`, `USA_R34_NE` to `USA_R34_NW`).
2. Keep the main 6-hourly positions only (00, 06, 12 and 18 UTC); IBTrACS adds 3-hourly rows by interpolation.
3. Start at the first position with winds of 25 kt or more (3 Nov 06:00 UTC), the same genesis rule as Champi.
4. Leave gale-force radii blank where IBTrACS has none; nothing is smoothed, filled in or interpolated.

If IBTrACS is unavailable it falls back to the JTWC b-deck for 31W. To rebuild: save the raw files into `data/raw/` (ignored by git, the IBTrACS file is about 115 MB) and run `python prepare_data.py`.
