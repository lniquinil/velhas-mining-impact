"""Nomes, caminhos e escolhas usados tanto pelo pipeline quanto pelo app."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IGAM_DIR = ROOT / "data/raw/igam"
SIGMINE_FILE = ROOT / "data/raw/anm/sigmine_MG.gpkg"
PROCESSED = ROOT / "data/processed"
SAMPLES_FILE = PROCESSED / "samples.parquet"
STATIONS_FILE = PROCESSED / "stations.parquet"
CORRELATIONS_FILE = PROCESSED / "correlations.parquet"
PREDICTIONS_FILE = PROCESSED / "model_predictions.parquet"
METRICS_FILE = PROCESSED / "metrics.json"

# Código curto -> coluna nas planilhas do IGAM
PARAMS = {
    "mn_total": "Manganês total",
    "fe_diss": "Ferro dissolvido",
    "fe_total": "Ferro total",
    "turbidez": "Turbidez",
    "ph": "pH in loco",
    "od": "Oxigênio dissolvido",
    "condutividade": "Condutividade elétrica in loco",
    "sst": "Sólidos em suspensão totais",
    "al_diss": "Alumínio dissolvido",
    "as_total": "Arsênio total",
    "dbo": "Demanda Bioquímica de Oxigênio",
    "p_total": "Fósforo total",
    "nitrato": "Nitrato",
}

RADII_KM = (10, 25, 50)
CRS_METERS = "EPSG:31983"  # SIRGAS 2000 / UTM 23S
PHASE_MINING = "CONCESSÃO DE LAVRA"
GROUPS = ("baixa", "media", "alta")
GROUP_METRIC = "n_lavra_25km"
PRESSURE_METRICS = [f"{m}_{r}km" for m in ("n_lavra", "area_lavra_ha") for r in RADII_KM]

TARGET = "mn_total"
FEATURES = PRESSURE_METRICS + ["mes"]
ANALYSIS_START = 2007  # a rede era bem menor antes disso
MIN_SAMPLES = 5        # por estação, para usar a mediana dela
MIN_STATIONS = 30      # por correlação

# Coordenada oficial cai muito longe da bacia (longitude -45,89); sem outra fonte, fica fora
EXCLUDED_STATIONS = {"BV131"}
