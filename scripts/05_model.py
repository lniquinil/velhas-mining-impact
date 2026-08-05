# -*- coding: utf-8 -*-
"""
Modelo preditivo: concentração de manganês total ~ pressão minerária + sazonalidade.

Abordagem:
  - Features: n_processos_25km, area_ha_25km, tem_ferro_25km, mes (sazonalidade),
               lat, lon (localização)
  - Target: mn_total (mg/L)
  - Modelos: Random Forest + baseline linear (para comparação)
  - Avaliação: R², RMSE, MAE + importância das features
  - Saída: modelo serializado + predições para o app

Saídas:
  data/processed/model_predictions.parquet
  data/processed/feature_importance.parquet
  app/assets/model_rf.pkl
"""

import sys
import pandas as pd
import numpy as np
from pathlib import Path
import joblib
import warnings
warnings.filterwarnings("ignore")

if sys.stdout.encoding != 'utf-8':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import cross_val_score, KFold
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

INPUT      = Path("data/processed/igam_clean.parquet")
OUTPUT_DIR = Path("data/processed")
MODEL_DIR  = Path("app/assets")
MODEL_DIR.mkdir(parents=True, exist_ok=True)

TARGET = "mn_total"
FEATURES = [
    "n_processos_10km",
    "n_processos_25km",
    "n_processos_50km",
    "area_ha_10km",
    "area_ha_25km",
    "area_ha_50km",
    "mes",
    "lat",
    "lon",
]

# ── Preparação dos dados ──────────────────────────────────────────────────────

def prepare_data(df: pd.DataFrame):
    """
    Filtra, transforma e separa features/target.
    Aplica log1p no target (distribuição tipicamente lognormal).
    """
    # Garantir colunas de pressão numéricas
    for col in ["n_processos_10km", "n_processos_25km", "n_processos_50km",
                "area_ha_10km", "area_ha_25km", "area_ha_50km"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Filtrar: precisa ter target e pelo menos um dado de pressão
    mask = df[TARGET].notna() & df["n_processos_25km"].notna()
    df_model = df[mask].copy()

    # Log1p no target (estabiliza variância)
    df_model["target"] = np.log1p(df_model[TARGET])

    # Features disponíveis
    feat_cols = [f for f in FEATURES if f in df_model.columns]
    missing = [f for f in FEATURES if f not in df_model.columns]
    if missing:
        print(f"  Features ausentes: {missing}")

    X = df_model[feat_cols].copy()
    y = df_model["target"].copy()

    print(f"  Dataset modelo: {len(X):,} amostras, {len(feat_cols)} features")
    print(f"  Target ({TARGET}) — log1p:")
    print(f"    min={y.min():.3f}, median={y.median():.3f}, max={y.max():.3f}")
    print(f"    zeros (mn=0): {(df_model[TARGET] == 0).sum():,}")

    return X, y, df_model, feat_cols


# ── Treinamento e avaliação ───────────────────────────────────────────────────

def evaluate_model(name: str, pipeline, X: pd.DataFrame, y: pd.Series) -> dict:
    """Cross-validation com 5 folds, retorna métricas."""
    cv = KFold(n_splits=5, shuffle=True, random_state=42)
    scores = cross_val_score(pipeline, X, y, cv=cv, scoring="r2")
    rmse_scores = np.sqrt(-cross_val_score(pipeline, X, y, cv=cv, scoring="neg_mean_squared_error"))

    print(f"\n  {name}:")
    print(f"    R²   = {scores.mean():.3f} ± {scores.std():.3f}")
    print(f"    RMSE = {rmse_scores.mean():.3f} ± {rmse_scores.std():.3f} (escala log1p)")

    return {
        "modelo": name,
        "r2_mean": scores.mean(),
        "r2_std": scores.std(),
        "rmse_mean": rmse_scores.mean(),
        "rmse_std": rmse_scores.std(),
    }


def train_final_model(X: pd.DataFrame, y: pd.Series, feat_cols: list):
    """Treina modelo final no dataset completo e retorna pipeline + importâncias."""
    pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("model", RandomForestRegressor(
            n_estimators=200,
            max_depth=8,
            min_samples_leaf=10,
            random_state=42,
            n_jobs=-1,
        ))
    ])
    pipeline.fit(X, y)

    # Importância das features
    importances = pipeline.named_steps["model"].feature_importances_
    fi_df = pd.DataFrame({
        "feature": feat_cols,
        "importance": importances
    }).sort_values("importance", ascending=False)

    print("\n  Importância das features:")
    print(fi_df.to_string(index=False))

    return pipeline, fi_df


# ── Predições para o app ──────────────────────────────────────────────────────

def make_predictions(pipeline, X: pd.DataFrame, df_model: pd.DataFrame, y: pd.Series) -> pd.DataFrame:
    """Gera predições no dataset completo para visualização no app."""
    y_pred_log = pipeline.predict(X)
    y_pred = np.expm1(y_pred_log)       # reverter log1p
    y_true = np.expm1(y)

    # Métricas finais (in-sample, apenas para referência)
    r2   = r2_score(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    mae  = mean_absolute_error(y_true, y_pred)
    print(f"\n  Métricas finais (in-sample):")
    print(f"    R²   = {r2:.3f}")
    print(f"    RMSE = {rmse:.3f} mg/L")
    print(f"    MAE  = {mae:.3f} mg/L")

    df_pred = df_model[["Estação", "data", "ano", "mes", "grupo_pressao",
                         "n_processos_25km", "area_ha_25km", TARGET]].copy()
    df_pred["mn_pred"] = y_pred
    df_pred["mn_residuo"] = y_true.values - y_pred

    return df_pred


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("=" * 55)
    print("MODELO PREDITIVO — Mn total ~ pressao mineraria")
    print("=" * 55)

    df = pd.read_parquet(INPUT)
    print(f"Dataset carregado: {len(df):,} registros")

    # Preparar dados
    print("\n[1] Preparando dados...")
    X, y, df_model, feat_cols = prepare_data(df)

    # Comparar modelos via cross-validation
    print("\n[2] Comparando modelos (5-fold CV)...")

    models = {
        "Ridge (baseline)": Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
            ("model", Ridge(alpha=1.0))
        ]),
        "Random Forest": Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("model", RandomForestRegressor(n_estimators=100, max_depth=8,
                                            min_samples_leaf=10, random_state=42, n_jobs=-1))
        ]),
        "Gradient Boosting": Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("model", GradientBoostingRegressor(n_estimators=100, max_depth=4,
                                                learning_rate=0.1, random_state=42))
        ]),
    }

    metrics = []
    for name, pipeline in models.items():
        m = evaluate_model(name, pipeline, X, y)
        metrics.append(m)

    metrics_df = pd.DataFrame(metrics)
    print("\n  Resumo:")
    print(metrics_df[["modelo", "r2_mean", "r2_std", "rmse_mean"]].to_string(index=False))

    # Treinar modelo final (RF)
    print("\n[3] Treinando modelo final (Random Forest)...")
    final_pipeline, fi_df = train_final_model(X, y, feat_cols)

    # Salvar
    model_path = MODEL_DIR / "model_rf.pkl"
    joblib.dump(final_pipeline, model_path)
    print(f"\n  Modelo salvo: {model_path}")

    fi_df.to_parquet(OUTPUT_DIR / "feature_importance.parquet", index=False)

    # Predições
    print("\n[4] Gerando predições...")
    df_pred = make_predictions(final_pipeline, X, df_model, y)
    df_pred.to_parquet(OUTPUT_DIR / "model_predictions.parquet", index=False)
    print(f"  Salvo: {OUTPUT_DIR / 'model_predictions.parquet'}")

    print("\n[OK] Modelo concluido.")
    print("  Proximo passo: construir o app Streamlit (app/main.py)")


if __name__ == "__main__":
    main()
