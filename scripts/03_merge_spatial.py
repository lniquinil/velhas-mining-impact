# -*- coding: utf-8 -*-
"""
Cruzamento espacial: estações IGAM × concessões minerárias ANM (SIGMINE).

Lógica:
  1. Carregar estações IGAM com coordenadas (lat/lon do Formato B)
  2. Carregar concessões ANM (MG), filtrar pela bacia do Rio das Velhas
     usando bounding box aproximado + municípios do QF
  3. Para cada estação, calcular:
     - Número de concessões ativas num buffer de R km (padrão: 10, 25, 50 km)
     - Área total de concessão (ha) no buffer
     - Substância dominante no buffer (ferro, ouro, etc.)
  4. Fazer join com o DataFrame IGAM completo por código de estação
  5. Salvar em data/processed/igam_anm_merged.parquet

Saída: data/processed/igam_anm_merged.parquet
"""

import geopandas as gpd
import pandas as pd
import numpy as np
from pathlib import Path
from shapely.geometry import Point
import warnings
warnings.filterwarnings("ignore")

# ── Configurações ─────────────────────────────────────────────────────────────
IGAM_PARQUET = Path("data/processed/igam_velhas_consolidado.parquet")
ANM_GPKG     = Path("data/raw/anm/sigmine_MG.gpkg")
OUTPUT_DIR   = Path("data/processed")

# Buffers em metros (WGS84 → projetar para SIRGAS 2000 / UTM zone 23S)
BUFFER_RADII_KM = [10, 25, 50]
CRS_UTM = "EPSG:31983"   # SIRGAS 2000 / UTM zone 23S

# Bounding box aproximado da bacia do Rio das Velhas (graus decimais)
# Cobre do QF até a confluência com o São Francisco
VELHAS_BBOX = (-44.8, -21.0, -43.2, -17.0)  # (lon_min, lat_min, lon_max, lat_max)

# Palavras-chave em FASE (encoding-agnostic via str.contains)
FASES_ATIVAS_KEYWORDS = ["Pesquisa", "Lavra", "Licen", "Extra", "Garimpeira"]

# Substâncias associadas à mineração de impacto no QF
SUBS_RELEVANTES = {
    "FERRO",
    "OURO",
    "BAUXITA",
    "MANGANÊS",
    "ZINCO",
    "CHUMBO",
    "COBRE",
    "NÍQUEL",
    "AREIA",
    "ARGILA",
}


# ── Carregamento e limpeza ────────────────────────────────────────────────────

def load_igam_stations(path: Path) -> gpd.GeoDataFrame:
    """
    Extrai estações únicas do IGAM com coordenadas.
    Retorna GeoDataFrame com uma linha por estação.
    """
    df = pd.read_parquet(path)
    print(f"IGAM carregado: {len(df):,} registros, {df['Estação'].nunique()} estações")

    # Colunas de coordenada — podem ter nomes variados
    lat_col = next((c for c in df.columns if "Latitude" in c and "Decimal" in c), None)
    lon_col = next((c for c in df.columns if "Longitude" in c and "Decimal" in c), None)

    if lat_col is None or lon_col is None:
        # Tentar por nome exato
        lat_col = next((c for c in df.columns if "Lat" in c), None)
        lon_col = next((c for c in df.columns if "Lon" in c), None)

    if lat_col is None or lon_col is None:
        raise ValueError(f"Colunas de coordenada não encontradas. Disponíveis: {list(df.columns)}")

    print(f"  Usando: '{lat_col}' / '{lon_col}'")

    # Estações com coordenadas
    coords = df.groupby("Estação")[[lat_col, lon_col]].first().reset_index()
    coords[lat_col] = pd.to_numeric(coords[lat_col], errors="coerce")
    coords[lon_col] = pd.to_numeric(coords[lon_col], errors="coerce")
    coords = coords.dropna(subset=[lat_col, lon_col])

    # Sanity check: coordenadas dentro do Brasil
    coords = coords[
        (coords[lat_col].between(-35, 5)) &
        (coords[lon_col].between(-75, -30))
    ]

    gdf = gpd.GeoDataFrame(
        coords,
        geometry=gpd.points_from_xy(coords[lon_col], coords[lat_col]),
        crs="EPSG:4326"
    )
    gdf = gdf.rename(columns={lat_col: "lat", lon_col: "lon"})

    print(f"  Estações com coordenadas válidas: {len(gdf)} de {df['Estação'].nunique()}")
    return gdf


def fix_encoding(series: pd.Series) -> pd.Series:
    """
    Tenta corrigir mojibake Latin-1→UTF-8 em colunas de texto do ANM.
    Ex: 'CONCESS\xc3\x83O' → 'CONCESSÃO'
    """
    def try_fix(val):
        if not isinstance(val, str):
            return val
        try:
            return val.encode("latin-1").decode("utf-8")
        except Exception:
            return val
    return series.apply(try_fix)


def load_anm(path: Path) -> gpd.GeoDataFrame:
    """
    Carrega concessões ANM e filtra pela região de interesse.
    """
    print(f"\nCarregando ANM: {path}")
    gdf = gpd.read_file(path)
    print(f"  Total MG: {len(gdf):,} processos")

    # Normalizar nomes de coluna (preservando referência de geometria)
    gdf.columns = [c.strip().upper() for c in gdf.columns]
    gdf = gdf.set_geometry("GEOMETRY")

    # Corrigir encoding das colunas de texto
    for col in ["FASE", "SUBS", "NOME", "USO"]:
        if col in gdf.columns:
            gdf[col] = fix_encoding(gdf[col])

    print(f"  Colunas: {list(gdf.columns)}")

    # Remover geometrias nulas/inválidas
    gdf = gdf[gdf.geometry.notna() & gdf.geometry.is_valid]
    print(f"  Geometrias válidas: {len(gdf):,}")

    # Filtrar bbox do Velhas
    lon_min, lat_min, lon_max, lat_max = VELHAS_BBOX
    centroids = gdf.geometry.centroid
    mask = (
        (centroids.x.between(lon_min - 0.5, lon_max + 0.5)) &
        (centroids.y.between(lat_min - 0.5, lat_max + 0.5))
    )
    gdf_velhas_region = gdf[mask].copy()
    print(f"  Processos na região Velhas (+buffer): {len(gdf_velhas_region):,}")

    if "FASE" in gdf_velhas_region.columns:
        print(f"\n  Fases na região:")
        print(gdf_velhas_region["FASE"].value_counts().head(8).to_string())

    if "SUBS" in gdf_velhas_region.columns:
        print(f"\n  Top substâncias:")
        print(gdf_velhas_region["SUBS"].value_counts().head(10).to_string())

    return gdf_velhas_region


# ── Cruzamento espacial ───────────────────────────────────────────────────────

def compute_mining_pressure(
    stations: gpd.GeoDataFrame,
    mining: gpd.GeoDataFrame,
    radii_km: list[int]
) -> pd.DataFrame:
    """
    Para cada estação, calcula métricas de pressão minerária em múltiplos buffers.
    Retorna DataFrame com uma linha por estação.
    """
    # Projetar para UTM (metros)
    stations_utm = stations.to_crs(CRS_UTM)
    mining_utm = mining.to_crs(CRS_UTM)

    # Filtrar fases ativas (encoding-agnostic)
    if "FASE" in mining_utm.columns:
        pattern = "|".join(FASES_ATIVAS_KEYWORDS)
        mask_ativa = mining_utm["FASE"].str.contains(pattern, case=False, na=False)
        mining_ativas = mining_utm[mask_ativa].copy()
        print(f"\n  Processos ativos/relevantes na região: {len(mining_ativas):,}")
    else:
        mining_ativas = mining_utm.copy()

    results = []

    for idx, station in stations_utm.iterrows():
        row = {"Estação": station["Estação"], "lat": station["lat"], "lon": station["lon"]}

        for r_km in radii_km:
            r_m = r_km * 1000
            buffer = station.geometry.buffer(r_m)

            # Interseção com concessões
            nearby = mining_ativas[mining_ativas.geometry.intersects(buffer)]

            row[f"n_processos_{r_km}km"] = len(nearby)

            if "AREA_HA" in nearby.columns:
                row[f"area_ha_{r_km}km"] = pd.to_numeric(nearby["AREA_HA"], errors="coerce").sum()
            else:
                row[f"area_ha_{r_km}km"] = np.nan

            if "SUBS" in nearby.columns and len(nearby) > 0:
                # Substância mais comum no buffer
                row[f"subs_dom_{r_km}km"] = nearby["SUBS"].mode().iloc[0] if len(nearby) > 0 else None
                # Flag de mineração de ferro próxima
                row[f"tem_ferro_{r_km}km"] = nearby["SUBS"].str.upper().str.contains("FERRO", na=False).any()
            else:
                row[f"subs_dom_{r_km}km"] = None
                row[f"tem_ferro_{r_km}km"] = False

        results.append(row)

        if (idx + 1) % 20 == 0:
            print(f"  Processadas {idx + 1}/{len(stations_utm)} estações...")

    return pd.DataFrame(results)


# ── Join com dados IGAM ───────────────────────────────────────────────────────

def merge_with_igam(igam_path: Path, pressure_df: pd.DataFrame) -> pd.DataFrame:
    """Faz join das métricas de pressão minerária com os dados temporais IGAM."""
    df = pd.read_parquet(igam_path)
    df_merged = df.merge(pressure_df, on="Estação", how="left")
    print(f"\nJoin IGAM × ANM:")
    print(f"  Registros IGAM: {len(df):,}")
    print(f"  Após join: {len(df_merged):,}")
    pct_com_pressao = df_merged["n_processos_25km"].notna().mean() * 100
    print(f"  Com dados de pressão (25km): {pct_com_pressao:.0f}%")
    return df_merged


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("=" * 55)
    print("CRUZAMENTO ESPACIAL IGAM × ANM")
    print("=" * 55)

    # 1. Estações IGAM
    print("\n[1] Carregando estações IGAM...")
    stations = load_igam_stations(IGAM_PARQUET)

    # 2. Concessões ANM
    print("\n[2] Carregando dados ANM...")
    mining = load_anm(ANM_GPKG)

    if mining.empty:
        print("ERRO: Nenhum dado ANM carregado. Verifique o arquivo sigmine_MG.gpkg")
        return

    # 3. Pressão minerária por estação
    print(f"\n[3] Calculando pressão minerária (buffers: {BUFFER_RADII_KM} km)...")
    pressure = compute_mining_pressure(stations, mining, BUFFER_RADII_KM)

    # Salvar pressão por estação
    out_pressure = OUTPUT_DIR / "station_mining_pressure.parquet"
    pressure.to_parquet(out_pressure, index=False)
    print(f"\n  Salvo: {out_pressure}")

    # Preview
    print("\n  Preview (top estações por pressão a 25km):")
    print(pressure.nlargest(10, "n_processos_25km")[
        ["Estação", "n_processos_10km", "n_processos_25km", "n_processos_50km", "area_ha_25km", "subs_dom_25km"]
    ].to_string(index=False))

    # 4. Merge com série temporal IGAM
    print("\n[4] Merge com dados temporais IGAM...")
    df_merged = merge_with_igam(IGAM_PARQUET, pressure)

    out_merged = OUTPUT_DIR / "igam_anm_merged.parquet"
    df_merged.to_parquet(out_merged, index=False)
    print(f"[OK] Salvo: {out_merged}")

    print("\n[OK] Cruzamento concluido.")
    print("  Proximo passo: script 04_eda.py (analise exploratoria e correlacoes)")


if __name__ == "__main__":
    main()
