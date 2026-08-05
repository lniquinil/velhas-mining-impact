# -*- coding: utf-8 -*-
"""
Download processos minerários de MG via ANM SIGMINE FeatureServer REST API.
Usa paginação (1000 features/request) e salva em GeoPackage.

Fonte: https://geo.anm.gov.br/arcgis/rest/services/SIGMINE/dados_anm/FeatureServer/0
"""

import requests
import geopandas as gpd
import pandas as pd
from shapely.geometry import shape
import json
import time
from pathlib import Path

# ── Configurações ────────────────────────────────────────────────────────────
BASE_URL = (
    "https://geo.anm.gov.br/arcgis/rest/services/SIGMINE/dados_anm/FeatureServer/0/query"
)
OUTPUT_DIR = Path("data/raw/anm")
OUTPUT_FILE = OUTPUT_DIR / "sigmine_MG.gpkg"
PAGE_SIZE = 1000
UF_FILTER = "MG"

# ── Funções ──────────────────────────────────────────────────────────────────
def get_feature_count(uf: str) -> int:
    params = {
        "where": f"UF='{uf}'",
        "returnCountOnly": "true",
        "f": "json",
    }
    r = requests.get(BASE_URL, params=params, timeout=30)
    r.raise_for_status()
    return r.json()["count"]


def fetch_page(uf: str, offset: int, page_size: int) -> list[dict]:
    params = {
        "where": f"UF='{uf}'",
        "outFields": "*",
        "returnGeometry": "true",
        "outSR": "4326",  # WGS84 — compatível com Folium
        "resultOffset": offset,
        "resultRecordCount": page_size,
        "f": "geojson",
    }
    r = requests.get(BASE_URL, params=params, timeout=60)
    r.raise_for_status()
    data = r.json()
    return data.get("features", [])


def download_sigmine(uf: str = "MG") -> gpd.GeoDataFrame:
    total = get_feature_count(uf)
    print(f"Total de processos em {uf}: {total:,}")

    all_features = []
    offset = 0
    page = 1
    total_pages = (total // PAGE_SIZE) + 1

    while offset < total:
        print(f"  Pagina {page}/{total_pages} (offset={offset})...", end=" ")
        try:
            features = fetch_page(uf, offset, PAGE_SIZE)
            all_features.extend(features)
            print(f"ok ({len(features)} features)")
        except Exception as e:
            print(f"RETRY: {e}")
            time.sleep(5)
            try:
                features = fetch_page(uf, offset, PAGE_SIZE)
                all_features.extend(features)
                print(f"ok (retry: {len(features)} features)")
            except Exception as e2:
                print(f"ERRO permanente no offset {offset}: {e2}")
                offset += PAGE_SIZE
                page += 1
                continue

        offset += PAGE_SIZE
        page += 1
        time.sleep(0.3)  # ser gentil com o servidor

    print(f"\nTotal de features coletadas: {len(all_features):,}")

    # Converter para GeoDataFrame
    gdf = gpd.GeoDataFrame.from_features(all_features, crs="EPSG:4326")

    # Limpar colunas
    gdf.columns = [c.upper() for c in gdf.columns]

    # Remover coluna 'fid' do GeoJSON (conflita com FID interno do GPKG)
    fid_cols = [c for c in gdf.columns if c.lower() == "fid"]
    if fid_cols:
        gdf = gdf.drop(columns=fid_cols)

    # Reset index para evitar FID duplicado ao salvar
    gdf = gdf.reset_index(drop=True)

    # Salvar
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    gdf.to_file(OUTPUT_FILE, driver="GPKG", layer="processos_minerarios")
    print(f"Salvo em: {OUTPUT_FILE}")
    print(f"Colunas: {list(gdf.columns)}")
    print(f"\nFases presentes:")
    print(gdf["FASE"].value_counts().to_string())

    return gdf


if __name__ == "__main__":
    gdf = download_sigmine(UF_FILTER)
    print("\nPrimerias linhas:")
    print(gdf[["PROCESSO", "FASE", "SUBS", "AREA_HA", "ANO"]].head(10).to_string())
