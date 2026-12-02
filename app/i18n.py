"""Textos do app em inglês e português. Números vêm dos dados, nunca daqui."""
import streamlit as st

# chave: (inglês, português)
TEXTS = {
    "hero_title": ("Rio das Velhas × Mining", "Rio das Velhas × Mineração"),
    "hero_sub": (
        "Is the water different where there is more mining? We compare state water samples "
        "(IGAM) with mining permits (ANM) in the Rio das Velhas basin, Brazil.",
        "A água é diferente onde há mais mineração? Comparamos as amostras de água do estado "
        "(IGAM) com as autorizações de mineração (ANM) na bacia do Rio das Velhas."),
    "kpi_stations": ("Monitoring stations", "Estações de monitoramento"),
    "kpi_years": ("Period", "Período"),
    "kpi_records": ("Water samples", "Amostras de água"),
    "kpi_params": ("Parameters", "Parâmetros"),
    "answer_title": ("Short answer", "Resposta curta"),
    "answer_body": (
        "**On average, yes for manganese, but the link is weak.** The typical station with the "
        "most mining permits nearby has **{high:.3f} mg/L** of manganese, against "
        "**{low:.3f} mg/L** where there are fewest. Still, a model using only mining and the "
        "month cannot predict stations it has never seen (R² = {r2:.2f}: 1 is perfect, 0 is no "
        "better than guessing the average).",
        "**Em média, sim para o manganês, mas a relação é fraca.** A estação típica com "
        "mais concessões em volta tem **{high:.3f} mg/L** de manganês, contra **{low:.3f} mg/L** "
        "onde há menos. Mesmo assim, um modelo que usa só a mineração e o mês não consegue prever "
        "estações que nunca viu (R² = {r2:.2f}: 1 é perfeito, 0 equivale a chutar a média)."),
    "map_title": ("Stations and nearby mining", "Estações e mineração em volta"),
    "pressure_group": ("Mining nearby", "Mineração em volta"),
    "pressure_groups": ("Station groups", "Grupos de estações"),
    "pressure_desc": ("Mining concessions within 25 km", "Concessões de lavra em até 25 km"),
    "high": ("High", "Alta"),
    "medium": ("Medium", "Média"),
    "low": ("Low", "Baixa"),
    "stations": ("stations", "estações"),
    "tooltip_count": ("Concessions within 25 km", "Concessões em até 25 km"),
    "tooltip_area": ("Permitted area", "Área concedida"),
    "limits_title": ("What this does not prove", "O que isto não prova"),
    "limits_body": (
        "- **It does not show cause.** Local rocks are naturally rich in iron and manganese, and "
        "mines are built where those rocks are.\n"
        "- **A permit is not an active mine.** We count mining concessions, not production.\n"
        "- **Mining is a snapshot of today**, while the water samples cover many years.\n"
        "- **We use straight-line distance**, not whether the mine is upstream.",
        "- **Não mostra causa.** As rochas da região já são ricas em ferro e manganês, e as minas "
        "ficam onde estão essas rochas.\n"
        "- **Concessão não é mina em operação.** Contamos autorizações, não produção.\n"
        "- **A mineração é um retrato de hoje**, enquanto as amostras cobrem muitos anos.\n"
        "- **Usamos distância em linha reta**, sem ver se a mina fica rio acima."),
    "footer": (
        'Data: IGAM · ANM/SIGMINE · By <a href="https://lniquinil.github.io">João Gabriel '
        "Niquini Cordeiro</a>",
        'Dados: IGAM · ANM/SIGMINE · Por <a href="https://lniquinil.github.io">João Gabriel '
        "Niquini Cordeiro</a>"),
    "nav_overview": ("Overview", "Visão geral"),
    "nav_explore": ("Exploration", "Exploração"),
    "nav_corr": ("Correlations", "Correlações"),
    "nav_model": ("Model", "Modelo"),
    "expl_title": ("Water quality over time", "Qualidade da água ao longo do tempo"),
    "expl_sub": ("Stations are split into three groups by the mining around them.",
                 "As estações são divididas em três grupos pela mineração em volta."),
    "parameter": ("Parameter", "Parâmetro"),
    "year_range": ("Years", "Anos"),
    "log_scale": ("Log scale (Y axis)", "Escala log (eixo Y)"),
    "sidebar_note": ("The network was much smaller before 2007.",
                     "A rede era bem menor antes de 2007."),
    "no_data": ("No data for these filters.", "Sem dados para estes filtros."),
    "censored_warn": (
        "In {share:.0%} of these samples the lab only said \"less than the limit\". We used half "
        "the limit, so small differences here may not be real.",
        "Em {share:.0%} destas amostras o laboratório só disse \"menor que o limite\". Usamos "
        "metade do limite, então diferenças pequenas podem não ser reais."),
    "annual_median": ("Typical value per year (median of stations)",
                      "Valor típico por ano (mediana das estações)"),
    "distribution_by": ("Each dot is one station", "Cada ponto é uma estação"),
    "year": ("Year", "Ano"),
    "month": ("Month", "Mês"),
    "median": ("Median", "Mediana"),
    "corr_title": ("Correlations", "Correlações"),
    "corr_sub": ("Do stations with more mining nearby have different water? Each station counts once.",
                 "Estações com mais mineração em volta têm água diferente? Cada estação conta uma vez."),
    "full_matrix": ("All combinations (Spearman ρ)", "Todas as combinações (ρ de Spearman)"),
    "matrix_note": (
        "+1: both rise together. −1: one rises as the other falls. 0: no link. "
        "* = unlikely to be luck ({sig} of {total}, after correcting for many tests).",
        "+1: sobem juntos. −1: um sobe e o outro cai. 0: sem relação. "
        "* = difícil ser sorte ({sig} de {total}, já corrigido pelo número de testes)."),
    "confound_title": ("Careful when reading this", "Cuidado ao ler"),
    "confound_text": (
        "A link is not a cause: rocks, sewage and farming also vary across the basin. Nearby "
        "stations also resemble each other, so the * marks are somewhat optimistic.",
        "Relação não é causa: rochas, esgoto e agricultura também mudam ao longo da bacia. "
        "Estações vizinhas também se parecem, então os * são um pouco otimistas."),
    "scatter_explorer": ("Station by station", "Estação por estação"),
    "y_axis_param": ("Water parameter", "Parâmetro da água"),
    "x_axis_pressure": ("Mining measure", "Medida de mineração"),
    "feat_count": ("Concessions", "Concessões"),
    "feat_area": ("Permitted area (ha)", "Área concedida (ha)"),
    "feat_month": ("Month", "Mês"),
    "model_title": ("Can we predict manganese?", "Dá para prever o manganês?"),
    "model_sub": ("Using only the mining around the station and the month, always tested on stations the model never saw.",
                  "Usando só a mineração em volta e o mês, sempre testado em estações que o modelo nunca viu."),
    "r2_rf": ("R² Random Forest", "R² Random Forest"),
    "r2_ridge": ("R² linear model", "R² modelo linear"),
    "model_verdict": (
        "**No.** R² = {r2:.2f} (from {lo:.2f} to {hi:.2f} depending on the split). 1 is "
        "perfect; 0 is the same as always guessing the average.",
        "**Não.** R² = {r2:.2f} (de {lo:.2f} a {hi:.2f}, conforme a divisão). 1 é "
        "perfeito; 0 equivale a chutar sempre a média."),
    "feature_importance": ("What the model relies on", "Em que o modelo se apoia"),
    "importance_note": ("How much R² drops when that information is shuffled. With such a low R², read as a hint only.",
                        "Quanto o R² cai ao embaralhar essa informação. Com R² tão baixo, é só uma pista."),
    "pred_vs_obs": ("Predicted vs. measured", "Previsto vs. medido"),
    "pred_note": ("Predictions for unseen stations; highest 1% hidden.",
                  "Previsões para estações não vistas; o 1% mais alto foi ocultado."),
    "observed_mn": ("Measured Mn [mg/L]", "Mn medido [mg/L]"),
    "predicted_mn": ("Predicted Mn [mg/L]", "Mn previsto [mg/L]"),
    "seasonal_title": ("Rainy vs. dry season", "Chuva vs. seca"),
    "seasonal_text": (
        "Manganese is usually higher in the **rainy season** (Oct–Mar): at the typical station, "
        "**{ratio:.2f}×** the dry-season value. It was higher in {share:.0%} of {n} stations.",
        "O manganês costuma ser maior na **chuva** (out–mar): na estação típica, **{ratio:.2f}×** "
        "o valor da seca. Foi maior em {share:.0%} de {n} estações."),
}


def get_lang() -> str:
    return st.session_state.get("lang", "en")


def t(key: str) -> str:
    en, pt = TEXTS[key]
    return pt if get_lang() == "pt" else en


def lang_selector() -> None:
    names = {"en": "English", "pt": "Português"}
    with st.sidebar:
        st.session_state["lang"] = st.radio("🌐", list(names), format_func=names.get,
                                            key="lang_radio", horizontal=True)
