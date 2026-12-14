# Como montar o painel no Power BI Desktop

Tempo estimado: 1 a 2 horas. O objetivo é você montar e entender cada visual, porque é isso que vai explicar na entrevista.

## 1. Gerar e importar os dados

1. Rode `python src/etl.py` e depois `python src/exportar_powerbi.py`.
2. No Power BI: **Página Inicial > Obter dados > Pasta de trabalho do Excel** e escolha `powerbi/modelo_arrecadacao.xlsx`.
3. Marque as quatro abas (`fato_arrecadacao`, `dim_calendario`, `dim_uf`, `dim_tributo`) e clique em **Carregar**.

## 2. Modelo (esquema estrela)

Na exibição de **Modelo**, confira os relacionamentos (todos 1:* e direção única):

| Dimensão (lado 1) | Fato (lado *) |
|---|---|
| `dim_uf[uf]` | `fato_arrecadacao[uf]` |
| `dim_tributo[id_tributo]` | `fato_arrecadacao[id_tributo]` |
| `Calendario[Date]` (tabela DAX, ver `medidas_dax.md`) | `fato_arrecadacao[data]` |

`dim_calendario` pode ficar no modelo só como referência do IPCA, sem relacionamento, ou ser removida.

Depois crie as medidas de `medidas_dax.md`.

## 3. Páginas sugeridas

### Página 1 – Visão geral
- **Cartões:** Arrecadação Real (R$ bi) do ano selecionado, Crescimento Real %, Acumulado no Ano.
- **Gráfico de linhas:** `Calendario[Ano-Mês]` × Soma Móvel 12 Meses (tendência sem sazonalidade).
- **Segmentação:** `Calendario[Ano]`.

### Página 2 – Composição por tributo
- **Gráfico de colunas 100% empilhadas:** `Calendario[Ano]` × Arrecadação Real, legenda `dim_tributo[grupo]`.
- **Matriz:** linhas `dim_tributo[grupo]` e `dim_tributo[tributo]` (drill-down), valores Arrecadação Real (R$ bi) e Crescimento Real %.

### Página 3 – Estados
- **Mapa preenchido** ou **mapa de formas:** `dim_uf[nome_uf]` × Participação da UF %.
- **Gráfico de barras:** `dim_uf[uf]` × Arrecadação Real (R$ bi), ordenado.
- **Caixa de texto de aviso:** "De fev/2025 a jan/2026 o arquivo da Receita concentra parte da arrecadação no DF. Compare estados até 2024."

### Página 4 – Sazonalidade
- **Gráfico de colunas:** `Calendario[Nome do mês]` × Arrecadação Real, com `Calendario[Ano]` na segmentação.
- **Texto explicativo:** picos em janeiro, abril, julho e outubro (IRPJ/CSLL trimestrais) e em dezembro (13º salário).

## 4. Publicar

Salve como `powerbi/painel_arrecadacao.pbix`. Se quiser mostrar no GitHub, exporte cada página como imagem (Arquivo > Exportar > PDF ou print) e coloque em `figuras/` com um link no README.
