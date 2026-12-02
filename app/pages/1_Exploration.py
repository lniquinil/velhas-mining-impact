"""Exploração: cada parâmetro ao longo do tempo e entre grupos."""
import plotly.express as px
import streamlit as st

from common import (group_color_map, group_label, group_ranges, load_samples, load_stations,
                    page_header, param_label, style)
from i18n import t
from velhas.config import ANALYSIS_START, GROUPS, PARAMS

samples, ranges = load_samples(), group_ranges(load_stations())
page_header("expl_title", "expl_sub")

with st.sidebar:
    param = st.selectbox(t("parameter"), list(PARAMS), format_func=param_label)
    lo, hi = int(samples["ano"].min()), int(samples["ano"].max())
    years = st.slider(t("year_range"), lo, hi, (max(lo, ANALYSIS_START), hi))
    groups = st.multiselect(t("pressure_groups"), list(GROUPS), default=list(GROUPS),
                            format_func=lambda g: f"{group_label(g)} ({ranges[g]})")
    log_y = st.checkbox(t("log_scale"))
    st.caption(t("sidebar_note"))

d = samples[samples["ano"].between(*years) & samples["grupo"].isin(groups)
            & samples[param].notna()].copy()
if d.empty:
    st.info(t("no_data"))
    st.stop()
d["Group"] = d["grupo"].map(group_label)

below = d[f"{param}_abaixo_limite"].mean()
if below > 0.2:
    st.warning(t("censored_warn").format(share=below))

order = {"Group": [group_label(g) for g in GROUPS]}
labels = {"ano": t("year"), "valor": param_label(param), "Group": t("pressure_group")}
# Uma mediana por estação e ano, para estações muito visitadas não dominarem
yearly = d.groupby(["ano", "Group", "estacao"])[param].median().reset_index(name="valor")
ts = yearly.groupby(["ano", "Group"])["valor"].agg(valor="median", n="count").reset_index()
fig = px.line(ts, x="ano", y="valor", color="Group", markers=True, hover_data=["n"],
              color_discrete_map=group_color_map(), category_orders=order, labels=labels,
              log_y=log_y, title=t("annual_median"))
st.plotly_chart(style(fig), width="stretch")

per_station = (d.groupby(["Group", "estacao"])[param].median().reset_index(name="valor"))
fig = px.box(per_station, x="Group", y="valor", color="Group", points="all",
             color_discrete_map=group_color_map(), category_orders=order, labels=labels,
             log_y=log_y, hover_data=["estacao"], title=t("distribution_by"))
st.plotly_chart(style(fig, showlegend=False), width="stretch")

table = per_station.groupby("Group")["valor"].agg(["count", "median"])
table = table.reindex([g for g in order["Group"] if g in table.index])
table.index.name = t("pressure_group")
table.columns = [t("stations"), t("median")]
st.dataframe(table.style.format({t("median"): "{:.4g}"}))
