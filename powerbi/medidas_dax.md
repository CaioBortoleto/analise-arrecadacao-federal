# Medidas DAX do painel

Crie as medidas abaixo em uma tabela vazia chamada `_Medidas` (Página Inicial > Inserir dados > OK, sem colunas).

## 0. Tabela de calendário diária (necessária para inteligência de tempo)

`dim_calendario` tem uma linha por mês. Funções como `SAMEPERIODLASTYEAR` precisam de datas contínuas, então crie também esta tabela calculada (Modelagem > Nova tabela):

```dax
Calendario =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2018, 1, 1 ), DATE ( 2026, 12, 31 ) ),
    "Ano", YEAR ( [Date] ),
    "Mês", MONTH ( [Date] ),
    "Nome do mês", FORMAT ( [Date], "mmm" ),
    "Ano-Mês", FORMAT ( [Date], "yyyy-mm" )
)
```

Depois: marque `Calendario` como tabela de datas (coluna `Date`) e relacione `Calendario[Date]` 1:* `fato_arrecadacao[data]`.

## 1. Medidas base

```dax
Arrecadação Nominal = SUM ( fato_arrecadacao[valor_nominal] )

Arrecadação Real = SUM ( fato_arrecadacao[valor_real] )

Arrecadação Real (R$ bi) = DIVIDE ( [Arrecadação Real], 1e9 )
```

## 2. Comparação com o ano anterior

```dax
Arrecadação Real Ano Anterior =
CALCULATE ( [Arrecadação Real], SAMEPERIODLASTYEAR ( Calendario[Date] ) )

Crescimento Real % =
DIVIDE ( [Arrecadação Real] - [Arrecadação Real Ano Anterior], [Arrecadação Real Ano Anterior] )

Acumulado no Ano =
TOTALYTD ( [Arrecadação Real], Calendario[Date] )

Acumulado no Ano Anterior =
CALCULATE ( [Acumulado no Ano], SAMEPERIODLASTYEAR ( Calendario[Date] ) )
```

## 3. Tendência e participação

```dax
Soma Móvel 12 Meses =
CALCULATE (
    [Arrecadação Real],
    DATESINPERIOD ( Calendario[Date], MAX ( Calendario[Date] ), -12, MONTH )
)

Participação no Total % =
DIVIDE ( [Arrecadação Real], CALCULATE ( [Arrecadação Real], ALL ( dim_uf ), ALL ( dim_tributo ) ) )

Participação da UF % =
DIVIDE ( [Arrecadação Real], CALCULATE ( [Arrecadação Real], ALL ( dim_uf ) ) )

Ranking da UF =
IF (
    HASONEVALUE ( dim_uf[uf] ),
    RANKX ( ALL ( dim_uf ), [Arrecadação Real], , DESC )
)
```

## 4. Formatação sugerida

| Medida | Formato |
|---|---|
| Arrecadação Real (R$ bi) | Número decimal, 1 casa, prefixo "R$ " e sufixo " bi" |
| Crescimento Real %, Participação % | Porcentagem, 1 casa |
| Ranking da UF | Número inteiro |
