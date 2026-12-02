# -*- coding: utf-8 -*-
"""
Baixa os processos minerários de MG (ANM/SIGMINE) e salva em GeoPackage.

Os registros são pedidos por OBJECTID, não por página (resultOffset): a versão
paginada salvou 51 cópias dos mesmos 1.000 processos. O arquivo só é substituído
se tudo o que o servidor anunciou tiver chegado, sem repetição.

Fonte: https://geo.anm.gov.br/arcgis/rest/services/SIGMINE/dados_anm/FeatureServer/0
"""

import sys
import time
from pathlib import Path

import geopandas as gpd
import requests
import truststore

# Usa os certificados do sistema operacional; a verificação continua ligada.
truststore.inject_into_ssl()

BASE_URL = (
    "https://geo.anm.gov.br/arcgis/rest/services/SIGMINE/dados_anm/FeatureServer/0/query"
)
OUTPUT_FILE = Path(__file__).resolve().parent.parent / "data/raw/anm/sigmine_MG.gpkg"
LAYER = "processos_minerarios"
UF = "MG"
BATCH_SIZE = 500
MAX_TRIES = 5


def query(params: dict) -> dict:
    """Consulta a API com novas tentativas. Falha de vez = exceção, nunca lacuna."""
    for attempt in range(1, MAX_TRIES + 1):
        try:
            r = requests.post(BASE_URL, data=params, timeout=120)
            r.raise_for_status()
            data = r.json()
            # O ArcGIS devolve erros com status HTTP 200
            if "error" in data:
                raise RuntimeError(f"Erro da API: {data['error']}")
            return data
        except (requests.RequestException, ValueError, RuntimeError) as e:
            if attempt == MAX_TRIES:
                raise
            print(f"  tentativa {attempt} falhou ({e}); repetindo...")
            time.sleep(2**attempt)


def fetch_ids(uf: str) -> list[int]:
    data = query({"where": f"UF='{uf}'", "returnIdsOnly": "true", "f": "json"})
    return sorted(data["objectIds"])


def fetch_batch(ids: list[int]) -> list[dict]:
    data = query({
        "objectIds": ",".join(map(str, ids)),
        "outFields": "*",
        "returnGeometry": "true",
        "outSR": "4326",
        "f": "geojson",
    })
    return data.get("features", [])


def validate(received_ids: list[int], expected_ids: list[int]) -> None:
    """Exige exatamente os registros anunciados, cada um uma única vez."""
    if len(received_ids) != len(set(received_ids)):
        raise ValueError(
            f"Registros repetidos: {len(received_ids):,} recebidos, "
            f"{len(set(received_ids)):,} distintos"
        )
    missing = set(expected_ids) - set(received_ids)
    extra = set(received_ids) - set(expected_ids)
    if missing or extra:
        raise ValueError(f"Faltam {len(missing):,} registros; sobram {len(extra):,}")


def download(uf: str = UF) -> gpd.GeoDataFrame:
    ids = fetch_ids(uf)
    if not ids:
        raise ValueError(f"Nenhum processo encontrado para {uf}")
    print(f"Processos em {uf}: {len(ids):,}")

    features = []
    for i in range(0, len(ids), BATCH_SIZE):
        features.extend(fetch_batch(ids[i:i + BATCH_SIZE]))
        print(f"  {len(features):,}/{len(ids):,}", flush=True)
        time.sleep(0.3)  # não sobrecarregar o servidor

    validate([f["properties"]["OBJECTID"] for f in features], ids)

    gdf = gpd.GeoDataFrame.from_features(features, crs="EPSG:4326")
    gdf = gdf.rename(columns={c: c.upper() for c in gdf.columns if c != "geometry"})
    return gdf


def save(gdf: gpd.GeoDataFrame, path: Path = OUTPUT_FILE) -> None:
    """Grava num arquivo temporário e troca no final: nunca deixa um pela metade."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.stem + "_tmp.gpkg")
    tmp.unlink(missing_ok=True)
    gdf.to_file(tmp, driver="GPKG", layer=LAYER)
    tmp.replace(path)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    gdf = download()
    save(gdf)
    print(f"\nSalvo: {OUTPUT_FILE} ({len(gdf):,} registros, "
          f"{gdf['PROCESSO'].nunique():,} processos distintos)")
    print(gdf["FASE"].value_counts().to_string())


if __name__ == "__main__":
    main()
