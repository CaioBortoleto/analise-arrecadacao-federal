-- 03. Como a participação de cada grupo de tributos mudou ao longo dos anos?
-- Técnicas: função de janela SUM() OVER (PARTITION BY) para calcular o percentual do ano.
WITH grupo_ano AS (
    SELECT c.ano, t.grupo, SUM(f.valor_real) AS valor_real
    FROM fato_arrecadacao f
    JOIN dim_calendario c ON c.data = f.data
    JOIN dim_tributo    t ON t.id_tributo = f.id_tributo
    WHERE c.ano <= 2025
    GROUP BY c.ano, t.grupo
)
SELECT ano,
       grupo,
       ROUND(valor_real / 1e9, 1) AS real_bi,
       ROUND(100.0 * valor_real / SUM(valor_real) OVER (PARTITION BY ano), 1) AS participacao_pct
FROM grupo_ano
ORDER BY ano, participacao_pct DESC;
