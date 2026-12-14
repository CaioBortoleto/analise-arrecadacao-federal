-- 05. Ranking dos estados em 2024: quanto cada UF representa e quão concentrada é a arrecadação?
-- Técnicas: RANK(), percentual do total e percentual acumulado com janela ordenada.
-- Atenção: a UF é a do domicílio fiscal de quem paga. Empresas com sede em SP ou no DF
-- recolhem lá tributos gerados em todo o país.
-- Usamos 2024 porque de fev/2025 a jan/2026 o arquivo tem uma distorção na UF (ver consulta 09).
WITH uf_ano AS (
    SELECT u.uf, u.nome_uf, u.regiao, SUM(f.valor_nominal) AS valor
    FROM fato_arrecadacao f
    JOIN dim_calendario c ON c.data = f.data
    JOIN dim_uf         u ON u.uf = f.uf
    WHERE c.ano = 2024
    GROUP BY u.uf, u.nome_uf, u.regiao
)
SELECT RANK() OVER (ORDER BY valor DESC) AS posicao,
       uf, nome_uf, regiao,
       ROUND(valor / 1e9, 1) AS arrecadacao_bi,
       ROUND(100.0 * valor / SUM(valor) OVER (), 2) AS participacao_pct,
       ROUND(100.0 * SUM(valor) OVER (ORDER BY valor DESC ROWS UNBOUNDED PRECEDING)
                   / SUM(valor) OVER (), 1) AS participacao_acumulada_pct
FROM uf_ano
ORDER BY posicao;
