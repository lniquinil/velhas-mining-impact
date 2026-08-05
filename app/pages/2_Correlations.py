# -*- coding: utf-8 -*-
"""
Page 2 — Correlations: Spearman heatmap + scatter explorer.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from scipy import stats
from i18n import t, lang_selector

st.set_page_config(page_title="Correlations — Rio das Velhas", page_icon="🔗", layout="wide")

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "processed"

# ─── Palette ──────────────────────────────────────────────────────────────────
BG       = "#0F1419"
BG_CARD  = "#1A1F2E"
BORDER   = "#2A3142"
TEXT_1   = "#F1F5F9"
TEXT_2   = "#94A3B8"
TEXT_3   = "#64748B"

PARAM_LABELS = {
    "mn_total":      "Mn total",
    "fe_diss":       "Fe dissolved",
    "fe_total":      "Fe total",
    "turbidez":      "Turbidity",
    "ph":            "pH",
    "od":            "Dissolved O₂",
    "condutividade": "Conductivity",
    "sst":           "TSS",
    "al_diss":       "Al dissolved",
    "as_total":      "As total",
    "dbo":           "BOD",
    "p_total":       "Total P",
    "nitrato":       "Nitrate",
}

PRESSURE_LABELS = {
    "n_processos_10km": "# Proc. 10 km",
    "n_processos_25km": "# Proc. 25 km",
    "n_processos_50km": "# Proc. 50 km",
    "area_ha_10km":     "Area (ha) 10 km",
    "area_ha_25km":     "Area (ha) 25 km",
    "area_ha_50km":     "Area (ha) 50 km",
}

PRESSURE_COL_ORDER = [
    "n_processos_10km", "n_processos_25km", "n_processos_50km",
    "area_ha_10km", "area_ha_25km", "area_ha_50km",
]

# ─── CSS ──────────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] {{ font-family: 'Inter', sans-serif !important; }}
#MainMenu {{ visibility: hidden; }} footer {{ visibility: hidden; }}

.page-title {{ font-size: 1.9rem; font-weight: 800; color: {TEXT_1}; margin-bottom: 0.25rem; }}
.page-sub   {{ font-size: 0.9rem;  color: {TEXT_3}; margin-bottom: 1.5rem; }}

.corr-card {{
    background: {BG_CARD};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 9px 13px;
    margin: 5px 0;
    font-size: 0.82rem;
    line-height: 1.5;
}}
</style>
""", unsafe_allow_html=True)


# ─── Language + Data ──────────────────────────────────────────────────────────
lang_selector()

@st.cache_data
def load_corr():
    df = pd.read_parquet(DATA_DIR / "correlations.parquet")
    df["param_label"]   = df["parametro"].map(PARAM_LABELS).fillna(df["parametro"])
    df["pressao_label"] = df["pressao"].map(PRESSURE_LABELS).fillna(df["pressao"])
    return df

@st.cache_data
def load_clean():
    return pd.read_parquet(DATA_DIR / "igam_clean.parquet")

corr_df  = load_corr()
df_clean = load_clean()


# ─── Header ───────────────────────────────────────────────────────────────────
st.markdown(f'<div class="page-title">{t("corr_title")}</div>', unsafe_allow_html=True)
st.markdown(f'<div class="page-sub">{t("corr_sub")}</div>', unsafe_allow_html=True)


# ─── Heatmap ──────────────────────────────────────────────────────────────────
st.markdown(f"### {t('full_matrix')}")

sig_only = st.checkbox(t("sig_only"), value=True)
df_heat  = corr_df if not sig_only else corr_df[corr_df["significativo"]]

pivot = df_heat.pivot_table(
    index="param_label", columns="pressao_label", values="rho", aggfunc="first",
).fillna(0)

col_order = [PRESSURE_LABELS[c] for c in PRESSURE_COL_ORDER if PRESSURE_LABELS[c] in pivot.columns]
if col_order:
    pivot = pivot[col_order]
pivot = pivot.loc[pivot.abs().mean(axis=1).sort_values(ascending=False).index]

fig_heat = px.imshow(
    pivot,
    color_continuous_scale=[
        [0.0,  "#7C1111"],
        [0.35, "#2A3142"],
        [0.5,  BG],
        [0.65, "#2A3142"],
        [1.0,  "#065F46"],
    ],
    zmin=-0.5, zmax=0.5, text_auto=".2f", aspect="auto",
)
fig_heat.update_traces(
    textfont=dict(size=11),
    hovertemplate="<b>%{y}</b><br>%{x}<br>ρ = <b>%{z:.3f}</b><extra></extra>",
)
fig_heat.update_layout(
    plot_bgcolor=BG, paper_bgcolor=BG,
    xaxis=dict(color=TEXT_2, tickfont=dict(size=10), side="bottom"),
    yaxis=dict(color=TEXT_2, tickfont=dict(size=11)),
    coloraxis_colorbar=dict(
        title=dict(text="ρ", font=dict(color=TEXT_2)), tickfont=dict(color=TEXT_2),
        tickvals=[-0.4, -0.2, 0, 0.2, 0.4],
    ),
    margin=dict(l=10, r=10, t=20, b=10), height=420,
)
st.plotly_chart(fig_heat, use_container_width=True)


# ─── Key findings ─────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(f"### {t('strongest_assoc')}")

sig = corr_df[corr_df["significativo"]].copy()
top_pos = sig.nlargest(5, "rho")
top_neg = sig.nsmallest(5, "rho")

def render_corr_card(row, positive: bool):
    c = "#22C55E" if positive else "#EF4444"
    sign = "+" if row["rho"] > 0 else ""
    pval = row["pval"]
    pval_text = "< 0.001" if pval < 0.001 else f"= {pval:.4f}"
    st.markdown(
        f'<div class="corr-card" style="border-left:3px solid {c}">'
        f'<b style="color:{c}">ρ = {sign}{row["rho"]:.3f}</b>&nbsp;&nbsp;'
        f'<span style="color:{TEXT_1}">{row["param_label"]}</span>'
        f'<span style="color:{TEXT_3}"> × {row["pressao_label"]}</span>'
        f'<br><span style="color:#374151;font-size:0.73rem">n = {int(row["n"]):,} &nbsp;|&nbsp; p {pval_text}</span>'
        f'</div>',
        unsafe_allow_html=True
    )

col_pos, col_neg = st.columns(2)
with col_pos:
    st.markdown(f"**{t('strongest_pos')}**")
    for _, row in top_pos.iterrows():
        render_corr_card(row, positive=True)

with col_neg:
    st.markdown(f"**{t('strongest_neg')}**")
    for _, row in top_neg.iterrows():
        render_corr_card(row, positive=False)

with st.expander(t("confound_title")):
    st.markdown(t("confound_text"))


# ─── Scatter explorer ─────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(f"### {t('scatter_explorer')}")

available_params    = [p for p in PARAM_LABELS if p in df_clean.columns]
available_pressures = [p for p in PRESSURE_COL_ORDER if p in df_clean.columns]

sc1, sc2 = st.columns(2)
with sc1:
    sel_param = st.selectbox(
        t("y_axis_param"), available_params,
        format_func=lambda x: PARAM_LABELS[x],
        index=available_params.index("mn_total") if "mn_total" in available_params else 0,
    )
with sc2:
    sel_pressure = st.selectbox(
        t("x_axis_pressure"), available_pressures,
        format_func=lambda x: PRESSURE_LABELS.get(x, x),
        index=available_pressures.index("n_processos_25km") if "n_processos_25km" in available_pressures else 0,
    )

log_col1, log_col2, _ = st.columns([1, 1, 4])
with log_col1:
    log_x = st.checkbox("Log X", value=True)
with log_col2:
    log_y = st.checkbox("Log Y", value=True)

df_sc = df_clean[[sel_param, sel_pressure, "grupo_pressao"]].dropna()
df_sc = df_sc[df_sc[sel_pressure] > 0]

if df_sc.empty:
    st.info(t("no_paired_data"))
else:
    rho, pval = stats.spearmanr(df_sc[sel_pressure], df_sc[sel_param])
    pval_str  = "< 0.001" if pval < 0.001 else f"= {pval:.4f}"

    df_sc["Group"] = df_sc["grupo_pressao"].map(
        {"alta": t("high"), "media": t("medium"), "baixa": t("low")}
    )

    fig_sc = px.scatter(
        df_sc, x=sel_pressure, y=sel_param, color="Group",
        color_discrete_map={t("high"): "#EF4444", t("medium"): "#F59E0B", t("low"): "#22C55E"},
        labels={
            sel_param:    PARAM_LABELS.get(sel_param, sel_param),
            sel_pressure: PRESSURE_LABELS.get(sel_pressure, sel_pressure),
        },
        opacity=0.45,
        trendline="ols", trendline_scope="overall", trendline_color_override="#00D4FF",
        log_x=log_x, log_y=log_y,
        title=f"ρ = {rho:+.3f}  (p {pval_str})  ·  n = {len(df_sc):,}",
    )
    fig_sc.update_layout(
        plot_bgcolor=BG, paper_bgcolor=BG,
        title=dict(font=dict(size=13, color=TEXT_1)),
        xaxis=dict(gridcolor=BORDER, color=TEXT_2),
        yaxis=dict(gridcolor=BORDER, color=TEXT_2),
        legend=dict(bgcolor=BG_CARD, bordercolor=BORDER, borderwidth=1, font=dict(color=TEXT_2, size=11)),
        margin=dict(l=10, r=10, t=45, b=10), height=420,
    )
    st.plotly_chart(fig_sc, use_container_width=True)
