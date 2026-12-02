"""Correlações e modelo. A estação, e não a amostra, é a unidade independente."""
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .config import (ANALYSIS_START, FEATURES, MIN_SAMPLES, MIN_STATIONS, PARAMS,
                     PRESSURE_METRICS, TARGET)


def station_medians(samples: pd.DataFrame, param: str) -> pd.Series:
    d = samples[(samples["ano"] >= ANALYSIS_START) & samples[param].notna()]
    g = d.groupby("estacao")[param].agg(["median", "count"])
    return g.loc[g["count"] >= MIN_SAMPLES, "median"]


def correlations(samples: pd.DataFrame, stations: pd.DataFrame) -> pd.DataFrame:
    """Spearman entre a mediana de cada estação e a mineração em volta dela."""
    st = stations.set_index("estacao")
    rows = []
    for param in PARAMS:
        med = station_medians(samples, param)
        if len(med) < MIN_STATIONS:
            continue
        for metric in PRESSURE_METRICS:
            rho, p = stats.spearmanr(st.loc[med.index, metric], med)
            rows.append((param, metric, len(med), rho, p))
    df = pd.DataFrame(rows, columns=["parametro", "pressao", "n", "rho", "pval"])
    # Benjamini-Hochberg: com tantos testes, alguns dariam "significativo" por sorte
    df["qval"] = stats.false_discovery_control(df["pval"])
    df["significativo"] = df["qval"] < 0.05
    return df


def make_models() -> dict:
    return {
        "mean": DummyRegressor(),
        "ridge": make_pipeline(StandardScaler(), Ridge()),
        "rf": RandomForestRegressor(n_estimators=200, max_depth=8, min_samples_leaf=10,
                                    random_state=42, n_jobs=-1),
    }


def evaluate(samples: pd.DataFrame, repeats: int = 5):
    """Testa sempre em estações que o modelo nunca viu."""
    d = samples[(samples["ano"] >= ANALYSIS_START) & samples[TARGET].notna()].copy()
    d = d.reset_index(drop=True)
    X, y, groups = d[FEATURES], np.log1p(d[TARGET]), d["estacao"]

    scores = {name: [] for name in make_models()}
    pred_sum, importance = np.zeros(len(d)), []
    for seed in range(repeats):
        pred = {name: np.empty(len(d)) for name in scores}
        for tr, te in GroupKFold(5, shuffle=True, random_state=seed).split(X, y, groups):
            assert not set(groups[tr]) & set(groups[te])
            for name, model in make_models().items():
                model.fit(X.iloc[tr], y[tr])
                pred[name][te] = model.predict(X.iloc[te])
                if name == "rf" and seed == 0:
                    importance.append(permutation_importance(
                        model, X.iloc[te], y[te], n_repeats=5, random_state=0
                    ).importances_mean)
        for name in scores:
            scores[name].append(r2_score(y, pred[name]))
        pred_sum += pred["rf"]

    out = d[["estacao", "data", "mes", "grupo", TARGET]].copy()
    out["mn_pred"] = np.expm1(pred_sum / repeats)
    metrics = {
        "n_samples": len(d),
        "n_stations": int(groups.nunique()),
        "r2": {k: float(np.mean(v)) for k, v in scores.items()},
        "r2_min": {k: float(np.min(v)) for k, v in scores.items()},
        "r2_max": {k: float(np.max(v)) for k, v in scores.items()},
        "mae": float(mean_absolute_error(out[TARGET], out["mn_pred"])),
        "importance": dict(zip(FEATURES, np.mean(importance, axis=0).tolist())),
    }
    return metrics, out


def season_ratio(samples: pd.DataFrame) -> dict:
    """Chuva (out-mar) contra seca (abr-set), comparando cada estação com ela mesma."""
    d = samples[(samples["ano"] >= ANALYSIS_START) & samples[TARGET].notna()].copy()
    d["wet"] = d["mes"].isin([10, 11, 12, 1, 2, 3])
    g = d.groupby(["estacao", "wet"])[TARGET].agg(["median", "count"]).unstack()
    g = g[(g["count"] >= MIN_SAMPLES).all(axis=1)]
    wet, dry = g["median"][True], g["median"][False]
    return {
        "n_stations": len(g),
        "median_wet_dry_ratio": float((wet / dry).median()),
        "share_wet_higher": float((wet > dry).mean()),
        "pval": float(stats.wilcoxon(wet, dry).pvalue),
    }


def group_medians(samples: pd.DataFrame, stations: pd.DataFrame) -> dict:
    med = station_medians(samples, TARGET)
    grp = stations.set_index("estacao")["grupo"].loc[med.index]
    return med.groupby(grp).median().to_dict()
