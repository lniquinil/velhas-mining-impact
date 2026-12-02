"""Correlações, modelo e resumo -> arquivos usados pelo app"""
import json

import _path  # noqa: F401
import pandas as pd

from velhas import analysis
from velhas.config import (CORRELATIONS_FILE, METRICS_FILE, PREDICTIONS_FILE, SAMPLES_FILE,
                           STATIONS_FILE)

if __name__ == "__main__":
    samples, stations = pd.read_parquet(SAMPLES_FILE), pd.read_parquet(STATIONS_FILE)
    merged = samples.merge(stations.drop(columns=["lat", "lon"]), on="estacao",
                           validate="many_to_one")
    corr = analysis.correlations(samples, stations)
    metrics, pred = analysis.evaluate(merged)
    metrics["season"] = analysis.season_ratio(samples)
    metrics["mn_group_median"] = analysis.group_medians(samples, stations)
    corr.to_parquet(CORRELATIONS_FILE, index=False)
    pred.to_parquet(PREDICTIONS_FILE, index=False)
    METRICS_FILE.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics, indent=2))
    print(corr.sort_values("rho", key=abs, ascending=False).head(25).to_string())
    print(corr["significativo"].sum(), "correlações significativas de", len(corr))
