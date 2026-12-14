"""ETL: CSV bruto da Receita Federal  ->  banco SQLite em esquema estrela.

Etapas
1. Leitura do CSV (latin-1, separador ';', formato largo: um tributo por coluna).
2. Limpeza dos números: o arquivo mistura três formatos (ver `converter_numero`).
3. Formato longo (tidy): uma linha por mês × UF × tributo.
4. Deflação pelo IPCA: valores em R$ do último mês disponível.
5. Carga no SQLite: dim_calendario, dim_uf, dim_tributo, fato_arrecadacao.

Uso:  python src/etl.py
"""
from pathlib import Path
import sqlite3

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
BRUTO = RAIZ / "data" / "raw"
BANCO = RAIZ / "data" / "arrecadacao.db"

ANO_INICIAL = 2018  # a partir de 2018 as colunas do arquivo são estáveis (ver README)

MESES = {"Janeiro": 1, "Fevereiro": 2, "Março": 3, "Abril": 4, "Maio": 5, "Junho": 6,
         "Julho": 7, "Agosto": 8, "Setembro": 9, "Outubro": 10, "Novembro": 11, "Dezembro": 12}

UFS = {
    "AC": ("Acre", "Norte"), "AL": ("Alagoas", "Nordeste"), "AM": ("Amazonas", "Norte"),
    "AP": ("Amapá", "Norte"), "BA": ("Bahia", "Nordeste"), "CE": ("Ceará", "Nordeste"),
    "DF": ("Distrito Federal", "Centro-Oeste"), "ES": ("Espírito Santo", "Sudeste"),
    "GO": ("Goiás", "Centro-Oeste"), "MA": ("Maranhão", "Nordeste"), "MG": ("Minas Gerais", "Sudeste"),
    "MS": ("Mato Grosso do Sul", "Centro-Oeste"), "MT": ("Mato Grosso", "Centro-Oeste"),
    "PA": ("Pará", "Norte"), "PB": ("Paraíba", "Nordeste"), "PE": ("Pernambuco", "Nordeste"),
    "PI": ("Piauí", "Nordeste"), "PR": ("Paraná", "Sul"), "RJ": ("Rio de Janeiro", "Sudeste"),
    "RN": ("Rio Grande do Norte", "Nordeste"), "RO": ("Rondônia", "Norte"), "RR": ("Roraima", "Norte"),
    "RS": ("Rio Grande do Sul", "Sul"), "SC": ("Santa Catarina", "Sul"), "SE": ("Sergipe", "Nordeste"),
    "SP": ("São Paulo", "Sudeste"), "TO": ("Tocantins", "Norte"),
}


def grupo_do_tributo(coluna: str) -> str:
    """Agrupa as colunas do arquivo em grupos usuais de análise fiscal."""
    c = coluna.upper()
    if c.startswith(("IRPF", "IRPJ", "IRRF")):
        return "Imposto de Renda"
    if c.startswith("RECEITA PREVIDENCI") or c.startswith("CPSSS") or c.startswith("CONTRIBUIÇÃO PLANO SEG"):
        return "Previdência"
    if c.startswith("COFINS"):
        return "Cofins"
    if c.startswith("CONTRIBUIÇÃO PARA O PIS"):
        return "PIS/Pasep"
    if c.startswith("CSLL"):
        return "CSLL"
    if c.startswith("IPI"):
        return "IPI"
    if c.startswith("IMPOSTO S/ OPERAÇÕES FINANCEIRAS"):
        return "IOF"
    if c.startswith(("IMPOSTO SOBRE IMPORTAÇÃO", "IMPOSTO SOBRE EXPORTAÇÃO")):
        return "Comércio exterior"
    if c.startswith("ADMINISTRADAS POR OUTROS"):
        return "Não administradas pela RFB"
    return "Outras receitas"


def converter_numero(valor) -> float | None:
    """Converte os textos numéricos do arquivo.

    O CSV mistura três formatos:
    - padrão brasileiro sem milhar:  2137276,74   (vírgula decimal)
    - ponto como separador de milhar: 91.155.798   (jun/2023 e mai/2024)
    - vírgula como separador de milhar: 47,953,915 (2001–2002)
    """
    if valor is None or pd.isna(valor):
        return None
    texto = str(valor).strip()
    if texto == "":
        return None
    if texto.count(",") > 1:
        texto = texto.replace(",", "")
    elif "." in texto:
        texto = texto.replace(".", "").replace(",", ".")
    else:
        texto = texto.replace(",", ".")
    return float(texto)


def ler_arrecadacao() -> pd.DataFrame:
    bruto = pd.read_csv(BRUTO / "arrecadacao-estado.csv", sep=";", encoding="latin-1", dtype=str)
    bruto.columns = [c.strip() for c in bruto.columns]
    longo = bruto.melt(id_vars=["Ano", "Mês", "UF"], var_name="tributo", value_name="valor_texto")
    longo["valor_nominal"] = longo["valor_texto"].map(converter_numero)
    longo = longo.dropna(subset=["valor_nominal"])
    longo["ano"] = longo["Ano"].astype(int)
    longo["mes"] = longo["Mês"].map(MESES).astype(int)
    longo = longo[longo["ano"] >= ANO_INICIAL]
    longo = longo[longo["valor_nominal"] != 0]
    longo["data"] = pd.to_datetime(dict(year=longo["ano"], month=longo["mes"], day=1)).dt.strftime("%Y-%m-%d")
    return longo.rename(columns={"UF": "uf"})[["data", "uf", "tributo", "valor_nominal"]]


def ler_ipca(ultimo_mes: str) -> pd.DataFrame:
    """Índice de preços encadeado a partir das variações mensais; base = último mês da arrecadação."""
    ipca = pd.read_csv(BRUTO / "ipca_variacao_mensal_sgs433.csv", sep=";", dtype=str)
    ipca["data"] = pd.to_datetime(ipca["data"], format="%d/%m/%Y").dt.strftime("%Y-%m-%d")
    ipca["variacao_pct"] = ipca["valor"].astype(float)
    ipca = ipca.sort_values("data").reset_index(drop=True)
    ipca["indice"] = (1 + ipca["variacao_pct"] / 100).cumprod()
    if ultimo_mes not in set(ipca["data"]):
        raise ValueError(f"IPCA não tem o mês {ultimo_mes}. Atualize com src/baixar_dados.py")
    base = ipca.loc[ipca["data"] == ultimo_mes, "indice"].iloc[0]
    ipca["fator_deflacao"] = base / ipca["indice"]
    return ipca[["data", "variacao_pct", "indice", "fator_deflacao"]]


def montar_dimensoes(fato: pd.DataFrame, ipca: pd.DataFrame):
    datas = pd.to_datetime(sorted(fato["data"].unique()))
    nomes_mes = {v: k for k, v in MESES.items()}
    calendario = pd.DataFrame({
        "data": datas.strftime("%Y-%m-%d"),
        "ano": datas.year,
        "mes": datas.month,
        "nome_mes": [nomes_mes[m] for m in datas.month],
        "trimestre": datas.quarter,
        "ano_mes": datas.strftime("%Y-%m"),
    }).merge(ipca, on="data", how="left")

    uf = pd.DataFrame([(sigla, nome, regiao) for sigla, (nome, regiao) in UFS.items()],
                      columns=["uf", "nome_uf", "regiao"])

    tributos = sorted(fato["tributo"].unique())
    tributo = pd.DataFrame({"id_tributo": range(1, len(tributos) + 1), "tributo": tributos})
    tributo["grupo"] = tributo["tributo"].map(grupo_do_tributo)
    tributo["administrado_rfb"] = (tributo["grupo"] != "Não administradas pela RFB").astype(int)
    return calendario, uf, tributo


def main() -> None:
    fato = ler_arrecadacao()
    ultimo_mes = fato["data"].max()
    ipca = ler_ipca(ultimo_mes)
    calendario, uf, tributo = montar_dimensoes(fato, ipca)

    fato = fato.merge(tributo[["id_tributo", "tributo"]], on="tributo").merge(
        calendario[["data", "fator_deflacao"]], on="data")
    fato["valor_real"] = fato["valor_nominal"] * fato["fator_deflacao"]
    fato = fato[["data", "uf", "id_tributo", "valor_nominal", "valor_real"]].sort_values(["data", "uf", "id_tributo"])

    if BANCO.exists():
        BANCO.unlink()
    with sqlite3.connect(BANCO) as con:
        con.executescript("""
            CREATE TABLE dim_calendario (data TEXT PRIMARY KEY, ano INTEGER, mes INTEGER, nome_mes TEXT,
                trimestre INTEGER, ano_mes TEXT, variacao_pct REAL, indice REAL, fator_deflacao REAL);
            CREATE TABLE dim_uf (uf TEXT PRIMARY KEY, nome_uf TEXT, regiao TEXT);
            CREATE TABLE dim_tributo (id_tributo INTEGER PRIMARY KEY, tributo TEXT, grupo TEXT, administrado_rfb INTEGER);
            CREATE TABLE fato_arrecadacao (
                data TEXT REFERENCES dim_calendario(data),
                uf TEXT REFERENCES dim_uf(uf),
                id_tributo INTEGER REFERENCES dim_tributo(id_tributo),
                valor_nominal REAL, valor_real REAL,
                PRIMARY KEY (data, uf, id_tributo));
        """)
        calendario.to_sql("dim_calendario", con, if_exists="append", index=False)
        uf.to_sql("dim_uf", con, if_exists="append", index=False)
        tributo.to_sql("dim_tributo", con, if_exists="append", index=False)
        fato.to_sql("fato_arrecadacao", con, if_exists="append", index=False)
        con.execute("CREATE INDEX ix_fato_uf ON fato_arrecadacao(uf)")
        con.execute("CREATE INDEX ix_fato_tributo ON fato_arrecadacao(id_tributo)")

    print(f"Banco criado: {BANCO.relative_to(RAIZ)}")
    print(f"  fato_arrecadacao: {len(fato):,} linhas | {fato['data'].min()} a {ultimo_mes}")
    print(f"  valores reais em R$ de {ultimo_mes[:7]} (IPCA)")


if __name__ == "__main__":
    main()
