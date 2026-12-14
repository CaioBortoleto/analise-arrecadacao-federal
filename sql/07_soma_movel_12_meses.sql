-- 07. Tendência sem sazonalidade: soma móvel de 12 meses da arrecadação real.
-- Técnicas: janela com ROWS BETWEEN 11 PRECEDING AND CURRENT ROW.
WITH mensal AS (
    SELECT c.data, c.ano_mes, SUM(f.valor_real) AS valor_real
    FROM fato_arrecadacao f
    JOIN dim_calendario c ON c.data = f.data
    GROUP BY c.data, c.ano_mes
)
SELECT ano_mes,
       ROUND(valor_real / 1e9, 1) AS real_mes_bi,
       CASE WHEN COUNT(*) OVER (ORDER BY data ROWS BETWEEN 11 PRECEDING AND CURRENT ROW) = 12
            THEN ROUND(SUM(valor_real) OVER (ORDER BY data ROWS BETWEEN 11 PRECEDING AND CURRENT ROW) / 1e9, 1)
       END AS real_12_meses_bi
FROM mensal
ORDER BY data;
