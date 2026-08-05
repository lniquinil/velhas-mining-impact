# -*- coding: utf-8 -*-
"""
Page 3 — Predictive Model: Random Forest for Mn total.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from i18n import t, lang_selector

st.set_page_config(page_title="Predictive Model — Rio das Velhas", page_icon="🤖", layout="wide")

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "processed"

# ─── Palette ──────────────────────────────────────────────────────────────────
BG       = "#0F1419"
BG_CARD  = "#1A1F2E"
BORDER   = "#2A3142"
TEXT_1   = "#F1F5F9"
TEXT_2   = "#94A3B8"
TEXT_3   = "#64748B"

FEAT_LABELS = {
    "n_processos_50km": "# Processes (50 km)",
    "mes":              "Month (seasonality)",
    "area_ha_25km":     "Mining area (ha) 25 km",
    "n_processos_25km": "# Processes (25 km)",
    "area_ha_50km":     "Mining area (ha) 50 km",
    "n_processos_10km": "# Processes (10 km)",
    "area_ha_10km":     "Mining area (ha) 10 km",
}

MONTH_NAMES = {
    1:"Jan",2:"Feb",3:"Mar",4:"Apr",5:"May",6:"Jun",
    7:"Jul",8:"Aug",9:"Sep",10:"Oct",11:"Nov",12:"Dec"
}

# ─── CSS ──────────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] {{ font-family: 'Inter', sans-serif !important; }}
#MainMenu {{ visibility: hidden; }} footer {{ visibility: hidden; }}

.page-title {{ font-size: 1.9rem; font-weight: 800; color: {TEXT_1}; margin-bottom: 0.25rem; }}
.page-sub   {{ font-size: 0.9rem;  color: {TEXT_3}; margin-bottom: 1.5rem; }}

.metric-box {{
    background: linear-gradient(145deg, {BG_CARD}, #222838);
    border: 1px solid {BORDER};
    border-radius: 12px; padding: 1.1rem 0.8rem; text-align: center;
}}
.metric-val {{ font-size: 1.9rem; font-weight: 800; color: #F59E0B; }}
.metric-lbl {{
    font-size: 0.68rem; color: {TEXT_3};
    text-transform: uppercase; letter-spacing: 0.06em; margin-top: 0.25rem;
}}

.model-card {{
    background: {BG_CARD};
    border: 1px solid {BORDER};
    border-radius: 12px; padding: 1.2rem 1.4rem;
    font-size: 0.85rem; color: {TEXT_2}; line-height: 1.8;
}}
.model-card b {{ color: {TEXT_1}; }}

.interp-box {{
    background: {BG_CARD};
    border: 1px solid {BORDER};
    border-radius: 12px; padding: 1.3rem 1.5rem;
    font-size: 0.88rem; line-height: 1.7;
}}
</style>
""", unsafe_allow_html=True)


# ─── Language + Data ──────────────────────────────────────────────────────────
lang_selector()

@st.cache_data
def load_predictions():
    return pd.read_parquet(DATA_DIR / "model_predictions.parquet")

@st.cache_data
def load_feature_importance():
    return pd.read_parquet(DATA_DIR / "feature_importance.parquet")

df_pred = load_predictions()
fi_df   = load_feature_importance()

df_m = df_pred[["mn_total", "mn_pred"]].dropna()
r2   = r2_score(df_m["mn_total"], df_m["mn_pred"])
rmse = np.sqrt(mean_squared_error(df_m["mn_total"], df_m["mn_pred"]))
mae  = mean_absolute_error(df_m["mn_total"], df_m["mn_pred"])


# ─── Header ───────────────────────────────────────────────────────────────────
st.markdown(f'<div class="page-title">{t("model_title")}</div>', unsafe_allow_html=True)
st.markdown(f'<div class="page-sub">{t("model_sub")}</div>', unsafe_allow_html=True)


# ─── Model summary + KPIs ────────────────────────────────────────────────────
info_col, kpi_col = st.columns([2, 3])

with info_col:
    st.markdown(
        f'<div class="model-card">'
        f'<div style="font-weight:700;color:{TEXT_1};margin-bottom:0.6rem">{t("model_config")}</div>'
        f'<b>{t("model_algo")}:</b> Random Forest Regressor (sklearn)<br>'
        f'<b>{t("model_target")}:</b> Mn total, log₁p transformed<br>'
        f'<b>{t("model_features")}:</b> ANM process count + area at 10/25/50 km + month<br>'
        f'<b>{t("model_hyper")}:</b> 200 trees · max depth 8 · min leaf 10<br>'
        f'<b>{t("model_validation")}:</b> 5-fold cross-validation<br>'
        f'<b>{t("model_samples")}:</b> 5,617 records<br>'
        f'</div>',
        unsafe_allow_html=True
    )

with kpi_col:
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(
            '<div class="metric-box"><div class="metric-val">0.35</div>'
            '<div class="metric-lbl">CV R²<br>Random Forest</div></div>',
            unsafe_allow_html=True
        )
    with k2:
        st.markdown(
            f'<div class="metric-box"><div class="metric-val" style="color:{TEXT_3}">0.08</div>'
            '<div class="metric-lbl">CV R²<br>Linear baseline</div></div>',
            unsafe_allow_html=True
        )
    with k3:
        st.markdown(
            f'<div class="metric-box"><div class="metric-val">{rmse:.3f}</div>'
            '<div class="metric-lbl">In-sample RMSE<br>mg/L</div></div>',
            unsafe_allow_html=True
        )
    with k4:
        st.markdown(
            f'<div class="metric-box"><div class="metric-val">{mae:.3f}</div>'
            '<div class="metric-lbl">In-sample MAE<br>mg/L</div></div>',
            unsafe_allow_html=True
        )

st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)


# ─── Feature importance + Predicted vs Observed ──────────────────────────────
fi_col, pred_col = st.columns([1, 1])

with fi_col:
    st.markdown(f"### {t('feature_importance')}")

    fi = fi_df.copy()
    fi["label"] = fi["feature"].map(FEAT_LABELS).fillna(fi["feature"])
    fi = fi.sort_values("importance")

    fig_fi = go.Figure(go.Bar(
        x=fi["importance"], y=fi["label"], orientation="h",
        marker=dict(
            color=fi["importance"],
            colorscale=[[0, BORDER], [0.5, "#92400E"], [1, "#F59E0B"]],
            showscale=False, line=dict(width=0),
        ),
        text=[f"{v:.1%}" for v in fi["importance"]],
        textposition="outside",
        textfont=dict(color=TEXT_2, size=11),
        hovertemplate="<b>%{y}</b><br>Importance: %{x:.1%}<extra></extra>",
    ))
    fig_fi.update_layout(
        plot_bgcolor=BG, paper_bgcolor=BG,
        xaxis=dict(gridcolor=BORDER, color=TEXT_2, tickformat=".0%", range=[0, fi["importance"].max() * 1.25]),
        yaxis=dict(color=TEXT_1, tickfont=dict(size=11)),
        margin=dict(l=10, r=55, t=10, b=10), height=320,
    )
    st.plotly_chart(fig_fi, use_container_width=True)

with pred_col:
    st.markdown(f"### {t('pred_vs_obs')}")

    df_plot = df_pred[["mn_total", "mn_pred", "grupo_pressao"]].dropna()
    df_plot["Group"] = df_plot["grupo_pressao"].map(
        {"alta": t("high"), "media": t("medium"), "baixa": t("low")}
    )
    cap = df_plot["mn_total"].quantile(0.99)
    df_plot = df_plot[df_plot["mn_total"] <= cap].copy()

    fig_pred = px.scatter(
        df_plot, x="mn_total", y="mn_pred", color="Group",
        color_discrete_map={t("high"): "#EF4444", t("medium"): "#F59E0B", t("low"): "#22C55E"},
        labels={"mn_total": t("observed_mn"), "mn_pred": t("predicted_mn")},
        opacity=0.35, hover_data={"Group": True},
    )
    maxv = df_plot["mn_total"].max()
    fig_pred.add_trace(go.Scatter(
        x=[0, maxv], y=[0, maxv], mode="lines",
        line=dict(color=TEXT_3, width=1.5, dash="dash"),
        name="1 : 1 line", showlegend=True,
    ))
    fig_pred.update_layout(
        plot_bgcolor=BG, paper_bgcolor=BG,
        xaxis=dict(gridcolor=BORDER, color=TEXT_2),
        yaxis=dict(gridcolor=BORDER, color=TEXT_2),
        legend=dict(bgcolor=BG_CARD, bordercolor=BORDER, borderwidth=1, font=dict(color=TEXT_2, size=11)),
        margin=dict(l=10, r=10, t=10, b=10), height=320,
    )
    st.plotly_chart(fig_pred, use_container_width=True)


# ─── Seasonal pattern ────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(f"### {t('seasonal_title')}")

if "mes" in df_pred.columns and "mn_total" in df_pred.columns:
    monthly = (
        df_pred.groupby(["mes", "grupo_pressao"])["mn_total"]
        .median().reset_index().rename(columns={"mn_total": "mn_median"})
    )
    monthly["Month"] = monthly["mes"].map(MONTH_NAMES)

    fig_seasonal = go.Figure()
    for grp, color in [("alta","#EF4444"),("media","#F59E0B"),("baixa","#22C55E")]:
        label = {"alta": t("high"), "media": t("medium"), "baixa": t("low")}[grp]
        sub = monthly[monthly["grupo_pressao"] == grp].sort_values("mes")
        if sub.empty:
            continue
        fig_seasonal.add_trace(go.Scatter(
            x=sub["Month"], y=sub["mn_median"],
            mode="lines+markers",
            name=f"{label} {t('pressure_label').lower()}",
            line=dict(color=color, width=2.5),
            marker=dict(size=7, line=dict(width=1.5, color=BG)),
            hovertemplate="%{x}<br>Median Mn: %{y:.4f} mg/L<extra></extra>",
        ))

    fig_seasonal.update_layout(
        title=dict(text=t("seasonal_chart"), font=dict(size=13, color=TEXT_2)),
        xaxis=dict(
            gridcolor=BORDER, color=TEXT_2,
            categoryorder="array", categoryarray=list(MONTH_NAMES.values()),
        ),
        yaxis=dict(title=t("mn_total_label"), gridcolor=BORDER, color=TEXT_2),
        plot_bgcolor=BG, paper_bgcolor=BG,
        legend=dict(
            bgcolor=BG_CARD, bordercolor=BORDER, borderwidth=1,
            font=dict(color=TEXT_2), orientation="h",
            yanchor="bottom", y=1.02, xanchor="right", x=1,
        ),
        hovermode="x unified",
        margin=dict(l=10, r=10, t=50, b=10), height=340,
    )
    st.plotly_chart(fig_seasonal, use_container_width=True)


# ─── Interpretation ───────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    f'<div class="interp-box">'
    f'<div style="color:{TEXT_1};font-weight:700;margin-bottom:0.8rem">{t("key_findings")}</div>'
    f'<ul style="color:{TEXT_2};margin:0;padding-left:1.3rem">'
    f'<li style="color:#F59E0B">{t("finding_1")}</li>'
    f'<li style="margin-top:0.5rem;color:#F59E0B">{t("finding_2")}</li>'
    f'<li style="margin-top:0.5rem;color:#F59E0B">{t("finding_3")}</li>'
    f'<li style="margin-top:0.5rem;color:{TEXT_3}">{t("finding_4")}</li>'
    f'</ul></div>',
    unsafe_allow_html=True
)
