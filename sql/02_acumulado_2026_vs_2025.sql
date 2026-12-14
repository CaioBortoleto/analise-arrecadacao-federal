-- 02. Janeiro a outubro de 2026 contra o mesmo período de 2025: quais grupos de tributos cresceram?
-- Técnicas: agregação condicional (SUM com CASE), JOIN com dimensões, crescimento real.
WITH periodo AS (
    SELECT t.grupo,
           SUM(CASE WHEN c.ano = 2025 THEN f.valor_real END) / 1e9 AS jan_out_2025_bi,
           SUM(CASE WHEN c.ano = 2026 THEN f.valor_real END) / 1e9 AS jan_out_2026_bi
    FROM fato_arrecadacao f
    JOIN dim_calendario c ON c.data = f.data
    JOIN dim_tributo    t ON t.id_tributo = f.id_tributo
    WHERE c.ano IN (2025, 2026) AND c.mes <= 10
    GROUP BY t.grupo
)
SELECT grupo,
       ROUND(jan_out_2025_bi, 1) AS jan_out_2025_bi,
       ROUND(jan_out_2026_bi, 1) AS jan_out_2026_bi,
       ROUND(jan_out_2026_bi - jan_out_2025_bi, 1) AS diferenca_bi,
       ROUND(100.0 * (jan_out_2026_bi / jan_out_2025_bi - 1), 1) AS crescimento_real_pct
FROM periodo
UNION ALL
SELECT 'TOTAL',
       ROUND(SUM(jan_out_2025_bi), 1), ROUND(SUM(jan_out_2026_bi), 1),
       ROUND(SUM(jan_out_2026_bi) - SUM(jan_out_2025_bi), 1),
       ROUND(100.0 * (SUM(jan_out_2026_bi) / SUM(jan_out_2025_bi) - 1), 1)
FROM periodo
ORDER BY jan_out_2026_bi DESC;
