"""Modelo: dá para prever o manganês só com a mineração e o mês?"""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from common import (MONTHS, card, group_color_map, group_label, load_metrics, load_predictions,
                    metric_label, page_header, param_label, style)
from i18n import get_lang, t
from theme import ACCENT_WATER, TEXT_3
from velhas.config import GROUPS, TARGET

m, pred = load_metrics(), load_predictions().copy()
page_header("model_title", "model_sub")

cards = [(f"{m['r2']['rf']:.2f}", t("r2_rf")), (f"{m['r2']['ridge']:.2f}", t("r2_ridge")),
         (f"{m['n_samples']:,}", t("kpi_records")), (m["n_stations"], t("kpi_stations"))]
for col, (value, label) in zip(st.columns(4), cards):
    with col:
        card(value, label)
st.info(t("model_verdict").format(r2=m["r2"]["rf"], lo=m["r2_min"]["rf"], hi=m["r2_max"]["rf"]))

left, right = st.columns(2)
with left:
    imp = pd.Series(m["importance"]).sort_values()
    fig = go.Figure(go.Bar(x=imp, y=[metric_label(c) for c in imp.index], orientation="h",
                           marker_color=ACCENT_WATER))
    st.plotly_chart(style(fig, title=t("feature_importance")), width="stretch")
    st.caption(t("importance_note"))
with right:
    shown = pred[pred[TARGET] <= pred[TARGET].quantile(0.99)].copy()
    shown["Group"] = shown["grupo"].map(group_label)
    fig = px.scatter(shown, x=TARGET, y="mn_pred", color="Group", opacity=0.35,
                     color_discrete_map=group_color_map(), title=t("pred_vs_obs"),
                     labels={TARGET: t("observed_mn"), "mn_pred": t("predicted_mn"),
                             "Group": t("pressure_group")})
    top = shown[TARGET].max()
    fig.add_trace(go.Scatter(x=[0, top], y=[0, top], mode="lines", name="1:1",
                             line=dict(color=TEXT_3, dash="dash")))
    st.plotly_chart(style(fig), width="stretch")
    st.caption(t("pred_note"))

st.markdown(f"### {t('seasonal_title')}")
s = m["season"]
st.markdown(t("seasonal_text").format(ratio=s["median_wet_dry_ratio"],
                                      share=s["share_wet_higher"], n=s["n_stations"]))
monthly = pred.groupby(["mes", "grupo"])[TARGET].agg(["median", "count"]).reset_index()
monthly = monthly[monthly["count"] >= 20]  # meses com poucas coletas enganam
monthly["Month"] = monthly["mes"].map(lambda i: MONTHS[get_lang()][i - 1])
monthly["Group"] = monthly["grupo"].map(group_label)
fig = px.line(monthly, x="Month", y="median", color="Group", markers=True,
              hover_data=["count"], color_discrete_map=group_color_map(),
              category_orders={"Month": MONTHS[get_lang()],
                               "Group": [group_label(g) for g in GROUPS]},
              labels={"median": param_label(TARGET), "Month": t("month"),
                      "Group": t("pressure_group")})
st.plotly_chart(style(fig), width="stretch")
