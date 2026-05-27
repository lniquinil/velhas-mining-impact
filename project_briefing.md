# Briefing — Projeto Bacia Hidrográfica × Mineração

## Contexto

Este projeto é o segundo item do portfólio técnico de João Gabriel Niquini Cordeiro, engenheiro químico com background em hidrometalurgia e dados ambientais. O primeiro projeto (Hydromet Simulator) atua na escala de bancada — precipitação seletiva de metais em salmouras. Este segundo projeto atua na escala regional: o impacto da atividade mineradora na qualidade da água de uma bacia hidrográfica brasileira.

A narrativa do portfólio é: **da bancada ao território**. Os dois projetos juntos mostram que João pensa em sistemas — do reator ao rio.

---

## Pergunta central do projeto

**Como a atividade mineradora no Quadrilátero Ferrífero afeta a qualidade da água do Rio das Velhas ao longo do tempo?**

*(Pergunta provisória — pode ser refinada conforme os dados disponíveis)*

---

## Objetivos

### Objetivo principal
Construir um app Streamlit público que cruze dados de qualidade da água (ANA) com dados de atividade mineradora (ANM) na bacia do Rio das Velhas, permitindo exploração visual interativa dos dados.

### Objetivos secundários
- Mostrar correlações espaciais e temporais entre pontos de monitoramento de qualidade da água e áreas de concessão minerária próximas
- Incluir pelo menos um modelo preditivo simples (regressão ou série temporal) sobre um parâmetro de qualidade relevante (pH, turbidez, metais dissolvidos)
- Publicar o código no GitHub como repositório público

---

## Público-alvo do app

Primário: professores canadenses de engenharia química/ambiental avaliando o portfólio de João.
Secundário: qualquer pessoa com interesse em mineração e recursos hídricos no Brasil.

O app deve ser compreensível sem conhecimento prévio da bacia — contexto mínimo embutido na interface.

---

## Fontes de dados previstas

| Fonte | Dado | Formato |
|-------|------|---------|
| ANA (SNIRH) | Qualidade da água — séries históricas por estação | CSV / API |
| ANM | Processos minerários ativos e históricos | Shapefile / CSV |
| IBGE | Limites municipais e estaduais | Shapefile |
| MapBiomas | Uso do solo (opcional, enriquecimento) | GeoTIFF / API |

---

## Stack tecnológico

- **Python** — processamento e análise (Pandas, GeoPandas)
- **Streamlit** — interface do app
- **Folium ou Pydeck** — mapa interativo
- **Plotly** — gráficos de série temporal e correlação
- **Scikit-learn** — modelo preditivo (se incluído)
- **GitHub** — versionamento e deploy via Streamlit Cloud

---

## Escopo — o que é e o que não é

### É
- App de exploração de dados públicos com mapa + gráficos
- Análise de correlação espacial e temporal
- Um modelo preditivo simples e bem comunicado
- Interface bilíngue (PT/EN) se viável sem overhead grande

### Não é
- Modelo geoquímico mecanístico (isso já é o Hydromet Simulator)
- Dashboard operacional em tempo real
- Análise de todas as bacias do Brasil
- Paper científico — é um projeto de portfólio

---

## Critério de "pronto"

O projeto está pronto para o portfólio quando:
1. O app está no Streamlit Cloud com URL pública
2. O repositório GitHub está público com README claro
3. Um visitante sem contexto consegue entender o que o app mostra em menos de 30 segundos
4. O card do projeto no site de portfólio está preenchido com descrição, tech stack e links

---

## Conexão com o portfólio

Quando pronto, este projeto ocupa o slot **02** no site `lniquinil.github.io`. O card já existe como placeholder. A narrativa do card deve reforçar a ponte entre mineração e impacto ambiental — complementando o Hydromet Simulator sem repetir o mesmo tema.

---

## Estado atual

- [ ] Definição final da pergunta e recorte geográfico
- [ ] Download e exploração dos dados da ANA para a bacia do Rio das Velhas
- [ ] Download e exploração dos dados de concessões minerárias da ANM
- [ ] Cruzamento espacial dos dados
- [ ] Análise exploratória e identificação de correlações
- [ ] Modelo preditivo (definir parâmetro alvo)
- [ ] Construção do app Streamlit
- [ ] Deploy no Streamlit Cloud
- [ ] README e documentação
- [ ] Atualização do portfólio
