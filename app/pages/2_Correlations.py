"""Correlações: mediana de cada estação contra a mineração em volta."""
import plotly.express as px
import streamlit as st

from common import (group_color_map, group_label, load_correlations, load_samples,
                    load_stations, metric_label, page_header, param_label, style)
from i18n import t
from velhas.config import ANALYSIS_START, MIN_SAMPLES, PARAMS, PRESSURE_METRICS

corr = load_correlations()
page_header("corr_title", "corr_sub")

st.markdown(f"### {t('full_matrix')}")
st.caption(t("matrix_note").format(sig=int(corr["significativo"].sum()), total=len(corr)))
pivot = corr.pivot(index="parametro", columns="pressao", values="rho")
pivot = pivot.reindex(index=[p for p in PARAMS if p in pivot.index], columns=PRESSURE_METRICS)
star = corr.pivot(index="parametro", columns="pressao", values="significativo").reindex_like(pivot)
text = [[f"{r:.2f}{'*' if s else ''}" for r, s in zip(rr, ss)]
        for rr, ss in zip(pivot.to_numpy(), star.to_numpy())]
fig = px.imshow(pivot.to_numpy(), x=[metric_label(c) for c in pivot.columns],
                y=[param_label(p, unit=False) for p in pivot.index], zmin=-0.5, zmax=0.5,
                color_continuous_scale=["#1B6B93", "#F5F7F2", "#B7791F"], aspect="auto")
fig.update_traces(text=text, texttemplate="%{text}")
st.plotly_chart(style(fig, 460), width="stretch")
with st.expander(t("confound_title"), expanded=True):
    st.markdown(t("confound_text"))

st.markdown(f"### {t('scatter_explorer')}")
c1, c2 = st.columns(2)
param = c1.selectbox(t("y_axis_param"), list(PARAMS), format_func=param_label)
metric = c2.selectbox(t("x_axis_pressure"), PRESSURE_METRICS,
                      index=PRESSURE_METRICS.index("n_lavra_25km"), format_func=metric_label)
log_y = st.checkbox(t("log_scale"), value=True)

samples = load_samples()
d = samples[(samples["ano"] >= ANALYSIS_START) & samples[param].notna()]
med = d.groupby("estacao")[param].agg(["median", "count"])
med = med[med["count"] >= MIN_SAMPLES].join(load_stations().set_index("estacao")).reset_index()
med["Group"] = med["grupo"].map(group_label)
row = corr[(corr["parametro"] == param) & (corr["pressao"] == metric)]
title = f"n = {len(med)}"
if len(row):
    title = f"ρ = {row['rho'].iloc[0]:+.2f} · q = {row['qval'].iloc[0]:.3f} · " + title
fig = px.scatter(med, x=metric, y="median", color="Group", hover_data=["estacao"], log_y=log_y,
                 color_discrete_map=group_color_map(), title=title,
                 labels={metric: metric_label(metric), "median": param_label(param),
                         "Group": t("pressure_group")})
st.plotly_chart(style(fig, 420), width="stretch")
