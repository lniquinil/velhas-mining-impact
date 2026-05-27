# Reconhecimento de Fontes de Dados — Velhas Mining Impact

## 1. Qualidade da Água

### Fonte primária: IGAM — Programa Águas de Minas

A ANA **não** é a fonte principal aqui. O monitoramento de qualidade da água no Rio das Velhas é feito pelo **IGAM (Instituto Mineiro de Gestão das Águas)**, não pela ANA. A ANA integra esses dados no SNIRH, mas com defasagem e cobertura menor.

| Atributo | Detalhe |
|---|---|
| **Fonte** | IGAM — Programa Águas de Minas |
| **Cobertura temporal** | 1997 – presente (coletas trimestrais) |
| **Cobertura espacial** | ~600 estações em MG; Rio das Velhas = UPGRH SF5 |
| **Parâmetros** | pH, OD, DBO, turbidez, condutividade, metais (Fe, Mn, Zn, etc.), coliformes, etc. |
| **Formato** | Excel (.xls/.xlsx) por trimestre/ano |
| **Acesso** | Download direto — sem autenticação |
| **URL principal** | http://www.repositorioigam.meioambiente.mg.gov.br/ |
| **URL alternativa** | https://portalinfohidro.igam.mg.gov.br/ |

> **Quirk crítico**: O repositório retorna 403 quando acessado por bots mas funciona no browser. Os arquivos são .xls (não CSV), organizados por ano/trimestre. Precisamos baixar e explorar manualmente antes de automatizar.

#### Estrutura esperada dos dados
- Colunas: código da estação, nome, UPGRH, coordenadas, data de coleta, parâmetros (cada um em coluna)
- Filtragem pela bacia: coluna UPGRH = "SF5" (Rio das Velhas)
- Coleta trimestral → ~4 pontos/ano por estação → séries de ~28 anos

### Fonte secundária: ANA HidroWeb

| Atributo | Detalhe |
|---|---|
| **Acesso** | Requer credenciais (solicitar por email: hidro@ana.gov.br) |
| **Endpoint QA** | `/EstacoesTelemetricas/HidroSerieQA/v1` (por código de estação) |
| **Limitação** | Máx. 366 dias por requisição |
| **Recomendação** | **Não usar como fonte primária** — overhead de credencial + limite por requisição não justifica vs. IGAM |

---

## 2. Dados de Mineração

### Fonte: ANM — SIGMINE

| Atributo | Detalhe |
|---|---|
| **Fonte** | Agência Nacional de Mineração (ANM) |
| **Sistema** | SIGMINE — Sistema de Informações Geográficas da Mineração |
| **Dados** | Polígonos de processos minerários (requerimentos, concessões, licenciamentos) |
| **Atualização** | Diária |
| **Formato** | Shapefile (.zip) + KMZ |
| **Acesso** | Download direto — dados abertos, sem autenticação |
| **URL dados.gov.br** | https://dados.gov.br/dados/conjuntos-dados/sistema-de-informacoes-geograficas-da-mineracao-sigmine |
| **Download direto MG** | https://app.anm.gov.br/dadosabertos/SIGMINE/PROCESSOS_MINERARIOS/MG.zip |

> **Vantagem**: O shapefile do SIGMINE para MG contém todos os processos ativos e históricos com atributos de substância mineral, fase do processo, área em hectares, ano de início. Isso é tudo que precisamos para cruzar com as estações de qualidade da água.

---

## 3. Dados Espaciais de Apoio

| Dado | Fonte | URL/Método |
|---|---|---|
| Limite da bacia SF5 | ANA / SNIRH | https://metadados.snirh.gov.br (Otto-codificação) |
| Limite bacia alternativo | HidroWeb | Shapefile de bacias hidrográficas ANA |
| Limites municipais MG | IBGE | https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/ |
| Uso do solo (opcional) | MapBiomas | API pública — pode ser adicionado depois |

---

## 4. Estratégia de Aquisição Recomendada

### Fase 1 — Download manual para exploração
1. Acessar o repositório IGAM no browser e baixar **1-2 anos recentes** de dados (SF5) para entender a estrutura
2. Baixar o shapefile MG do SIGMINE (`MG.zip`)
3. Baixar shapefile dos limites da bacia SF5

### Fase 2 — Script de aquisição automatizado
Após entender a estrutura dos arquivos IGAM, escrever script para:
- Iterar sobre URLs de arquivos por ano (padrão de URL é previsível)
- Concatenar todas as planilhas
- Filtrar por UPGRH = SF5

### Pontos de atenção
- **Consistência temporal**: dados IGAM são trimestrais; SIGMINE é snapshot atual. A correlação temporal com mineração vai depender de atributos de data no shapefile (ex: `DT_INICIO`, `DT_VIGENCIA`)
- **Formato .xls antigo**: arquivos IGAM antigos podem ser `.xls` (Excel 97-2003) — usar `openpyxl` ou `xlrd` dependendo do ano
- **CRS**: SIGMINE usa SIRGAS 2000 (EPSG:4674); confirmar CRS das estações IGAM antes do join espacial

---

## 5. Próximos Passos Imediatos

- [ ] Baixar manualmente 1 arquivo IGAM (ex: 2023) para inspecionar estrutura
- [ ] Baixar shapefile MG do SIGMINE
- [ ] Escrever script de exploração (EDA) para ambas as fontes
- [ ] Confirmar parâmetros disponíveis e densidade de estações na SF5
