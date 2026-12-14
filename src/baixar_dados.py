"""Baixa os dados brutos usados no projeto.

- Arrecadação por UF (Receita Federal, dados abertos)
- IPCA – variação mensal (Banco Central, SGS série 433)

Uso:  python src/baixar_dados.py
"""
from pathlib import Path
from urllib.request import Request, urlopen
import csv
import json

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "data" / "raw"

ARQUIVOS = {
    "arrecadacao-estado.csv": "https://www.gov.br/receitafederal/dados/arrecadacao-estado.csv",
    "arrecadacao-estado-metadados.pdf": "https://www.gov.br/receitafederal/dados/arrecadacao-estado-metadados.pdf",
}
IPCA_URL = ("https://api.bcb.gov.br/dados/serie/bcdata.sgs.433/dados"
            "?formato=json&dataInicial=01/01/2016&dataFinal=31/12/2030")


def baixar(url: str) -> bytes:
    with urlopen(Request(url, headers={"User-Agent": "python-urllib"}), timeout=120) as r:
        return r.read()


def main() -> None:
    DESTINO.mkdir(parents=True, exist_ok=True)
    for nome, url in ARQUIVOS.items():
        (DESTINO / nome).write_bytes(baixar(url))
        print(f"ok  {nome}")

    ipca = json.loads(baixar(IPCA_URL))
    with open(DESTINO / "ipca_variacao_mensal_sgs433.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["data", "valor"])
        for linha in ipca:
            w.writerow([linha["data"], linha["valor"]])
    print(f"ok  ipca_variacao_mensal_sgs433.csv ({len(ipca)} meses)")


if __name__ == "__main__":
    main()
