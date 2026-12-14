-- Consulta fija de /v1/fertilizantes-stock (app/routers/fertilizantes_stock.py).
-- La API la usa como vista en línea: SELECT ... FROM (<esta consulta>) ... WHERE ... ORDER BY.
-- Es el SELECT de sql/IA_FERTI_STOCK.sql del repo thsa-monitoreo-fertilizantes, sin el CREATE VIEW:
-- no hay que crear nada en la base. Un cambio de lógica va en los dos lados.
-- Reglas de este archivo: ver app/consultas/__init__.py.
SELECT
    TRIM(s.ART_CODIGO) AS ARTICULO_CODIGO,
    MAX(s.DESCRIPCION_ARTICULO) AS ARTICULO,
    MAX(CASE WHEN sar.SAR_CODIGO IS NULL THEN NULL
             ELSE sar.SAR_CODIGO || ' - ' || sar.SAR_DESCRIPCION END) AS SUBRUBRO,
    s.DPS_CODIGO AS DEPOSITO_CODIGO,
    MAX(s.DESCRIPCION_DEPOSITO) AS DEPOSITO,
    SUM(s.STOCK) AS STOCK_KG,
    SUM(s.STOCK) / 1000 AS STOCK_TN,
    MAX(s.DESCRIPCION_MEDIDA) AS UNIDAD
FROM SYSADMIN.VW_FERTI_STOCK s
LEFT JOIN SYSADMIN.ARTICULOS art
  ON art.ART_CODIGO = s.ART_CODIGO
LEFT JOIN SYSADMIN.SUBRUBROS_ARTICULOS sar
  ON sar.SAR_CODIGO = art.ART_SUBRUBRO
WHERE NVL(TO_CHAR(art.ART_SUBRUBRO), '-') <> '24'
GROUP BY TRIM(s.ART_CODIGO), s.DPS_CODIGO
