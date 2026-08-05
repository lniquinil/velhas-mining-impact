# -*- coding: utf-8 -*-
"""
Page 1 — Water Quality Exploration
Annual time series + distribution comparison by mining pressure group.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from i18n import t, lang_selector

st.set_page_config(page_title="Exploration — Rio das Velhas", page_icon="📈", layout="wide")

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "processed"

# ─── Palette ──────────────────────────────────────────────────────────────────
BG       = "#0F1419"
BG_CARD  = "#1A1F2E"
BORDER   = "#2A3142"
TEXT_1   = "#F1F5F9"
TEXT_2   = "#94A3B8"
TEXT_3   = "#64748B"
ACCENT   = "#00D4FF"

PARAM_LABELS = {
    "mn_total":      "Mn total [mg/L]",
    "fe_diss":       "Fe dissolved [mg/L]",
    "fe_total":      "Fe total [mg/L]",
    "turbidez":      "Turbidity [NTU]",
    "ph":            "pH",
    "od":            "Dissolved Oxygen [mg/L]",
    "condutividade": "Conductivity [μS/cm]",
    "sst":           "Total Suspended Solids [mg/L]",
    "al_diss":       "Al dissolved [mg/L]",
    "as_total":      "As total [mg/L]",
    "dbo":           "BOD [mg/L]",
    "p_total":       "Total Phosphorus [mg/L]",
    "nitrato":       "Nitrate [mg/L]",
}

GROUP_COLORS = {"alta": "#EF4444", "media": "#F59E0B", "baixa": "#22C55E"}

# ─── CSS ──────────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] {{ font-family: 'Inter', sans-serif !important; }}
#MainMenu {{ visibility: hidden; }} footer {{ visibility: hidden; }}

.page-title {{ font-size: 1.9rem; font-weight: 800; color: {TEXT_1}; margin-bottom: 0.25rem; }}
.page-sub   {{ font-size: 0.9rem;  color: {TEXT_3}; margin-bottom: 1.5rem; }}

.stat-box {{
    background: {BG_CARD};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 10px 14px;
    margin: 6px 0;
    font-size: 0.82rem;
}}
</style>
""", unsafe_allow_html=True)


# ─── Language + Data ──────────────────────────────────────────────────────────
lang_selector()

@st.cache_data
def load_data():
    df = pd.read_parquet(DATA_DIR / "igam_clean.parquet")
    df["ano"] = pd.to_numeric(df.get("ano"), errors="coerce")
    df["grupo_pressao"] = df["grupo_pressao"].astype(str)
    return df

df = load_data()
available_params = [p for p in PARAM_LABELS if p in df.columns]

def group_label(grp):
    return {"alta": t("high"), "media": t("medium"), "baixa": t("low")}.get(grp, grp)


# ─── Header ───────────────────────────────────────────────────────────────────
st.markdown(f'<div class="page-title">{t("expl_title")}</div>', unsafe_allow_html=True)
st.markdown(f'<div class="page-sub">{t("expl_sub")}</div>', unsafe_allow_html=True)


# ─── Sidebar controls ────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"## {t('controls')}")

    param = st.selectbox(
        t("parameter"),
        options=available_params,
        format_func=lambda x: PARAM_LABELS[x],
        index=available_params.index("mn_total") if "mn_total" in available_params else 0,
        key="param_select",
    )

    year_min = int(df["ano"].min())
    year_max = int(df["ano"].max())
    year_range = st.slider(t("year_range"), year_min, year_max, (year_min, year_max))

    groups = st.multiselect(
        t("pressure_groups"),
        options=["alta", "media", "baixa"],
        default=["alta", "media", "baixa"],
        format_func=lambda x: {
            "alta":  f"🔴 {t('high')} (>1,500)",
            "media": f"🟡 {t('medium')} (500–1,500)",
            "baixa": f"🟢 {t('low')} (<500)",
        }[x],
    )

    log_y = st.checkbox(t("log_scale"), value=False)

    st.markdown("---")
    st.markdown(
        f"<div style='font-size:0.75rem;color:{TEXT_3};line-height:1.6'>"
        f"{t('sidebar_note')}</div>",
        unsafe_allow_html=True
    )

# ─── Filter ───────────────────────────────────────────────────────────────────
if not groups:
    st.warning(t("select_group_warn"))
    st.stop()

df_f = df[
    df["ano"].between(year_range[0], year_range[1]) &
    df["grupo_pressao"].isin(groups) &
    df[param].notna()
].copy()

if df_f.empty:
    st.info(t("no_data"))
    st.stop()

param_label = PARAM_LABELS[param]


# ─── Time series ──────────────────────────────────────────────────────────────
ts = (
    df_f
    .groupby(["ano", "grupo_pressao"])[param]
    .agg(median="median", n="count")
    .reset_index()
)

fig_ts = go.Figure()
for grp in ["alta", "media", "baixa"]:
    if grp not in groups:
        continue
    sub = ts[ts["grupo_pressao"] == grp]
    if sub.empty:
        continue
    fig_ts.add_trace(go.Scatter(
        x=sub["ano"], y=sub["median"],
        mode="lines+markers",
        name=f"{group_label(grp)} {t('pressure_label').lower()}",
        line=dict(color=GROUP_COLORS[grp], width=2.5),
        marker=dict(size=7, symbol="circle", line=dict(width=1.5, color=BG)),
        customdata=sub["n"],
        hovertemplate="<b>%{x}</b><br>Median: %{y:.4f}<br>n = %{customdata}<extra></extra>",
    ))

fig_ts.update_layout(
    title=dict(text=f"{t('annual_median')} — {param_label}", font=dict(size=14, color=TEXT_2)),
    xaxis=dict(title=t("year"), gridcolor=BORDER, color=TEXT_2, tickformat="d", showgrid=True),
    yaxis=dict(title=param_label, gridcolor=BORDER, color=TEXT_2, type="log" if log_y else "linear"),
    plot_bgcolor=BG, paper_bgcolor=BG,
    legend=dict(
        bgcolor=BG_CARD, bordercolor=BORDER, borderwidth=1,
        font=dict(color=TEXT_2, size=12),
        orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
    ),
    hovermode="x unified",
    margin=dict(l=10, r=10, t=50, b=10), height=360,
)

st.plotly_chart(fig_ts, use_container_width=True)


# ─── Distribution + stats ────────────────────────────────────────────────────
st.markdown("---")
box_col, stat_col = st.columns([3, 1])

with box_col:
    df_box = df_f.copy()
    df_box["Group"] = df_box["grupo_pressao"].map(
        {"alta": t("high"), "media": t("medium"), "baixa": t("low")}
    )

    fig_box = px.box(
        df_box, x="Group", y=param, color="Group",
        color_discrete_map={t("high"): "#EF4444", t("medium"): "#F59E0B", t("low"): "#22C55E"},
        category_orders={"Group": [t("low"), t("medium"), t("high")]},
        points="outliers",
        labels={param: param_label, "Group": t("pressure_group")},
        title=f"{t('distribution_by')} — {param_label}",
        log_y=log_y,
    )
    fig_box.update_traces(marker=dict(opacity=0.4, size=4), boxmean="sd")
    fig_box.update_layout(
        plot_bgcolor=BG, paper_bgcolor=BG,
        title=dict(font=dict(size=13, color=TEXT_2)),
        xaxis=dict(gridcolor=BORDER, color=TEXT_2),
        yaxis=dict(gridcolor=BORDER, color=TEXT_2),
        showlegend=False,
        margin=dict(l=10, r=10, t=45, b=10), height=340,
    )
    st.plotly_chart(fig_box, use_container_width=True)

with stat_col:
    st.markdown(
        f"<div style='font-size:0.85rem;font-weight:600;color:{TEXT_1};margin-bottom:6px'>"
        f"{t('summary_stats')}</div>",
        unsafe_allow_html=True
    )

    stats_df = df_f.groupby("grupo_pressao")[param].agg(
        n="count", median="median", mean="mean",
        p25=lambda x: x.quantile(0.25),
        p75=lambda x: x.quantile(0.75),
    ).round(4)

    for grp in ["alta", "media", "baixa"]:
        if grp not in groups or grp not in stats_df.index:
            continue
        s = stats_df.loc[grp]
        c = GROUP_COLORS[grp]
        lbl = group_label(grp)
        st.markdown(
            f'<div class="stat-box" style="border-left:3px solid {c}">'
            f'<div style="font-weight:600;color:{c};font-size:0.8rem">{lbl} {t("pressure_label")}</div>'
            f'<div style="color:{TEXT_2};margin-top:4px;line-height:1.7">'
            f'n = {int(s["n"]):,}<br>'
            f'Median = {s["median"]:.4f}<br>'
            f'Mean = {s["mean"]:.4f}<br>'
            f'IQR = [{s["p25"]:.4f}, {s["p75"]:.4f}]'
            f'</div></div>',
            unsafe_allow_html=True
        )

    if "baixa" in stats_df.index and "alta" in stats_df.index:
        med_baixa = stats_df.loc["baixa", "median"]
        med_alta  = stats_df.loc["alta", "median"]
        if pd.notna(med_baixa) and pd.notna(med_alta) and med_baixa > 0:
            ratio = med_alta / med_baixa
            ratio_color = "#EF4444" if ratio > 1 else "#22C55E"
            st.markdown(
                f'<div class="stat-box" style="border-left:3px solid #7B61FF">'
                f'<div style="font-weight:600;color:#A78BFA;font-size:0.8rem">{t("high_low_ratio")}</div>'
                f'<div style="color:{ratio_color};font-size:1.3rem;font-weight:700;margin-top:4px">'
                f'{ratio:.2f}×</div>'
                f'<div style="color:{TEXT_3};font-size:0.72rem">{t("median_compare")}</div>'
                f'</div>',
                unsafe_allow_html=True
            )
