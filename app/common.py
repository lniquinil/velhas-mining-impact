"""Dados, nomes e peças visuais usados por mais de uma página."""
import json

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from i18n import get_lang, t
from theme import (BG_CARD, BORDER, GROUP_COLORS, TEXT_2, plotly_axis_defaults,
                   plotly_layout_defaults)
from velhas.config import (CORRELATIONS_FILE, GROUPS, METRICS_FILE, PREDICTIONS_FILE,
                           SAMPLES_FILE, STATIONS_FILE)

PARAM_LABELS = {
    "mn_total": {"en": "Total manganese [mg/L]", "pt": "Manganês total [mg/L]"},
    "fe_diss": {"en": "Dissolved iron [mg/L]", "pt": "Ferro dissolvido [mg/L]"},
    "fe_total": {"en": "Total iron [mg/L]", "pt": "Ferro total [mg/L]"},
    "turbidez": {"en": "Turbidity [NTU]", "pt": "Turbidez [NTU]"},
    "ph": {"en": "pH", "pt": "pH"},
    "od": {"en": "Dissolved oxygen [mg/L]", "pt": "Oxigênio dissolvido [mg/L]"},
    "condutividade": {"en": "Conductivity [μS/cm]", "pt": "Condutividade [μS/cm]"},
    "sst": {"en": "Suspended solids [mg/L]", "pt": "Sólidos em suspensão [mg/L]"},
    "al_diss": {"en": "Dissolved aluminum [mg/L]", "pt": "Alumínio dissolvido [mg/L]"},
    "as_total": {"en": "Total arsenic [mg/L]", "pt": "Arsênio total [mg/L]"},
    "dbo": {"en": "BOD [mg/L]", "pt": "DBO [mg/L]"},
    "p_total": {"en": "Total phosphorus [mg/L]", "pt": "Fósforo total [mg/L]"},
    "nitrato": {"en": "Nitrate [mg/L]", "pt": "Nitrato [mg/L]"},
}
MONTHS = {
    "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    "pt": ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"],
}


def param_label(code: str, unit: bool = True) -> str:
    label = PARAM_LABELS[code][get_lang()]
    return label if unit else label.split(" [")[0]


def metric_label(code: str) -> str:
    if code == "mes":
        return t("feat_month")
    key = "feat_area" if code.startswith("area") else "feat_count"
    return f"{t(key)} · {code.rsplit('_', 1)[1].replace('km', ' km')}"


def group_label(group: str) -> str:
    return t({"baixa": "low", "media": "medium", "alta": "high"}[group])


def group_color_map() -> dict:
    return {group_label(g): GROUP_COLORS[g] for g in GROUPS}


def group_ranges(stations: pd.DataFrame) -> dict:
    g = stations.groupby("grupo")["n_lavra_25km"].agg(["min", "max"])
    return {k: f"{v['min']}–{v['max']}" for k, v in g.iterrows()}


@st.cache_data
def load_stations() -> pd.DataFrame:
    return pd.read_parquet(STATIONS_FILE)


@st.cache_data
def load_samples() -> pd.DataFrame:
    stations = pd.read_parquet(STATIONS_FILE)[["estacao", "grupo"]]
    return pd.read_parquet(SAMPLES_FILE).merge(stations, on="estacao")


@st.cache_data
def load_correlations() -> pd.DataFrame:
    return pd.read_parquet(CORRELATIONS_FILE)


@st.cache_data
def load_predictions() -> pd.DataFrame:
    return pd.read_parquet(PREDICTIONS_FILE)


@st.cache_data
def load_metrics() -> dict:
    m = json.loads(METRICS_FILE.read_text(encoding="utf-8"))
    for key in ("r2", "r2_min", "r2_max"):
        m[key] = {k: round(v, 2) + 0.0 for k, v in m[key].items()}  # evita mostrar "-0.00"
    return m


def page_header(title_key: str, sub_key: str) -> None:
    st.markdown(f'<div class="page-title">{t(title_key)}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="page-sub">{t(sub_key)}</div>', unsafe_allow_html=True)


def card(value: str, label: str) -> None:
    st.markdown(f'<div class="kpi-card"><div class="kpi-val">{value}</div>'
                f'<div class="kpi-lbl">{label}</div></div>', unsafe_allow_html=True)


def style(fig: go.Figure, height: int = 380, **layout) -> go.Figure:
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=50, b=10),
                      legend=dict(bgcolor=BG_CARD, bordercolor=BORDER, borderwidth=1,
                                  font=dict(color=TEXT_2)),
                      **plotly_layout_defaults())
    fig.update_xaxes(**plotly_axis_defaults())
    fig.update_yaxes(**plotly_axis_defaults())
    fig.update_layout(**layout)
    return fig
