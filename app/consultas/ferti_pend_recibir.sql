-- Consulta fija de /v1/fertilizantes-pendiente-recibir (app/routers/fertilizantes_pendiente_recibir.py).
-- La API la usa como vista en línea: SELECT ... FROM (<esta consulta>) ... WHERE ... ORDER BY.
-- Es el SELECT de sql/IA_FERTI_PEND_RECIBIR.sql del repo thsa-monitoreo-fertilizantes, sin el CREATE VIEW:
-- no hay que crear nada en la base. Un cambio de lógica va en los dos lados.
-- Reglas de este archivo: ver app/consultas/__init__.py.
SELECT
    hca.HCA_CODIGO AS COMPROBANTE_TIPO,
    TO_CHAR(NVL(hca.HCA_SUCURSAL, 0), 'FM0000') || '-' || TO_CHAR(hca.HCA_NUMERO, 'FM00000000') AS COMPROBANTE,
    hca.HCA_FECHA AS FECHA,
    hca.HCA_RENGLON AS RENGLON,
    TRIM(hcv.HCV_ENTIDAD || hcv.HCV_DEPOSITO_TRANSFERENCIA) AS PROVEEDOR_CODIGO,
    TRIM(hcv.HCV_NOMBRE_CUENTA) AS PROVEEDOR,
    TRIM(hca.HCA_ARTICULO) AS ARTICULO_CODIGO,
    art.ART_DESCRIPCION AS ARTICULO,
    CASE WHEN sar.SAR_CODIGO IS NULL THEN NULL
         ELSE sar.SAR_CODIGO || ' - ' || sar.SAR_DESCRIPCION END AS SUBRUBRO,
    hca.HCA_DEPOSITO AS DEPOSITO_CODIGO,
    dd.DPS_DESCRIPCION AS DEPOSITO,
    hca.HCA_CANTIDAD AS CANTIDAD,
    org.CANTIDAD AS PENDIENTE_KG,
    org.CANTIDAD / 1000 AS PENDIENTE_TN,
    CASE WHEN hcv.HCV_MONEDA_ORIGINAL = 'P' THEN 0 ELSE hca.HCA_PRECIO_UNITARIO END AS PRECIO_UNITARIO,
    ROUND(org.CANTIDAD * CASE WHEN hcv.HCV_MONEDA_ORIGINAL = 'P' THEN 0
                              ELSE hca.HCA_PRECIO_UNITARIO END, 2) AS IMPORTE_PENDIENTE,
    NVL(hcv.HCV_MONEDA_ORIGINAL, 'P') AS MONEDA,
    coc.COC_DESCRIPCION AS CONDICION_COMPRA,
    hcte.HCU_FECHA_VENCIMIENTO AS FECHA_VENCIMIENTO_PAGO,
    cp.CPO_LOCALIDAD AS LOCALIDAD_ENTREGA,
    REPLACE(hcv.HCV_COMENTARIOS, CHR(13) || CHR(10), '-') AS COMENTARIOS
FROM SYSADMIN.HISTORICO_COMP_CV_ARTICULOS hca
JOIN SYSADMIN.HISTORICO_COMP_CV hcv
  ON hcv.HCV_COMPRA_VENTA   = hca.HCA_COMPRA_VENTA
 AND hcv.HCV_CODIGO_COMP_CV = hca.HCA_CODIGO
 AND hcv.HCV_SUCURSAL       = hca.HCA_SUCURSAL
 AND hcv.HCV_NUMERO         = hca.HCA_NUMERO
 AND hcv.HCV_FECHA          = hca.HCA_FECHA
JOIN SYSADMIN.ARTICULOS art
  ON art.ART_CODIGO = hca.HCA_ARTICULO
JOIN (
    -- Saldo de cada renglón de compra: orígenes (positivos) menos aplicaciones (negativas).
    -- Igual que el subquery "origenes" de VW_FERTI_PEND_RECIBIR, sólo para el rubro 2 sin
    -- foliares.
    SELECT HCA_COMPRA_VENTA, COMPROBANTE, SUCURSAL, NUMERO, FECHA, RENGLON,
           SUM(CANTIDAD) AS CANTIDAD
      FROM (
            SELECT hca.HCA_COMPRA_VENTA,
                   hca.HCA_CODIGO   AS COMPROBANTE,
                   hca.HCA_SUCURSAL AS SUCURSAL,
                   hca.HCA_NUMERO   AS NUMERO,
                   hca.HCA_FECHA    AS FECHA,
                   hca.HCA_RENGLON  AS RENGLON,
                   SUM(hca.HCA_CANTIDAD) AS CANTIDAD,
                   root.HCV_BLOQUEADO_REMITIR,
                   root.HCV_CONTROL_CREDITICIO
              FROM SYSADMIN.HISTORICO_COMP_CV_ARTICULOS hca
              JOIN SYSADMIN.HISTORICO_COMP_CV hcv
                ON hcv.HCV_COMPRA_VENTA   = hca.HCA_COMPRA_VENTA
               AND hcv.HCV_CODIGO_COMP_CV = hca.HCA_CODIGO
               AND hcv.HCV_SUCURSAL       = hca.HCA_SUCURSAL
               AND hcv.HCV_NUMERO         = hca.HCA_NUMERO
               AND hcv.HCV_FECHA          = hca.HCA_FECHA
              JOIN SYSADMIN.COMPROBANTES_CV ccv
                ON ccv.CCV_COMPRA_VENTA = hcv.HCV_COMPRA_VENTA
               AND ccv.CCV_CODIGO       = hcv.HCV_CODIGO_COMP_CV
              JOIN SYSADMIN.ARTICULOS art
                ON art.ART_CODIGO = hca.HCA_ARTICULO
              JOIN SYSADMIN.HISTORICO_COMP_CV root
                ON root.HCV_COMPRA_VENTA   = hca.HCA_ROOT_COMPRA_VENTA
               AND root.HCV_CODIGO_COMP_CV = hca.HCA_ROOT_CODIGO
               AND root.HCV_SUCURSAL       = hca.HCA_ROOT_SUCURSAL
               AND root.HCV_NUMERO         = hca.HCA_ROOT_NUMERO
               AND root.HCV_FECHA          = hca.HCA_ROOT_FECHA
              LEFT JOIN SYSADMIN.HIST_COMP_CV_ART_ESTADOS_VW est
                ON est.HAE_COMPRA_VENTA = hca.HCA_COMPRA_VENTA
               AND est.HAE_CODIGO       = hca.HCA_CODIGO
               AND est.HAE_SUCURSAL     = hca.HCA_SUCURSAL
               AND est.HAE_NUMERO       = hca.HCA_NUMERO
               AND est.HAE_FECHA        = hca.HCA_FECHA
               AND est.HAE_RENGLON      = hca.HCA_RENGLON
             WHERE hca.HCA_COMPRA_VENTA = 'C'
               AND hcv.HCV_COMPRA_VENTA = 'C'
               AND hcv.HCV_TIPO_ENTIDAD = 3
               AND art.ART_INTERVIENE_CIRCUITO LIKE 'S%'
               AND art.ART_RUBRO = 2
               AND NVL(TO_CHAR(art.ART_SUBRUBRO), '-') <> '24'
               AND NVL(est.HAE_ESTADO, 'A') = 'A'
               AND (
                    (hca.HCA_CODIGO IN ('LIQ2','LIQTER','LTERNI','LTERNU','FCA','FACINT','FAC2','FAC','OC','PAPR','OCG','OCES','OCC','OCDG','NDEKG','OCSC')
                     AND hca.HCA_COMP_ORIGEN IN ('OC','OCSC','OCG','OCES','OCDG','PAPR'))
                    OR (hca.HCA_CODIGO = 'FAD' AND hca.HCA_COMP_ORIGEN = 'OCG')
                    OR (hca.HCA_CODIGO = 'FACEST' AND hca.HCA_COMP_ORIGEN = 'OCES')
                    OR (hca.HCA_CODIGO = 'FAC' AND hca.HCA_COMP_ORIGEN IN ('OCG','OC','OCDG'))
                   )
             GROUP BY hca.HCA_COMPRA_VENTA, hca.HCA_CODIGO, hca.HCA_SUCURSAL, hca.HCA_NUMERO,
                      hca.HCA_FECHA, hca.HCA_RENGLON,
                      root.HCV_BLOQUEADO_REMITIR, root.HCV_CONTROL_CREDITICIO
            UNION ALL
            SELECT 'C',
                   hca.HCA_COMP_ORIGEN,
                   hca.HCA_SUC_ORIGEN,
                   hca.HCA_NRO_ORIGEN,
                   hca.HCA_FECHA_ORIGEN,
                   hca.HCA_RENGLON_ORIGEN,
                   SUM(hca.HCA_CANTIDAD * -1),
                   root.HCV_BLOQUEADO_REMITIR,
                   root.HCV_CONTROL_CREDITICIO
              FROM SYSADMIN.HISTORICO_COMP_CV_ARTICULOS hca
              JOIN SYSADMIN.HISTORICO_COMP_CV hcv
                ON hcv.HCV_COMPRA_VENTA   = hca.HCA_COMPRA_VENTA
               AND hcv.HCV_CODIGO_COMP_CV = hca.HCA_CODIGO
               AND hcv.HCV_SUCURSAL       = hca.HCA_SUCURSAL
               AND hcv.HCV_NUMERO         = hca.HCA_NUMERO
               AND hcv.HCV_FECHA          = hca.HCA_FECHA
              JOIN SYSADMIN.COMPROBANTES_CV ccv
                ON ccv.CCV_COMPRA_VENTA = hcv.HCV_COMPRA_VENTA
               AND ccv.CCV_CODIGO       = hcv.HCV_CODIGO_COMP_CV
              JOIN SYSADMIN.ARTICULOS art
                ON art.ART_CODIGO = hca.HCA_ARTICULO
              JOIN SYSADMIN.HISTORICO_COMP_CV root
                ON root.HCV_COMPRA_VENTA   = hca.HCA_ROOT_COMPRA_VENTA
               AND root.HCV_CODIGO_COMP_CV = hca.HCA_ROOT_CODIGO
               AND root.HCV_SUCURSAL       = hca.HCA_ROOT_SUCURSAL
               AND root.HCV_NUMERO         = hca.HCA_ROOT_NUMERO
               AND root.HCV_FECHA          = hca.HCA_ROOT_FECHA
              LEFT JOIN SYSADMIN.HIST_COMP_CV_ART_ESTADOS_VW est
                ON est.HAE_COMPRA_VENTA = hca.HCA_COMPRA_VENTA
               AND est.HAE_CODIGO       = hca.HCA_CODIGO
               AND est.HAE_SUCURSAL     = hca.HCA_SUCURSAL
               AND est.HAE_NUMERO       = hca.HCA_NUMERO
               AND est.HAE_FECHA        = hca.HCA_FECHA
               AND est.HAE_RENGLON      = hca.HCA_RENGLON
             WHERE hca.HCA_COMPRA_VENTA = 'C'
               AND hcv.HCV_COMPRA_VENTA = 'C'
               AND hcv.HCV_TIPO_ENTIDAD = 3
               AND art.ART_INTERVIENE_CIRCUITO LIKE 'S%'
               AND art.ART_RUBRO = 2
               AND NVL(TO_CHAR(art.ART_SUBRUBRO), '-') <> '24'
               AND NVL(est.HAE_ESTADO, 'A') <> 'R'
               AND hca.HCA_COMP_ORIGEN <> hca.HCA_CODIGO
               AND NVL(ccv.CCV_COMPROBANTE_ESPECIAL, 'X') NOT IN ('C','O','G')
               AND NVL(ccv.CCV_COMPROBANTE_ESPECIAL_CAMPO, 'N') <> 'R'
               AND (NVL(hcv.HCV_CIRCUITO_CV, '0') = '0'
                    OR NVL(ccv.CCV_PARTICIPA_CIRCUITO_CV, 'No') LIKE 'S%')
               AND hca.HCA_COMP_ORIGEN IN ('LIQ2','LIQTER','LTERNI','LTERNU','FCA','FAD','FACINT','FACEST','FAC2','FAC','OC','PAPR','OCG','OCES','OCC','OCDG','NDEKG','OCSC')
             GROUP BY hca.HCA_COMP_ORIGEN, hca.HCA_SUC_ORIGEN, hca.HCA_NRO_ORIGEN,
                      hca.HCA_FECHA_ORIGEN, hca.HCA_RENGLON_ORIGEN,
                      root.HCV_BLOQUEADO_REMITIR, root.HCV_CONTROL_CREDITICIO
           )
     GROUP BY HCA_COMPRA_VENTA, COMPROBANTE, SUCURSAL, NUMERO, FECHA, RENGLON,
              NVL(HCV_BLOQUEADO_REMITIR, 'No'), HCV_CONTROL_CREDITICIO
    HAVING SUM(CANTIDAD) <> 0
) org
  ON org.HCA_COMPRA_VENTA = hca.HCA_COMPRA_VENTA
 AND org.COMPROBANTE      = hca.HCA_CODIGO
 AND org.SUCURSAL         = hca.HCA_SUCURSAL
 AND org.NUMERO           = hca.HCA_NUMERO
 AND org.FECHA            = hca.HCA_FECHA
 AND org.RENGLON          = hca.HCA_RENGLON
JOIN SYSADMIN.ENTIDADES ent
  ON ent.ENT_TIPO_ENTIDAD = hcv.HCV_TIPO_ENTIDAD
 AND ent.ENT_CODIGO       = hcv.HCV_ENTIDAD
LEFT JOIN SYSADMIN.CODIGOS_POSTALES cp
  ON cp.CPO_CODIGO_POSTAL = hcv.HCV_CODIGO_POSTAL_ENTREGA
 AND cp.CPO_SUFIJO_POSTAL = hcv.HCV_SUFIJO_POSTAL_ENTREGA
LEFT JOIN SYSADMIN.CONDICIONES_COMPRA coc
  ON coc.COC_CODIGO = hcv.HCV_CONDICION_COMPRA
LEFT JOIN SYSADMIN.HISTORICO_COMP_CV_CTA_CTE hcte
  ON hcte.HCU_COMPRA_VENTA = hcv.HCV_COMPRA_VENTA
 AND hcte.HCU_CODIGO       = hcv.HCV_CODIGO_COMP_CV
 AND hcte.HCU_SUCURSAL     = hcv.HCV_SUCURSAL
 AND hcte.HCU_NUMERO       = hcv.HCV_NUMERO
 AND hcte.HCU_FECHA        = hcv.HCV_FECHA
 AND hcte.HCU_RENGLON      = 1
LEFT JOIN SYSADMIN.SUBRUBROS_ARTICULOS sar
  ON sar.SAR_CODIGO = art.ART_SUBRUBRO
LEFT JOIN SYSADMIN.DEPOSITOS dd
  ON dd.DPS_CODIGO = hca.HCA_DEPOSITO
WHERE hcv.HCV_COMPRA_VENTA = 'C'
  AND hcv.HCV_TIPO_ENTIDAD = 3
  AND art.ART_INTERVIENE_CIRCUITO LIKE 'S%'
  AND art.ART_RUBRO = 2
  AND NVL(TO_CHAR(art.ART_SUBRUBRO), '-') <> '24'
  AND (
       (hca.HCA_CODIGO IN ('LIQ2','LIQTER','LTERNI','LTERNU','FCA','FACINT','FAC2','FAC','OC','PAPR','OCG','OCES','OCC','OCDG','NDEKG','OCSC')
        AND hca.HCA_COMP_ORIGEN IN ('OC','OCSC','OCG','OCES','OCDG','PAPR'))
       OR (hca.HCA_CODIGO = 'FAD' AND hca.HCA_COMP_ORIGEN = 'OCG')
       OR (hca.HCA_CODIGO = 'FACEST' AND hca.HCA_COMP_ORIGEN = 'OCES')
       OR (hca.HCA_CODIGO = 'FAC' AND hca.HCA_COMP_ORIGEN IN ('OCG','OC','OCDG'))
      )
