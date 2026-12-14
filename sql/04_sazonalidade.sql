-- 04. Existe sazonalidade? Qual o peso médio de cada mês na arrecadação do ano (2018 a 2025)?
-- Técnicas: CTE em duas etapas, percentual dentro do ano com janela, média entre anos.
WITH mensal AS (
    SELECT c.ano, c.mes, c.nome_mes, SUM(f.valor_real) AS valor_real
    FROM fato_arrecadacao f
    JOIN dim_calendario c ON c.data = f.data
    WHERE c.ano BETWEEN 2018 AND 2025
    GROUP BY c.ano, c.mes, c.nome_mes
),
peso AS (
    SELECT ano, mes, nome_mes,
           100.0 * valor_real / SUM(valor_real) OVER (PARTITION BY ano) AS peso_pct
    FROM mensal
)
SELECT mes,
       nome_mes,
       ROUND(AVG(peso_pct), 2) AS peso_medio_pct,
       ROUND(MIN(peso_pct), 2) AS menor_pct,
       ROUND(MAX(peso_pct), 2) AS maior_pct
FROM peso
GROUP BY mes, nome_mes
ORDER BY mes;
