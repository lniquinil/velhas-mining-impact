# -*- coding: utf-8 -*-
"""
Internationalization module — PT-BR / EN toggle.
Usage in any page:
    from i18n import t, lang_selector
    lang_selector()           # renders toggle in sidebar
    st.write(t("hero_title")) # looks up current language
"""
import streamlit as st

TRANSLATIONS = {
    # ── main.py ───────────────────────────────────────────────────────────────
    "hero_title": {
        "en": "Rio das Velhas\n× Mining Impact",
        "pt": "Rio das Velhas\n× Impacto da Mineração",
    },
    "hero_sub": {
        "en": (
            "How does iron ore extraction in the Quadrilátero Ferrífero affect water quality "
            "in one of Brazil's most historically significant rivers?"
        ),
        "pt": (
            "Como a extração de minério de ferro no Quadrilátero Ferrífero afeta a qualidade "
            "da água em um dos rios mais importantes do Brasil?"
        ),
    },
    "hero_body": {
        "en": (
            "Crossing **18 years of water quality monitoring** from IGAM with **mining concession records** "
            "from ANM (SIGMINE) to quantify spatial and temporal patterns across the Rio das Velhas watershed."
        ),
        "pt": (
            "Cruzando **18 anos de monitoramento de qualidade da água** do IGAM com **registros de concessões minerárias** "
            "da ANM (SIGMINE) para quantificar padrões espaciais e temporais na bacia do Rio das Velhas."
        ),
    },
    "kpi_stations":      {"en": "Monitoring Stations",  "pt": "Estações de Monitoramento"},
    "kpi_years":         {"en": "Years · 2007–2025",    "pt": "Anos · 2007–2025"},
    "kpi_records":       {"en": "Quality Records",      "pt": "Registros de Qualidade"},
    "kpi_params":        {"en": "Parameters Analyzed",  "pt": "Parâmetros Analisados"},
    "map_title":         {"en": "📍 Monitoring Network — Mining Pressure Index", "pt": "📍 Rede de Monitoramento — Índice de Pressão Minerária"},
    "pressure_group":    {"en": "Pressure Group",       "pt": "Grupo de Pressão"},
    "pressure_desc":     {"en": "ANM processes within 25 km radius", "pt": "Processos ANM num raio de 25 km"},
    "high":              {"en": "High",    "pt": "Alta"},
    "medium":            {"en": "Medium",  "pt": "Média"},
    "low":               {"en": "Low",     "pt": "Baixa"},
    "stations":          {"en": "stations","pt": "estações"},
    "nav_title":         {"en": "🧭 Navigate the Analysis",  "pt": "🧭 Navegue pela Análise"},
    "nav_overview":      {"en": "Overview",                  "pt": "Visão Geral"},
    "nav_explore_title": {"en": "Exploration",               "pt": "Exploração"},
    "nav_explore_desc": {
        "en": "Time series of 13 water quality parameters across 146 stations, segmented by mining pressure group.",
        "pt": "Séries temporais de 13 parâmetros de qualidade da água em 146 estações, segmentadas por grupo de pressão minerária.",
    },
    "nav_corr_title":    {"en": "Correlations", "pt": "Correlações"},
    "nav_corr_desc": {
        "en": "Spearman ρ heatmap between water quality parameters and ANM mining pressure metrics at 10, 25, and 50 km radii.",
        "pt": "Heatmap de ρ de Spearman entre parâmetros de qualidade da água e métricas de pressão minerária ANM a 10, 25 e 50 km.",
    },
    "nav_model_title":   {"en": "Predictive Model", "pt": "Modelo Preditivo"},
    "nav_model_desc": {
        "en": "Random Forest predicting manganese concentrations from mining pressure and seasonality. Cross-validated R²=0.35.",
        "pt": "Random Forest predizendo concentrações de manganês a partir de pressão minerária e sazonalidade. R² validado=0.35.",
    },
    "footer": {
        "en": 'Data: IGAM · ANM/SIGMINE · Analysis & app by <a href="https://lniquinil.github.io" target="_blank">João Gabriel Niquini Cordeiro</a> · UFMG Chemical Engineering',
        "pt": 'Dados: IGAM · ANM/SIGMINE · Análise e app por <a href="https://lniquinil.github.io" target="_blank">João Gabriel Niquini Cordeiro</a> · Engenharia Química UFMG',
    },
    # tooltip
    "tooltip_procs":     {"en": "Processes within 25 km", "pt": "Processos num raio de 25 km"},
    "tooltip_area":      {"en": "Mining area (25 km)",     "pt": "Área minerária (25 km)"},

    # ── Page 1 — Exploration ──────────────────────────────────────────────────
    "expl_title":        {"en": "📈 Water Quality Exploration",      "pt": "📈 Exploração da Qualidade da Água"},
    "expl_sub": {
        "en": "Annual median of water quality parameters segmented by mining pressure group (based on ANM process count within 25 km radius)",
        "pt": "Mediana anual de parâmetros de qualidade da água segmentada por grupo de pressão minerária (contagem de processos ANM num raio de 25 km)",
    },
    "controls":          {"en": "Controls",       "pt": "Controles"},
    "parameter":         {"en": "Parameter",      "pt": "Parâmetro"},
    "year_range":        {"en": "Year Range",     "pt": "Período"},
    "pressure_groups":   {"en": "Pressure Groups","pt": "Grupos de Pressão"},
    "log_scale":         {"en": "Log scale (Y-axis)", "pt": "Escala log (eixo Y)"},
    "select_group_warn": {"en": "Select at least one pressure group in the sidebar.", "pt": "Selecione pelo menos um grupo de pressão na barra lateral."},
    "no_data":           {"en": "No data for the selected filters.", "pt": "Sem dados para os filtros selecionados."},
    "annual_median":     {"en": "Annual Median", "pt": "Mediana Anual"},
    "distribution_by":   {"en": "Distribution by Pressure Group", "pt": "Distribuição por Grupo de Pressão"},
    "summary_stats":     {"en": "Summary Statistics", "pt": "Estatísticas Resumo"},
    "pressure_label":    {"en": "Pressure", "pt": "Pressão"},
    "high_low_ratio":    {"en": "High / Low Ratio", "pt": "Razão Alta / Baixa"},
    "median_compare":    {"en": "Median: high vs low pressure", "pt": "Mediana: alta vs baixa pressão"},
    "sidebar_note": {
        "en": "<b>Pressure groups</b> based on number of active ANM mining processes within a 25 km radius of each monitoring station.<br><br><b>Metric:</b> Annual median (robust to outliers).",
        "pt": "<b>Grupos de pressão</b> baseados no número de processos minerários ANM ativos num raio de 25 km de cada estação.<br><br><b>Métrica:</b> Mediana anual (robusta a outliers).",
    },
    "year":              {"en": "Year", "pt": "Ano"},

    # ── Page 2 — Correlations ─────────────────────────────────────────────────
    "corr_title":        {"en": "🔗 Correlations", "pt": "🔗 Correlações"},
    "corr_sub": {
        "en": "Spearman ρ between water quality parameters and ANM mining pressure metrics (process count and total concession area at three buffer radii)",
        "pt": "ρ de Spearman entre parâmetros de qualidade da água e métricas de pressão minerária ANM (contagem de processos e área total de concessão em três raios de buffer)",
    },
    "full_matrix":       {"en": "Spearman ρ — Full Matrix", "pt": "ρ de Spearman — Matriz Completa"},
    "sig_only":          {"en": "Show only significant correlations (p < 0.05)", "pt": "Mostrar apenas correlações significativas (p < 0,05)"},
    "strongest_assoc":   {"en": "Strongest Associations", "pt": "Associações Mais Fortes"},
    "strongest_pos":     {"en": "Strongest Positive ρ", "pt": "ρ Positivo Mais Forte"},
    "strongest_neg":     {"en": "Strongest Negative ρ", "pt": "ρ Negativo Mais Forte"},
    "scatter_explorer":  {"en": "Scatter Explorer", "pt": "Explorador de Dispersão"},
    "y_axis_param":      {"en": "Y-axis — Water quality parameter", "pt": "Eixo Y — Parâmetro de qualidade"},
    "x_axis_pressure":   {"en": "X-axis — Mining pressure metric",  "pt": "Eixo X — Métrica de pressão minerária"},
    "no_paired_data":    {"en": "No paired data for this combination.", "pt": "Sem dados pareados para esta combinação."},
    "confound_title":    {"en": "💡 Note on negative correlations with As and Conductivity", "pt": "💡 Nota sobre correlações negativas com As e Condutividade"},
    "confound_text": {
        "en": (
            "The **negative** association between As / Conductivity and mining pressure is counterintuitive but "
            "reflects a **confounding effect**: stations with low process counts are predominantly located in "
            "the lower Velhas basin (near the São Francisco confluence), where land-use patterns, "
            "agricultural runoff, and sediment characteristics differ from the Quadrilátero Ferrífero.\n\n"
            "The positive associations for **Mn** and **Fe** are mechanistically expected and more directly "
            "interpretable as mining influence."
        ),
        "pt": (
            "A associação **negativa** entre As / Condutividade e pressão minerária é contraintuitiva, mas "
            "reflete um **efeito de confusão**: estações com baixa contagem de processos estão predominantemente "
            "no baixo Velhas (perto da confluência com o São Francisco), onde padrões de uso do solo, "
            "escoamento agrícola e características sedimentares diferem do Quadrilátero Ferrífero.\n\n"
            "As associações positivas para **Mn** e **Fe** são mecanisticamente esperadas e mais diretamente "
            "interpretáveis como influência da mineração."
        ),
    },

    # ── Page 3 — Model ────────────────────────────────────────────────────────
    "model_title":       {"en": "🤖 Predictive Model", "pt": "🤖 Modelo Preditivo"},
    "model_sub": {
        "en": "Random Forest Regressor · Target: Mn total [mg/L] · Features: ANM mining pressure metrics + month (seasonality)",
        "pt": "Random Forest Regressor · Alvo: Mn total [mg/L] · Features: métricas de pressão minerária ANM + mês (sazonalidade)",
    },
    "model_config":      {"en": "Model Configuration",  "pt": "Configuração do Modelo"},
    "model_algo":        {"en": "Algorithm",             "pt": "Algoritmo"},
    "model_target":      {"en": "Target",                "pt": "Alvo"},
    "model_features":    {"en": "Features",              "pt": "Features"},
    "model_hyper":       {"en": "Hyperparameters",       "pt": "Hiperparâmetros"},
    "model_validation":  {"en": "Validation",            "pt": "Validação"},
    "model_samples":     {"en": "Training samples",      "pt": "Amostras de treino"},
    "feature_importance":{"en": "Feature Importance",    "pt": "Importância das Features"},
    "pred_vs_obs":       {"en": "Predicted vs. Observed Mn", "pt": "Mn Predito vs. Observado"},
    "seasonal_title":    {"en": "Seasonal Pattern (Mn × Month)", "pt": "Padrão Sazonal (Mn × Mês)"},
    "seasonal_chart":    {"en": "Median Mn total by Month & Pressure Group", "pt": "Mediana do Mn total por Mês e Grupo de Pressão"},
    "key_findings":      {"en": "Key Findings", "pt": "Principais Resultados"},
    "finding_1": {
        "en": "<b>Spatial scale matters (27.6% importance):</b> Cumulative pressure within 50 km is the strongest predictor, suggesting that diffuse regional mining load has more predictive power than immediate proximity.",
        "pt": "<b>Escala espacial importa (27,6% de importância):</b> A pressão acumulada num raio de 50 km é o preditor mais forte, sugerindo que a carga minerária regional difusa tem mais poder preditivo que a proximidade imediata.",
    },
    "finding_2": {
        "en": "<b>Seasonality drives ~21%:</b> Mn concentrations peak in the dry season (May–September), reflecting concentration effects and reduced dilution from mine drainage in low-flow periods.",
        "pt": "<b>Sazonalidade responde por ~21%:</b> Concentrações de Mn atingem pico na estação seca (maio–setembro), refletindo efeitos de concentração e menor diluição da drenagem de mina em períodos de baixa vazão.",
    },
    "finding_3": {
        "en": "<b>RF outperforms linear baseline 4×:</b> CV R²=0.35 vs 0.08 for Ridge regression, indicating non-linear interactions between pressure metrics and Mn response.",
        "pt": "<b>RF supera baseline linear em 4×:</b> R² CV=0,35 vs 0,08 para regressão Ridge, indicando interações não-lineares entre métricas de pressão e resposta do Mn.",
    },
    "finding_4": {
        "en": "<b>R²=0.35 is honest:</b> Water quality depends on geology, land use, sewage, and hydrology beyond what mining metrics alone can explain. This model captures a meaningful first-order signal.",
        "pt": "<b>R²=0,35 é honesto:</b> A qualidade da água depende de geologia, uso do solo, esgoto e hidrologia além do que métricas de mineração sozinhas explicam. O modelo captura um sinal de primeira ordem relevante.",
    },
    "observed_mn":       {"en": "Observed Mn [mg/L]",  "pt": "Mn Observado [mg/L]"},
    "predicted_mn":      {"en": "Predicted Mn [mg/L]", "pt": "Mn Predito [mg/L]"},
    "mn_total_label":    {"en": "Mn total [mg/L]",     "pt": "Mn total [mg/L]"},
}


def get_lang() -> str:
    """Return current language from session state."""
    return st.session_state.get("lang", "en")


def t(key: str) -> str:
    """Translate a key using current language."""
    lang = get_lang()
    entry = TRANSLATIONS.get(key, {})
    return entry.get(lang, entry.get("en", key))


def lang_selector():
    """Render a language toggle in the sidebar."""
    with st.sidebar:
        lang = st.radio(
            "🌐",
            options=["en", "pt"],
            format_func=lambda x: {"en": "English", "pt": "Português"}[x],
            index=0 if get_lang() == "en" else 1,
            key="lang_radio",
            horizontal=True,
        )
        st.session_state["lang"] = lang
        st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
