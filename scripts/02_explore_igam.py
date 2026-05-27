# -*- coding: utf-8 -*-
"""
Exploração inicial dos dados IGAM — Programa Águas de Minas.

PREREQUISITO: Baixar manualmente os arquivos .xlsx do repositório IGAM:
  http://www.repositorioigam.meioambiente.mg.gov.br/
  Buscar: "Séries Históricas de Monitoramento da Qualidade das Águas Superficiais"
  Salvar em: data/raw/igam/

Filtro da bacia do Rio das Velhas:
  # Prefixos de estação da bacia do Rio das Velhas
  # BV = calha principal Rio das Velhas
  # AV = afluentes/áreas do Velhas
  VELHAS_PREFIXES = ("BV", "AV")
"""

import sys
import pandas as pd
from pathlib import Path
import warnings
warnings.filterwarnings("ignore")

# Fix encoding no Windows
if sys.stdout.encoding != 'utf-8':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

IGAM_DIR = Path("data/raw/igam")
OUTPUT_DIR = Path("data/processed")
OUTPUT_DIR.mkdir(exist_ok=True)

# Prefixos de estação da bacia do Rio das Velhas
# BV = calha principal | AV = afluentes do Velhas
VELHAS_PREFIXES = ("BV", "AV")

def find_excel_files() -> list[Path]:
    files = list(IGAM_DIR.glob("*.xlsx")) + list(IGAM_DIR.glob("*.xls"))
    if not files:
        print("NENHUM arquivo .xlsx/.xls encontrado em data/raw/igam/")
        print("Baixe os dados em: http://www.repositorioigam.meioambiente.mg.gov.br/")
        return []
    print(f"Arquivos encontrados: {len(files)}")
    for f in sorted(files):
        print(f"  {f.name} ({f.stat().st_size / 1024:.0f} KB)")
    return sorted(files)


def read_igam_file(path: Path) -> pd.DataFrame | None:
    """Lê um arquivo IGAM e retorna o DataFrame, detectando sheet correta."""
    try:
        xl = pd.ExcelFile(path)
        print(f"\n  Sheets em {path.name}: {xl.sheet_names}")

        # Tentar ler a primeira sheet com dados
        df = pd.read_excel(path, sheet_name=0, header=0)

        # Detectar colunas chave
        cols_upper = {c.upper().strip(): c for c in df.columns}
        print(f"  Shape: {df.shape}")
        print(f"  Colunas: {list(df.columns[:15])}{'...' if len(df.columns) > 15 else ''}")
        return df

    except Exception as e:
        print(f"  ERRO ao ler {path.name}: {e}")
        return None


def filter_velhas(df: pd.DataFrame) -> pd.DataFrame:
    """
    Filtra registros da bacia do Rio das Velhas pelo prefixo da estação.
    BV = calha principal | AV = afluentes do Velhas
    """
    # A coluna de estação é sempre a primeira
    station_col = df.columns[0]
    mask = df[station_col].astype(str).str.startswith(VELHAS_PREFIXES)
    print(f"  Coluna de estacao: '{station_col}'")
    print(f"  Prefixos BV+AV encontrados: {mask.sum()} de {len(df)} registros")
    return df[mask]


def analyze_parameters(df: pd.DataFrame) -> None:
    """Identifica parâmetros de qualidade da água e cobertura de dados."""
    # Excluir colunas de metadados e colunas 'Sinal *'
    param_cols = [
        c for c in df.columns
        if not c.startswith("Sinal ")
        and c not in ["Estação", "Data de Amostragem", "Hora de Amostragem"]
    ]

    # Calcular preenchimento
    coverage = {}
    for col in param_cols:
        non_null = df[col].notna().sum()
        pct = 100 * non_null / len(df)
        if pct > 20:  # Só mostrar parâmetros com >20% de dados
            coverage[col] = (non_null, pct)

    print(f"\n  Parâmetros com >20% de preenchimento ({len(coverage)} de {len(param_cols)} total):")
    for param, (n, pct) in sorted(coverage.items(), key=lambda x: -x[1][1]):
        print(f"    {param}: {n}/{len(df)} ({pct:.0f}%)")


def main():
    print("=" * 60)
    print("EXPLORAÇÃO DADOS IGAM — ÁGUAS DE MINAS")
    print("=" * 60)

    files = find_excel_files()
    if not files:
        return

    all_dfs = []
    for f in files:
        print(f"\n{'─'*50}")
        print(f"Lendo: {f.name}")
        df = read_igam_file(f)
        if df is None:
            continue

        df_velhas = filter_velhas(df)
        if df_velhas.empty:
            print(f"  AVISO: nenhum registro SF5/Velhas encontrado neste arquivo")
            continue

        print(f"  Registros SF5 (Rio das Velhas): {len(df_velhas):,}")
        all_dfs.append(df_velhas)

    if not all_dfs:
        print("\nNenhum dado da bacia SF5 encontrado. Verifique os arquivos IGAM.")
        return

    # Concatenar todos os anos
    df_all = pd.concat(all_dfs, ignore_index=True)
    print(f"\n{'='*60}")
    print(f"TOTAL CONSOLIDADO SF5: {len(df_all):,} registros")

    # Tentar identificar coluna de data
    date_cols = [c for c in df_all.columns if any(k in c.upper() for k in ["DATA", "DATE", "DT_", "ANO", "YEAR"])]
    print(f"Colunas de data: {date_cols}")

    # Tentar identificar coluna de estação
    station_cols = [c for c in df_all.columns if any(k in c.upper() for k in ["ESTAC", "STATION", "COD_", "CODIGO", "PONTO"])]
    print(f"Colunas de estação: {station_cols}")

    analyze_parameters(df_all)

    # Salvar versão filtrada
    out_path = OUTPUT_DIR / "igam_velhas_raw.parquet"
    df_all.to_parquet(out_path)
    print(f"\nSalvo em: {out_path}")

    print("\n✓ Exploração concluída. Verifique os resultados acima.")
    print("  Próximo passo: ajustar colunas de data/estação para análise temporal.")


if __name__ == "__main__":
    main()
