-- 08. Checagens de qualidade: todas as UFs têm todos os meses? Há valores negativos?
-- Técnicas: contagens com HAVING, filtros de exceção, LEFT JOIN para achar lacunas.
SELECT 'UFs x meses sem nenhum registro' AS checagem, COUNT(*) AS ocorrencias
FROM dim_calendario c
CROSS JOIN dim_uf u
LEFT JOIN fato_arrecadacao f ON f.data = c.data AND f.uf = u.uf
WHERE f.uf IS NULL
UNION ALL
SELECT 'Lançamentos negativos (restituições/ajustes)', COUNT(*)
FROM fato_arrecadacao WHERE valor_nominal < 0
UNION ALL
SELECT 'Soma dos lançamentos negativos (R$ mi)', ROUND(SUM(valor_nominal) / 1e6, 1)
FROM fato_arrecadacao WHERE valor_nominal < 0
UNION ALL
SELECT 'Meses disponíveis', COUNT(*) FROM dim_calendario;
