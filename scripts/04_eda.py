# -*- coding: utf-8 -*-
"""
EDA — Análise exploratória: qualidade da água × pressão minerária.

Gera:
  - Série temporal dos parâmetros-chave por estação e por grupo de pressão
  - Correlações de Spearman entre métricas ANM e parâmetros de qualidade
  - Dataset limpo para o modelo preditivo

Saídas:
  data/processed/igam_clean.parquet   — dataset limpo para modelagem
  data/processed/correlations.parquet — matriz de correlações
"""

import sys
import pandas as pd
import numpy as np
from pathlib import Path
from scipy import stats
import warnings
warnings.filterwarnings("ignore")

if sys.stdout.encoding != 'utf-8':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

INPUT  = Path("data/processed/igam_anm_merged.parquet")
OUTPUT = Path("data/processed")

# Parâmetros de qualidade com relevância para mineração de ferro
# (nome no IGAM → nome curto para análise)
PARAMS_ALVO = {
    "Ferro dissolvido":             "fe_diss",
    "Ferro total":                  "fe_total",
    "Turbidez":                     "turbidez",
    "pH in loco":                   "ph",
    "Oxigênio dissolvido":          "od",
    "Condutividade elétrica in loco": "condutividade",
    "Sólidos em suspensão totais":  "sst",
    "Manganês total":               "mn_total",
    "Alumínio dissolvido":          "al_diss",
    "Arsênio total":                "as_total",
    "Demanda Bioquímica de Oxigênio": "dbo",
    "Fósforo total":                "p_total",
    "Nitrato":                      "nitrato",
}

# Colunas de pressão minerária
PRESSAO_COLS = [
    "n_processos_10km",
    "n_processos_25km",
    "n_processos_50km",
    "area_ha_10km",
    "area_ha_25km",
    "area_ha_50km",
]


# ── Carregamento e limpeza ────────────────────────────────────────────────────

def load_and_clean(path: Path) -> pd.DataFrame:
    df = pd.read_parquet(path)
    print(f"Carregado: {len(df):,} registros, {df.columns.nunique()} colunas")

    # --- Data ---
    if "Data de Amostragem" in df.columns:
        df["data"] = pd.to_datetime(df["Data de Amostragem"], dayfirst=True, errors="coerce")
    elif "Ano" in df.columns:
        anos = pd.to_numeric(df["Ano"], errors="coerce")
        df["data"] = pd.to_datetime(
            anos.where(anos.between(1990, 2030)).apply(
                lambda x: f"{int(x)}-01-01" if pd.notna(x) else None
            ), errors="coerce"
        )

    df["ano"] = df["data"].dt.year
    df["mes"] = df["data"].dt.month

    print(f"  Período: {df['data'].min().date()} -> {df['data'].max().date()}")
    print(f"  Registros com data válida: {df['data'].notna().sum():,}")

    # --- Parâmetros de qualidade ---
    params_encontrados = {}
    for nome_igam, nome_curto in PARAMS_ALVO.items():
        if nome_igam in df.columns:
            # Converter para numérico (remove "<0.01" e similares)
            serie = df[nome_igam].astype(str).str.replace(",", ".", regex=False)
            serie = serie.str.extract(r"([\d.]+)")[0]
            df[nome_curto] = pd.to_numeric(serie, errors="coerce")
            n_valid = df[nome_curto].notna().sum()
            params_encontrados[nome_curto] = n_valid
            print(f"  {nome_curto:20s}: {n_valid:,} valores válidos ({100*n_valid/len(df):.0f}%)")
        else:
            print(f"  {nome_curto:20s}: COLUNA NAO ENCONTRADA ('{nome_igam}')")

    # --- Pressão minerária ---
    pressao_ok = [c for c in PRESSAO_COLS if c in df.columns]
    print(f"\n  Colunas de pressão disponíveis: {pressao_ok}")

    # Grupo de pressão (baixa/média/alta) baseado em n_processos_25km
    if "n_processos_25km" in df.columns:
        p25 = df["n_processos_25km"].fillna(0)
        df["grupo_pressao"] = pd.cut(
            p25,
            bins=[-1, 500, 1500, np.inf],
            labels=["baixa", "media", "alta"]
        )
        print(f"\n  Distribuição por grupo de pressão (25km):")
        print(df["grupo_pressao"].value_counts().to_string())

    return df, list(params_encontrados.keys())


# ── Análise de correlação ─────────────────────────────────────────────────────

def compute_correlations(df: pd.DataFrame, param_cols: list, pressao_cols: list) -> pd.DataFrame:
    """
    Correlação de Spearman entre cada parâmetro de qualidade e cada métrica de pressão.
    Usa apenas registros com ambas as colunas preenchidas.
    """
    results = []
    for param in param_cols:
        if param not in df.columns:
            continue
        for pressao in pressao_cols:
            if pressao not in df.columns:
                continue
            mask = df[param].notna() & df[pressao].notna()
            n = mask.sum()
            if n < 30:
                continue
            rho, pval = stats.spearmanr(df.loc[mask, pressao], df.loc[mask, param])
            results.append({
                "parametro": param,
                "pressao": pressao,
                "n": n,
                "rho": round(rho, 4),
                "pval": round(pval, 6),
                "significativo": pval < 0.05,
            })

    corr_df = pd.DataFrame(results)
    if corr_df.empty:
        print("AVISO: Nenhuma correlação calculada.")
        return corr_df

    # Ordenar por |rho| decrescente
    corr_df = corr_df.reindex(
        corr_df["rho"].abs().sort_values(ascending=False).index
    )

    print(f"\nTop 15 correlações (|rho| > 0.1, p < 0.05):")
    sig = corr_df[corr_df["significativo"] & (corr_df["rho"].abs() > 0.1)]
    print(sig.head(15)[["parametro", "pressao", "n", "rho", "pval"]].to_string(index=False))

    return corr_df


# ── Série temporal por grupo de pressão ──────────────────────────────────────

def analyze_time_series(df: pd.DataFrame, param_cols: list) -> None:
    """
    Mostra médias anuais dos parâmetros, separadas por grupo de pressão.
    Identifica parâmetros com maior divergência entre grupos.
    """
    if "grupo_pressao" not in df.columns or "ano" not in df.columns:
        return

    print("\nMedia anual por grupo de pressao (2010-2025):")
    df_recent = df[df["ano"].between(2010, 2025)]

    for param in param_cols:
        if param not in df.columns:
            continue
        grp = df_recent.groupby("grupo_pressao")[param].median()
        if grp.notna().sum() < 2:
            continue
        baixa = grp.get("baixa", np.nan)
        alta  = grp.get("alta", np.nan)
        if pd.notna(baixa) and pd.notna(alta) and baixa > 0:
            ratio = alta / baixa
            print(f"  {param:20s} | baixa={baixa:.3f} | alta={alta:.3f} | ratio={ratio:.2f}x")


# ── Dataset limpo para modelagem ─────────────────────────────────────────────

def build_model_dataset(df: pd.DataFrame, param_cols: list) -> pd.DataFrame:
    """
    Seleciona colunas relevantes e remove linhas sem dado de pressão ou data.
    """
    keep = ["Estação", "data", "ano", "mes", "grupo_pressao"] + PRESSAO_COLS + param_cols
    keep = [c for c in keep if c in df.columns]
    df_model = df[keep].copy()

    # Remover linhas sem data E sem pressão
    df_model = df_model[df_model["data"].notna() | df_model["n_processos_25km"].notna()]

    print(f"\nDataset para modelagem: {len(df_model):,} registros, {len(df_model.columns)} colunas")
    return df_model


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("=" * 55)
    print("EDA — IGAM x ANM: QUALIDADE DA AGUA x MINERACAO")
    print("=" * 55)

    df, param_cols = load_and_clean(INPUT)

    pressao_cols = [c for c in PRESSAO_COLS if c in df.columns]

    # Correlações
    print(f"\n{'='*55}")
    print("CORRELACOES DE SPEARMAN")
    print("=" * 55)
    corr_df = compute_correlations(df, param_cols, pressao_cols)

    if not corr_df.empty:
        out_corr = OUTPUT / "correlations.parquet"
        corr_df.to_parquet(out_corr, index=False)
        print(f"\n[OK] Salvo: {out_corr}")

    # Série temporal
    print(f"\n{'='*55}")
    print("SERIE TEMPORAL POR GRUPO DE PRESSAO")
    print("=" * 55)
    analyze_time_series(df, param_cols)

    # Dataset limpo
    df_model = build_model_dataset(df, param_cols)
    out_model = OUTPUT / "igam_clean.parquet"
    df_model.to_parquet(out_model, index=False)
    print(f"[OK] Salvo: {out_model}")

    print("\n[OK] EDA concluida.")
    print("  Proximo passo: script 05_model.py (modelo preditivo)")


if __name__ == "__main__":
    main()
