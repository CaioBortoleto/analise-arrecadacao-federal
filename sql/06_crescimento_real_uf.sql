-- 06. Quais estados mais cresceram em termos reais entre 2019 (pré-pandemia) e 2024?
-- 2025 fica de fora por causa da distorção na UF de fev/2025 a jan/2026 (ver consulta 09).
-- Técnicas: pivot com CASE, taxa média anual composta (CAGR) com POWER, RANK por região.
WITH base AS (
    SELECT f.uf,
           SUM(CASE WHEN c.ano = 2019 THEN f.valor_real END) AS real_2019,
           SUM(CASE WHEN c.ano = 2024 THEN f.valor_real END) AS real_2024
    FROM fato_arrecadacao f
    JOIN dim_calendario c ON c.data = f.data
    WHERE c.ano IN (2019, 2024)
    GROUP BY f.uf
)
SELECT u.uf, u.nome_uf, u.regiao,
       ROUND(b.real_2019 / 1e9, 1) AS real_2019_bi,
       ROUND(b.real_2024 / 1e9, 1) AS real_2024_bi,
       ROUND(100.0 * (b.real_2024 / b.real_2019 - 1), 1) AS crescimento_real_pct,
       ROUND(100.0 * (POWER(b.real_2024 / b.real_2019, 1.0 / 5) - 1), 2) AS cagr_real_pct,
       RANK() OVER (PARTITION BY u.regiao ORDER BY b.real_2024 / b.real_2019 DESC) AS posicao_na_regiao
FROM base b
JOIN dim_uf u ON u.uf = b.uf
ORDER BY crescimento_real_pct DESC;
