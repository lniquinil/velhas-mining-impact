"""Visão geral: pergunta, números principais e mapa."""
import numpy as np
import pydeck as pdk
import streamlit as st

from common import card, group_label, group_ranges, load_metrics, load_samples, load_stations
from i18n import t
from theme import BG_CARD, GROUP_COLORS_RGBA, TEXT_1
from velhas.config import GROUPS, PARAMS

stations, samples, metrics = load_stations().copy(), load_samples(), load_metrics()
first, last = samples["ano"].min(), samples["ano"].max()

st.markdown(f'<div class="hero-title">{t("hero_title")}</div>', unsafe_allow_html=True)
st.markdown(f'<div class="hero-sub">{t("hero_sub")}</div>', unsafe_allow_html=True)

cards = [(len(stations), t("kpi_stations")), (f"{first}–{last}", t("kpi_years")),
         (f"{len(samples):,}", t("kpi_records")), (len(PARAMS), t("kpi_params"))]
for col, (value, label) in zip(st.columns(4), cards):
    with col:
        card(value, label)

st.markdown(f"### {t('answer_title')}")
mn, r2 = metrics["mn_group_median"], metrics["r2"]
st.markdown(t("answer_body").format(high=mn["alta"], low=mn["baixa"], r2=r2["rf"]))

st.markdown(f'<div class="sec-title">{t("map_title")}</div>', unsafe_allow_html=True)
stations["color"] = stations["grupo"].map(GROUP_COLORS_RGBA)
n = stations["n_lavra_25km"]
stations["radius"] = np.interp(n, [n.min(), n.max()], [1500, 5000])
stations["area_txt"] = stations["area_lavra_ha_25km"].map("{:,.0f}".format)

map_col, legend_col = st.columns([5, 1])
with map_col:
    st.pydeck_chart(pdk.Deck(
        layers=[pdk.Layer("ScatterplotLayer", data=stations, get_position=["lon", "lat"],
                          get_color="color", get_radius="radius", pickable=True, opacity=0.8)],
        initial_view_state=pdk.ViewState(latitude=-19.0, longitude=-44.0, zoom=6.7),
        map_style="https://basemaps.cartocdn.com/gl/positron-gl-style/style.json",
        tooltip={"html": f"<b>{{estacao}}</b><br/>{t('tooltip_count')}: <b>{{n_lavra_25km}}</b>"
                         f"<br/>{t('tooltip_area')}: <b>{{area_txt}}</b> ha",
                 "style": {"backgroundColor": BG_CARD, "color": TEXT_1}},
    ), width="stretch", height=480)
with legend_col:
    st.markdown(f"**{t('pressure_group')}**")
    st.caption(t("pressure_desc"))
    ranges, counts = group_ranges(stations), stations["grupo"].value_counts()
    for g in reversed(GROUPS):
        st.markdown(f'<div class="legend-pill pill-{g}">● {group_label(g)} {ranges[g]}</div>',
                    unsafe_allow_html=True)
        st.caption(f"{counts[g]} {t('stations')}")

with st.expander(t("limits_title"), expanded=True):
    st.markdown(t("limits_body"))
st.markdown(f'<div class="app-footer">{t("footer")}</div>', unsafe_allow_html=True)
