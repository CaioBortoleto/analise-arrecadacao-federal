-- 09. Investigação: por que o Distrito Federal "explode" em 2025?
-- Participação mensal de DF, SP e RJ na arrecadação total.
-- Resultado: de fev/2025 a jan/2026 a fatia do DF salta de ~7% para 15–25% e depois volta ao normal,
-- enquanto SP e RJ caem no mesmo período. O total do país não muda, só a distribuição entre UFs.
-- Conclusão prática: comparações entre estados desse período não são confiáveis.
SELECT c.ano_mes,
       ROUND(100.0 * SUM(CASE WHEN f.uf = 'DF' THEN f.valor_nominal END) / SUM(f.valor_nominal), 1) AS df_pct,
       ROUND(100.0 * SUM(CASE WHEN f.uf = 'SP' THEN f.valor_nominal END) / SUM(f.valor_nominal), 1) AS sp_pct,
       ROUND(100.0 * SUM(CASE WHEN f.uf = 'RJ' THEN f.valor_nominal END) / SUM(f.valor_nominal), 1) AS rj_pct
FROM fato_arrecadacao f
JOIN dim_calendario c ON c.data = f.data
WHERE c.ano >= 2023
GROUP BY c.ano_mes
ORDER BY c.ano_mes;
