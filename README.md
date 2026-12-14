# Arrecadação Federal por Estado e por Tributo (2018–2026)

Análise da arrecadação da União com **dados abertos da Receita Federal**, corrigidos pela inflação (IPCA), usando **SQL** como ferramenta principal, **Python/pandas** para os gráficos e um modelo pronto para **Power BI**.

![Arrecadação anual](figuras/01_arrecadacao_anual.png)

## Perguntas respondidas

| # | Pergunta | Consulta |
|---|---|---|
| 1 | Quanto a União arrecadou por ano, descontada a inflação? | [`01_arrecadacao_anual.sql`](sql/01_arrecadacao_anual.sql) |
| 2 | Como 2026 está em relação a 2025 (jan–out)? | [`02_acumulado_2026_vs_2025.sql`](sql/02_acumulado_2026_vs_2025.sql) |
| 3 | Qual o peso de cada tributo e como mudou? | [`03_composicao_por_grupo.sql`](sql/03_composicao_por_grupo.sql) |
| 4 | Em que meses a arrecadação se concentra? | [`04_sazonalidade.sql`](sql/04_sazonalidade.sql) |
| 5 | Quão concentrada é a arrecadação entre os estados? | [`05_ranking_uf_2024.sql`](sql/05_ranking_uf_2024.sql) |
| 6 | Quais estados mais cresceram (2019–2024)? | [`06_crescimento_real_uf.sql`](sql/06_crescimento_real_uf.sql) |
| 7 | Qual a tendência sem a sazonalidade? | [`07_soma_movel_12_meses.sql`](sql/07_soma_movel_12_meses.sql) |
| 8 | Os dados têm lacunas ou valores estranhos? | [`08_qualidade_dos_dados.sql`](sql/08_qualidade_dos_dados.sql) |
| 9 | Por que o DF "explode" em 2025? | [`09_anomalia_uf_df.sql`](sql/09_anomalia_uf_df.sql) |

Recursos de SQL usados: CTEs, JOINs em esquema estrela, agregação condicional (`SUM(CASE ...)`), funções de janela (`LAG`, `RANK`, `SUM() OVER` com `PARTITION BY` e `ROWS BETWEEN`), `UNION ALL` e checagens de qualidade com `LEFT JOIN`.

## Principais resultados

- **Crescimento real de ~35% entre 2018 e 2025**: de R$ 2,23 tri para R$ 3,02 tri (valores de out/2026). Só 2020 teve queda forte (−6,9%).
- **2026 até outubro: +5,7% real** sobre o mesmo período de 2025 (+R$ 144 bi), puxado por Imposto de Renda, comércio exterior e IOF.
- **O Imposto de Renda passou a Previdência** como maior fonte em 2021: 32,1% do total em 2025, contra 25,8% da Previdência.
- **Calendário fiscal claro:** janeiro, abril, julho e outubro ficam acima da média (IRPJ/CSLL trimestrais), e dezembro também (13º salário). Fevereiro é o mês mais fraco.
- **Concentração:** SP responde por 39% e SP + RJ por 56% da arrecadação de 2024, porque o tributo é registrado no domicílio fiscal de quem paga.

![Sazonalidade](figuras/04_sazonalidade.png)

## Qualidade dos dados: o que foi encontrado

Antes de concluir qualquer coisa, os dados foram conferidos. Três problemas apareceram:

1. **Três formatos numéricos no mesmo arquivo** (`2137276,74`, `91.155.798` e `47,953,915`). Uma conversão simples apagava esses valores e **subestimava jun/2023 em R$ 57 bi**. A função `converter_numero` em [`src/etl.py`](src/etl.py) trata os três casos.
2. **Dezembro/2025 incompleto:** o arquivo soma R$ 261,7 bi nesse mês, contra R$ 292,7 bi do relatório oficial. Por isso 2025 aparece com +2,6% real aqui, contra +3,65% divulgado pela Receita. Os outros anos batem com os números oficiais (2024: R$ 2.651 bi no arquivo × R$ 2.652 bi oficial).
3. **Distorção na UF entre fev/2025 e jan/2026:** a fatia do DF salta de ~7% para 15–25% e depois volta ao normal, enquanto SP e RJ caem na mesma proporção. O total nacional não muda. Sem essa checagem, a análise teria publicado um "crescimento real de 250% do DF". As comparações entre estados usam 2024 como último ano completo.

![Anomalia no DF](figuras/06_anomalia_df.png)

## Estrutura

```
analise-arrecadacao-federal/
├── data/raw/                  # dados brutos (Receita Federal e IPCA)
├── src/
│   ├── baixar_dados.py        # baixa os dados das fontes oficiais
│   ├── etl.py                 # limpa, converte para formato longo, deflaciona e carrega no SQLite
│   └── exportar_powerbi.py    # exporta o esquema estrela para Excel (Power BI)
├── sql/                       # 9 consultas de análise, uma pergunta por arquivo
├── notebooks/
│   └── analise_arrecadacao.ipynb   # análise completa com gráficos e conclusões
├── powerbi/
│   ├── modelo_arrecadacao.xlsx     # tabelas do modelo prontas para importar
│   ├── medidas_dax.md              # medidas DAX (crescimento, acumulado, soma móvel, ranking)
│   └── guia_dashboard.md           # passo a passo do painel
└── figuras/                   # gráficos gerados pelo notebook
```

### Modelo de dados (esquema estrela)

```
dim_calendario (data, ano, mes, IPCA, fator_deflacao)
        │
dim_uf ─┼─ fato_arrecadacao (data, uf, id_tributo, valor_nominal, valor_real)
        │
dim_tributo (id_tributo, tributo, grupo, administrado_rfb)
```

## Como reproduzir

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt

python src/baixar_dados.py        # opcional: os dados brutos já estão em data/raw
python src/etl.py                 # cria data/arrecadacao.db
python src/exportar_powerbi.py    # cria powerbi/modelo_arrecadacao.xlsx
```

Depois abra `notebooks/analise_arrecadacao.ipynb`. As consultas da pasta `sql/` também rodam em qualquer cliente SQLite, como o DB Browser for SQLite ou o DBeaver.

## Fontes

- Receita Federal – [Repositório de Dados Abertos](https://www.gov.br/receitafederal/dados): `arrecadacao-estado.csv` e metadados (dados até out/2026).
- Banco Central – [SGS, série 433 (IPCA, variação mensal)](https://api.bcb.gov.br/dados/serie/bcdata.sgs.433/dados?formato=json).
- Total oficial de 2025 usado na conferência: divulgação da Receita Federal de 22/01/2026 (R$ 2,887 tri).

## Limitações

- Valores reais corrigidos pelo IPCA (inflação ao consumidor). Outros deflatores dariam números um pouco diferentes.
- A UF indica onde o tributo foi recolhido, não onde a atividade econômica aconteceu.
- Dezembro/2025 está incompleto no arquivo por UF e o período fev/2025–jan/2026 tem distorção entre estados.

---
Autor: **Caio Bortoleto** · [GitHub](https://github.com/CaioBortoleto)
