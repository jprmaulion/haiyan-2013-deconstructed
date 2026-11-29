"""
prepare_data.py: refresh the small data files "Deconstructing Haiyan" reads.

Run once from the repo folder:  python prepare_data.py

What it does
1. Builds data/haiyan_2013_track.csv, one row per 6-hourly position, with position,
   1-minute wind (knots), pressure and storm size (outer closed isobar, radius of
   maximum wind, gale-force radius by quadrant, all in nautical miles).
   Sources, best first:
     a. IBTrACS western North Pacific file (final best track);
     b. JTWC best track ("b-deck") for 31W, posted by UCAR.
   The track starts at the first position at tropical-depression strength
   (25 kt or more), the same rule used for official genesis in the Champi notebook.
   data/champi_2026_track.csv is copied from the Champi repository and is not
   rebuilt here.
2. Downloads Natural Earth 1:50m land polygons and writes
   data/land_wpac.geojson, keeping only the land shapes that touch the
   western Pacific map box, so the maps draw real coastlines offline.

The notebook itself never downloads anything. If a download fails (no
internet, blocked site), save the files by hand into data/raw/ using the
links in data/README.md and run this script again.
"""
import csv
import json
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
RAW = DATA / "raw"

IBTRACS_BASE = ("https://www.ncei.noaa.gov/data/international-best-track-archive-"
                "for-climate-stewardship-ibtracs/v04r01/access/csv/")
IBTRACS_FILES = ["ibtracs.WP.list.v04r01.csv"]
BDECK_URL = "https://hurricanes.ral.ucar.edu/repository/data/bdecks_open/2013/bwp312013.dat"
BDECK_FILE = RAW / "bwp312013.dat"
LAND_URL = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/"
            "master/geojson/ne_50m_land.geojson")
LAND_FILE = RAW / "ne_50m_land.geojson"

STORM_NAME, SEASON, ATCF_ID = "HAIYAN", 2013, "WP312013"
GENESIS_KT = 25                       # first position at tropical-depression strength
MAP_BOX = (95.0, 185.0, -5.0, 45.0)  # lon_min, lon_max, lat_min, lat_max
COLUMNS = ["iso_time", "name", "season", "lat", "lon", "wind_kt", "pres_hpa", "poci_hpa",
           "roci_nm", "rmw_nm", "r34_ne_nm", "r34_se_nm", "r34_sw_nm", "r34_nw_nm", "source"]


def fetch(url, dest):
    if dest.exists():
        print(f"  using existing {dest.relative_to(HERE)}")
        return True
    print(f"  downloading {url}")
    try:
        urllib.request.urlretrieve(url, dest)
        return True
    except Exception as err:  # network errors vary by platform
        print(f"  could not download ({err}). Save it by hand to {dest.relative_to(HERE)}.")
        return False


def _num(x):
    x = str(x).strip()
    return x if x not in {"", " "} else ""


def track_from_ibtracs(path):
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        next(reader)  # second line of IBTrACS holds units, not data
        for r in reader:
            if r["NAME"].strip().upper() != STORM_NAME or int(r["SEASON"]) != SEASON:
                continue
            if r["ISO_TIME"][11:13] not in {"00", "06", "12", "18"} or r["ISO_TIME"][14:16] != "00":
                continue  # keep the main 6-hourly positions only
            if not r["USA_WIND"].strip():
                continue
            rows.append([r["ISO_TIME"], STORM_NAME, SEASON, r["USA_LAT"] or r["LAT"],
                         r["USA_LON"] or r["LON"], int(float(r["USA_WIND"])), _num(r["USA_PRES"]), _num(r["USA_POCI"]),
                         _num(r["USA_ROCI"]), _num(r["USA_RMW"]),
                         _num(r["USA_R34_NE"]), _num(r["USA_R34_SE"]),
                         _num(r["USA_R34_SW"]), _num(r["USA_R34_NW"]),
                         f"ibtracs_v04r01_{r['TRACK_TYPE'].strip()}"])
    return rows


def _latlon(s):
    v = int(s[:-1]) / 10
    return -v if s[-1] in "SW" else v


def track_from_bdeck(path):
    """Read a JTWC b-deck. Only the 34-kt radii lines are kept. When a time has
    two lines (a stray shallow/medium-depth entry beside the main one), the line
    whose wind is closest to the previous position is kept."""
    by_time = {}
    for line in open(path, encoding="utf-8"):
        p = [x.strip() for x in line.split(",")]
        if len(p) < 20 or p[4] != "BEST" or p[11] not in {"34", "0", ""}:
            continue
        t = p[2]
        iso = f"{t[:4]}-{t[4:6]}-{t[6:8]} {t[8:10]}:00:00"
        r34 = [int(x) if x else 0 for x in p[13:17]]
        row = [iso, STORM_NAME, SEASON, _latlon(p[6]), _latlon(p[7]) % 360, int(p[8]),
               p[9], p[17], p[18], p[19], *[(r or "") for r in r34], "jtwc_bdeck_working_best_track"]
        by_time.setdefault(iso, []).append(row)
    rows, prev = [], None
    for iso in sorted(by_time):
        cands = by_time[iso]
        row = cands[0] if prev is None else min(cands, key=lambda r: abs(r[5] - prev))
        rows.append(row)
        prev = row[5]
    return rows


def build_track():
    candidates = []
    for name in IBTRACS_FILES:
        path = RAW / name
        if fetch(IBTRACS_BASE + name, path):
            rows = track_from_ibtracs(path)
            print(f"  {name}: {len(rows)} positions" + (f", last {rows[-1][0]}" if rows else ""))
            if rows:
                candidates.append(rows)
    if fetch(BDECK_URL, BDECK_FILE):
        rows = track_from_bdeck(BDECK_FILE)
        print(f"  b-deck: {len(rows)} positions" + (f", last {rows[-1][0]}" if rows else ""))
        if rows:
            candidates.append(rows)
    if not candidates:
        print(f"  no source has {STORM_NAME} {SEASON}. Keeping the current track file.")
        return
    rows = candidates[0]  # IBTrACS final best track when available, otherwise the b-deck
    start = next(i for i, r in enumerate(rows) if int(r[5]) >= GENESIS_KT)
    rows = rows[start:]
    out = DATA / "haiyan_2013_track.csv"
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(COLUMNS)
        w.writerows(rows)
    print(f"  wrote {len(rows)} positions to {out.relative_to(HERE)} "
          f"({rows[0][0]} to {rows[-1][0]}, source: {rows[-1][-1]})")


def ring_touches_box(ring):
    """True if any vertex of the ring falls inside the map box (longitudes in 0 to 360)."""
    lo0, lo1, la0, la1 = MAP_BOX
    return any(lo0 <= p[0] % 360 <= lo1 and la0 <= p[1] <= la1 for p in ring)


def trim_land():
    if not fetch(LAND_URL, LAND_FILE):
        return
    world = json.loads(LAND_FILE.read_text(encoding="utf-8"))
    keep = []
    for feat in world["features"]:
        geom = feat["geometry"]
        polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        outer = [poly[0] for poly in polys if ring_touches_box(poly[0])]
        if outer:
            keep.append({"type": "Feature", "properties": {},
                         "geometry": {"type": "MultiPolygon", "coordinates": [[r] for r in outer]}})
    out = DATA / "land_wpac.geojson"
    out.write_text(json.dumps({"type": "FeatureCollection", "features": keep}))
    print(f"  wrote {len(keep)} land shapes to {out.relative_to(HERE)}")


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    print("1. Haiyan track (IBTrACS, then JTWC b-deck)")
    build_track()
    print("2. Coastlines from Natural Earth")
    trim_land()
    sys.exit(0)
