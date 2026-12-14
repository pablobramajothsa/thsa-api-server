-- Consulta fija de /v1/fertilizantes-sd-pendientes (app/routers/fertilizantes_sd_pendientes.py).
-- La API la usa como vista en línea: SELECT ... FROM (<esta consulta>) ... WHERE ... ORDER BY.
-- Es el SELECT de sql/IA_FERTI_SD_PENDIENTES.sql del repo thsa-monitoreo-fertilizantes, sin el CREATE VIEW:
-- no hay que crear nada en la base. Un cambio de lógica va en los dos lados.
-- Reglas de este archivo: ver app/consultas/__init__.py.
SELECT
    TRIM(hcv.HCV_ENTIDAD) AS CLIENTE_CODIGO,
    TRIM(hcv.HCV_NOMBRE_CUENTA) AS CLIENTE,
    hca.HCA_CODIGO AS SD_TIPO,
    TO_CHAR(NVL(hca.HCA_SUCURSAL, 0), 'FM0000') || '-' || TO_CHAR(hca.HCA_NUMERO, 'FM00000000') AS SD_NUMERO,
    hca.HCA_FECHA AS SD_FECHA,
    hca.HCA_RENGLON AS SD_RENGLON,
    TRIM(hca.HCA_ARTICULO) AS ARTICULO_CODIGO,
    art.ART_DESCRIPCION AS ARTICULO,
    CASE WHEN sar.SAR_CODIGO IS NULL THEN NULL
         ELSE sar.SAR_CODIGO || ' - ' || sar.SAR_DESCRIPCION END AS SUBRUBRO,
    hca.HCA_CANTIDAD AS CANTIDAD_SD,
    p.PEND AS PENDIENTE_KG,
    p.PEND / 1000 AS PENDIENTE_TN,
    hca.HCA_DEPOSITO AS DEPOSITO_CODIGO,
    dep.DPS_DESCRIPCION AS DEPOSITO,
    hca.HCA_COMP_ORIGEN || ' ' || TO_CHAR(NVL(hca.HCA_SUC_ORIGEN, 0), 'FM0000') || '-'
        || TO_CHAR(hca.HCA_NRO_ORIGEN, 'FM00000000') AS ORIGEN,
    hca.HCA_FECHA_ORIGEN AS ORIGEN_FECHA,
    ven.ENT_NOMBRE AS VENDEDOR,
    REPLACE(hcv.HCV_COMENTARIOS, CHR(13) || CHR(10), ' - ') AS COMENTARIOS
FROM (
    -- Saldo de cada renglón de SD/SDD: cantidad de la SD menos lo aplicado por las OD
    SELECT COMPROBANTE, SUCURSAL, NUMERO, FECHA, RENGLON, SUM(CANT) AS PEND
      FROM (
            SELECT hca.HCA_CODIGO   AS COMPROBANTE,
                   hca.HCA_SUCURSAL AS SUCURSAL,
                   hca.HCA_NUMERO   AS NUMERO,
                   hca.HCA_FECHA    AS FECHA,
                   hca.HCA_RENGLON  AS RENGLON,
                   hca.HCA_CANTIDAD AS CANT
              FROM SYSADMIN.HISTORICO_COMP_CV_ARTICULOS hca
              LEFT JOIN SYSADMIN.HIST_COMP_CV_ART_ESTADOS_VW est
                ON est.HAE_COMPRA_VENTA = hca.HCA_COMPRA_VENTA
               AND est.HAE_CODIGO       = hca.HCA_CODIGO
               AND est.HAE_SUCURSAL     = hca.HCA_SUCURSAL
               AND est.HAE_NUMERO       = hca.HCA_NUMERO
               AND est.HAE_FECHA        = hca.HCA_FECHA
               AND est.HAE_RENGLON      = hca.HCA_RENGLON
             WHERE hca.HCA_COMPRA_VENTA = 'V'
               AND hca.HCA_CODIGO IN ('SD', 'SDD')
               AND NVL(est.HAE_ESTADO, 'A') = 'A'
            UNION ALL
            SELECT hca.HCA_COMP_ORIGEN,
                   hca.HCA_SUC_ORIGEN,
                   hca.HCA_NRO_ORIGEN,
                   hca.HCA_FECHA_ORIGEN,
                   hca.HCA_RENGLON_ORIGEN,
                   -hca.HCA_CANTIDAD
              FROM SYSADMIN.HISTORICO_COMP_CV_ARTICULOS hca
              LEFT JOIN SYSADMIN.HIST_COMP_CV_ART_ESTADOS_VW est
                ON est.HAE_COMPRA_VENTA = hca.HCA_COMPRA_VENTA
               AND est.HAE_CODIGO       = hca.HCA_CODIGO
               AND est.HAE_SUCURSAL     = hca.HCA_SUCURSAL
               AND est.HAE_NUMERO       = hca.HCA_NUMERO
               AND est.HAE_FECHA        = hca.HCA_FECHA
               AND est.HAE_RENGLON      = hca.HCA_RENGLON
             WHERE hca.HCA_COMPRA_VENTA = 'V'
               AND hca.HCA_COMP_ORIGEN IN ('SD', 'SDD')
               AND hca.HCA_CODIGO <> hca.HCA_COMP_ORIGEN
               AND NVL(est.HAE_ESTADO, 'A') <> 'R'
           )
     GROUP BY COMPROBANTE, SUCURSAL, NUMERO, FECHA, RENGLON
    HAVING SUM(CANT) > 0
) p
JOIN SYSADMIN.HISTORICO_COMP_CV_ARTICULOS hca
  ON hca.HCA_COMPRA_VENTA = 'V'
 AND hca.HCA_CODIGO       = p.COMPROBANTE
 AND hca.HCA_SUCURSAL     = p.SUCURSAL
 AND hca.HCA_NUMERO       = p.NUMERO
 AND hca.HCA_FECHA        = p.FECHA
 AND hca.HCA_RENGLON      = p.RENGLON
JOIN SYSADMIN.HISTORICO_COMP_CV hcv
  ON hcv.HCV_COMPRA_VENTA   = hca.HCA_COMPRA_VENTA
 AND hcv.HCV_CODIGO_COMP_CV = hca.HCA_CODIGO
 AND hcv.HCV_SUCURSAL       = hca.HCA_SUCURSAL
 AND hcv.HCV_NUMERO         = hca.HCA_NUMERO
 AND hcv.HCV_FECHA          = hca.HCA_FECHA
JOIN SYSADMIN.ARTICULOS art
  ON art.ART_CODIGO = hca.HCA_ARTICULO
LEFT JOIN SYSADMIN.ENTIDADES ven
  ON ven.ENT_TIPO_ENTIDAD = hcv.HCV_TIPO_ENTIDAD_VENDEDOR
 AND ven.ENT_CODIGO       = hcv.HCV_CODIGO_VENDEDOR
LEFT JOIN SYSADMIN.SUBRUBROS_ARTICULOS sar
  ON sar.SAR_CODIGO = art.ART_SUBRUBRO
LEFT JOIN SYSADMIN.DEPOSITOS dep
  ON dep.DPS_CODIGO = hca.HCA_DEPOSITO
WHERE art.ART_RUBRO = 2
  AND NVL(TO_CHAR(art.ART_SUBRUBRO), '-') <> '24'
  AND hca.HCA_FECHA >= DATE '2021-01-01'
  AND p.PEND >= 1
