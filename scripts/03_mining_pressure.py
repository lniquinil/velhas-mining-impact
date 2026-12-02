"""Amostras + SIGMINE -> data/processed/stations.parquet"""
import _path  # noqa: F401
import geopandas as gpd
import pandas as pd

from velhas.config import SAMPLES_FILE, SIGMINE_FILE, STATIONS_FILE
from velhas.mining import add_groups, mining_pressure

if __name__ == "__main__":
    st = pd.read_parquet(SAMPLES_FILE).groupby("estacao")[["lat", "lon"]].first().reset_index()
    if st[["lat", "lon"]].isna().any().any():
        raise ValueError("Há estações sem coordenadas")
    st = gpd.GeoDataFrame(st, geometry=gpd.points_from_xy(st["lon"], st["lat"]), crs="EPSG:4674")
    out = add_groups(mining_pressure(st, gpd.read_file(SIGMINE_FILE)))
    out.to_parquet(STATIONS_FILE, index=False)
    print(out.describe().T.round(1).to_string())
    print(out.groupby("grupo")["n_lavra_25km"].agg(["count", "min", "max"]))
