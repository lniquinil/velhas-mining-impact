"""Quanto de mineração existe em volta de cada estação."""
import geopandas as gpd
import pandas as pd

from .config import CRS_METERS, GROUP_METRIC, GROUPS, PHASE_MINING, RADII_KM


def mining_pressure(stations: gpd.GeoDataFrame, mining: gpd.GeoDataFrame,
                    radii_km=RADII_KM) -> pd.DataFrame:
    """Uma linha por estação.

    n_lavra: processos distintos com concessão de lavra (autorização para minerar)
    n_outros: processos distintos nas demais fases (pesquisa, pedidos etc.)
    area_lavra_ha: área concedida dentro do raio, sem contar sobreposição duas vezes
    """
    st = stations.to_crs(CRS_METERS)
    mn = mining.to_crs(CRS_METERS).copy()
    mn["geometry"] = mn.geometry.make_valid()
    is_mining = mn["FASE"].str.strip().str.upper().eq(PHASE_MINING)
    if not is_mining.any():
        raise ValueError(f"Nenhum processo na fase {PHASE_MINING}")
    lavra, others = mn[is_mining], mn[~is_mining]

    rows = []
    for _, s in st.iterrows():
        row = {"estacao": s["estacao"], "lat": s["lat"], "lon": s["lon"]}
        for r in radii_km:
            circle = s.geometry.buffer(r * 1000)
            near = lavra.iloc[lavra.sindex.query(circle, predicate="intersects")]
            near_o = others.iloc[others.sindex.query(circle, predicate="intersects")]
            row[f"n_lavra_{r}km"] = near["PROCESSO"].nunique()
            row[f"n_outros_{r}km"] = near_o["PROCESSO"].nunique()
            area = near.geometry.intersection(circle).union_all().area if len(near) else 0.0
            row[f"area_lavra_ha_{r}km"] = area / 10_000
        rows.append(row)
    return pd.DataFrame(rows)


def add_groups(df: pd.DataFrame) -> pd.DataFrame:
    """Três grupos de tamanho parecido, pela contagem em 25 km."""
    df = df.copy()
    df["grupo"] = pd.qcut(df[GROUP_METRIC], 3, labels=GROUPS).astype(str)
    return df
