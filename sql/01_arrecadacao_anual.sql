-- 01. Quanto a União arrecadou por ano, em valores nominais e reais (corrigidos pelo IPCA)?
-- Técnicas: CTE, agregação, função de janela LAG para o crescimento ano contra ano.
-- 2026 tem só janeiro a outubro, por isso fica fora do cálculo de crescimento anual.
WITH anual AS (
    SELECT c.ano,
           COUNT(DISTINCT c.mes)          AS meses,
           SUM(f.valor_nominal) / 1e9     AS nominal_bi,
           SUM(f.valor_real)    / 1e9     AS real_bi
    FROM fato_arrecadacao f
    JOIN dim_calendario c ON c.data = f.data
    GROUP BY c.ano
)
SELECT ano,
       meses,
       ROUND(nominal_bi, 1) AS nominal_bi,
       ROUND(real_bi, 1)    AS real_bi,
       CASE WHEN meses = 12 AND LAG(meses) OVER (ORDER BY ano) = 12
            THEN ROUND(100.0 * (real_bi / LAG(real_bi) OVER (ORDER BY ano) - 1), 1)
       END AS crescimento_real_pct
FROM anual
ORDER BY ano;
