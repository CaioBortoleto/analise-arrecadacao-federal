"""Exporta as tabelas do banco SQLite para um Excel que o Power BI lê direto.

Por que Excel e não CSV? Números e datas no .xlsx não dependem da configuração regional
(vírgula ou ponto decimal), o que evita erros de importação no Power BI em português.

Uso:  python src/exportar_powerbi.py
Saída: powerbi/modelo_arrecadacao.xlsx (uma aba por tabela do esquema estrela)
"""
from pathlib import Path
import sqlite3

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
BANCO = RAIZ / "data" / "arrecadacao.db"
SAIDA = RAIZ / "powerbi" / "modelo_arrecadacao.xlsx"

TABELAS = ["fato_arrecadacao", "dim_calendario", "dim_uf", "dim_tributo"]


def main() -> None:
    SAIDA.parent.mkdir(exist_ok=True)
    with sqlite3.connect(BANCO) as con, pd.ExcelWriter(SAIDA, engine="openpyxl") as xlsx:
        for tabela in TABELAS:
            df = pd.read_sql(f"SELECT * FROM {tabela}", con)
            if "data" in df.columns:
                df["data"] = pd.to_datetime(df["data"])
            df.to_excel(xlsx, sheet_name=tabela, index=False)
            print(f"ok  {tabela}: {len(df):,} linhas")
    print(f"Arquivo gerado: {SAIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
