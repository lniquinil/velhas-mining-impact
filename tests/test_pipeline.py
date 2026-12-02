import geopandas as gpd
import pandas as pd
import pytest
from shapely.geometry import Point, box

from velhas.config import PARAMS
from velhas.igam import DATE, LAT, LON, SIGN, STATION, UPGRH, build_samples, parse_sheet
from velhas.mining import mining_pressure

MN = PARAMS["mn_total"]


def raw(rows):
    columns = [STATION, DATE, UPGRH, LAT, LON] + [c for p in PARAMS.values() for c in (p, SIGN + p)]
    return pd.DataFrame(rows).reindex(columns=columns)


def row(station="BV001", date="2020-01-02", upgrh="SF5 - Rio das Velhas", mn=1.0, sign=None):
    return {STATION: station, DATE: pd.Timestamp(date), UPGRH: upgrh, LAT: -19, LON: -44,
            MN: mn, SIGN + MN: sign}


@pytest.mark.parametrize("blank_rows", [0, 1, 3])
def test_header_can_be_on_any_of_the_first_rows(blank_rows):
    sheet = pd.DataFrame([["RELATÓRIO", None, None]] * blank_rows
                         + [[STATION, DATE, MN], ["BV001", "2021-01-01", 0.5]])
    out = parse_sheet(sheet)
    assert len(out) == 1 and out[DATE].iloc[0] == "2021-01-01" and out[MN].iloc[0] == 0.5


def test_below_limit_uses_half_and_is_flagged():
    out = build_samples(raw([row(mn="0,02", sign="<")]))
    assert out["mn_total"].iloc[0] == 0.01 and out["mn_total_abaixo_limite"].iloc[0]


def test_stations_without_basin_are_found_by_code():
    out = build_samples(raw([row(), row(date="2023-01-01", upgrh=None),
                             row("XX001", upgrh="SF1")]))
    assert len(out) == 2 and set(out["estacao"]) == {"BV001"}


def test_duplicate_files_count_once_and_conflicts_stop():
    assert len(build_samples(raw([row(), row()]))) == 1
    with pytest.raises(ValueError):
        build_samples(raw([row(mn=1), row(mn=2)]))


def test_missing_date_stops():
    with pytest.raises(ValueError, match="sem data"):
        build_samples(raw([{**row(), DATE: None}]))


def test_mining_counts_processes_once_and_ignores_requests():
    crs = "EPSG:31983"
    st = gpd.GeoDataFrame({"estacao": ["A"], "lat": [0], "lon": [0]},
                          geometry=[Point(500000, 7800000)], crs=crs)
    sq = box(500000, 7800000, 500100, 7800100)  # 1 ha
    mining = gpd.GeoDataFrame(
        {"PROCESSO": ["1", "1", "2", "3"],
         "FASE": ["CONCESSÃO DE LAVRA"] * 2 + ["REQUERIMENTO DE LAVRA", "CONCESSÃO DE LAVRA"]},
        geometry=[sq, sq, sq, box(600000, 7800000, 600100, 7800100)], crs=crs)
    out = mining_pressure(st, mining, [10]).iloc[0]
    assert out["n_lavra_10km"] == 1 and out["n_outros_10km"] == 1
    assert out["area_lavra_ha_10km"] == pytest.approx(1)
