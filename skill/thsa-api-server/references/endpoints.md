# Endpoints de la THSA API Server

<!-- Generado por scripts/generar_skill.py desde el código de thsa-api-server. No editar a mano: editar skill_fuente/ o app/routers/ y regenerar. -->

Todos requieren `Authorization: Bearer <token>` (ver SKILL.md). Los listados responden
`{"page", "limit", "total", "data"}`; `data` es una lista de filas con los campos de la
tabla de cada recurso.

## Contenido

- [Campos con su ubicación y el productor asociado (una fila por productor) — `/v1/campos`](#campos-con-su-ubicacin-y-el-productor-asociado-una-fila-por-productor--v1campos)
- [Distancias de cada campo a las plantas: kilómetros según el formulario 1116A y según el transportista — `/v1/campos-plantas-distancias`](#distancias-de-cada-campo-a-las-plantas-kilmetros-segn-el-formulario-1116a-y-segn-el-transportista--v1campos-plantas-distancias)
- [Relación campo - productor (las columnas de campo y productor de IA_CAMPOS) — `/v1/campos-productores`](#relacin-campo---productor-las-columnas-de-campo-y-productor-de-iacampos--v1campos-productores)
- [Tarifas CATAC: precio por tonelada según kilómetros y fecha de vigencia — `/v1/catac`](#tarifas-catac-precio-por-tonelada-segn-kilmetros-y-fecha-de-vigencia--v1catac)
- [Maestro de choferes — `/v1/choferes`](#maestro-de-choferes--v1choferes)
- [Choferes activos — `/v1/choferes-activos`](#choferes-activos--v1choferes-activos)
- [Choferes no activos — `/v1/choferes-no-activos`](#choferes-no-activos--v1choferes-no-activos)
- [Renglones de comprobantes de compra pendientes de facturar — `/v1/compras-pendientes-facturas`](#renglones-de-comprobantes-de-compra-pendientes-de-facturar--v1compras-pendientes-facturas)
- [Renglones de compras pendientes de notas de crédito / débito — `/v1/compras-pendientes-ncnd`](#renglones-de-compras-pendientes-de-notas-de-crdito--dbito--v1compras-pendientes-ncnd)
- [Maestro de empresas de transporte — `/v1/empresas-transporte`](#maestro-de-empresas-de-transporte--v1empresas-transporte)
- [Regímenes de impuestos (retenciones y percepciones) — `/v1/impuestos-regimenes`](#regmenes-de-impuestos-retenciones-y-percepciones--v1impuestos-regimenes)
- [Plantas — `/v1/plantas`](#plantas--v1plantas)
- [Maestro de productores — `/v1/productores`](#maestro-de-productores--v1productores)
- [Padrón SISA de AFIP (Sistema de Información Simplificado Agrícola): estado de cada CUIT en el padrón y su categoría (productor, corredor, acopiador) — `/v1/padron-sisa`](#padrn-sisa-de-afip-sistema-de-informacin-simplificado-agrcola-estado-de-cada-cuit-en-el-padrn-y-su-categora-productor-corredor-acopiador--v1padron-sisa)
- [Monitoreo de cupos por contrato de venta: kilos y toneladas pactados, asignados, enviados sin descargar y descargados, y cantidad de cupos, por contrato — `/v1/monitoreo-cupos-contratos`](#monitoreo-de-cupos-por-contrato-de-venta-kilos-y-toneladas-pactados-asignados-enviados-sin-descargar-y-descargados-y-cantidad-de-cupos-por-contrato--v1monitoreo-cupos-contratos)
- [Stock físico de fertilizantes (sin foliares) por artículo y depósito propio — `/v1/fertilizantes-stock`](#stock-fsico-de-fertilizantes-sin-foliares-por-artculo-y-depsito-propio--v1fertilizantes-stock)
- [Compras de fertilizantes (sin foliares) pendientes de recibir, una fila por renglón — `/v1/fertilizantes-pendiente-recibir`](#compras-de-fertilizantes-sin-foliares-pendientes-de-recibir-una-fila-por-rengln--v1fertilizantes-pendiente-recibir)
- [Solicitudes de despacho (SD y SDD) de fertilizantes con saldo pendiente de Orden de Despacho, una fila por renglón — `/v1/fertilizantes-sd-pendientes`](#solicitudes-de-despacho-sd-y-sdd-de-fertilizantes-con-saldo-pendiente-de-orden-de-despacho-una-fila-por-rengln--v1fertilizantes-sd-pendientes)

---

## Campos con su ubicación y el productor asociado (una fila por productor) — `/v1/campos`

Vista `IA_CAMPOS`. Campos con su ubicación y el productor asociado (una fila por productor).

**Notas**

- CAMPO_CODIGO no es único: un campo puede estar asociado a varios productores. La fila se
identifica por (CAMPO_CODIGO, PRODUCTOR_CODIGO), que se usa como desempate del orden. Por
eso el detalle devuelve una lista (una fila por productor).
- Nota: PRODUCTOR_CUIT puede ser un dato personal (CUIT de persona física).

### `GET /v1/campos` — listado paginado

| Parámetro | Tipo | Valores / límites | Descripción |
|---|---|---|---|
| `productor_codigo` | texto | 1 a 10 caracteres | Igualdad exacta |
| `productor_cuit` | texto | 1 a 14 caracteres | Igualdad exacta |
| `codigo_postal` | texto | 1 a 42 caracteres | Igualdad exacta |
| `localidad` | texto | 1 a 50 caracteres | CPO_LOCALIDAD exacta |
| `sort` | texto | `campo_codigo` (default), `campo_nombre`, `cpo_localidad`, `productor_codigo`, `productor_nombre` | Columna de orden |
| `order` | texto | `asc` (default), `desc` | Dirección del orden |
| `page` | entero | ≥ 1, ≤ 100000, default `1` | Número de página (desde 1) |
| `limit` | entero | ≥ 1, ≤ 100, default `20` | Registros por página (1 a 100) |

### `GET /v1/campos/{campo_codigo}` — detalle

`campo_codigo`: entero, ≥ 1, ≤ 9999999. Devuelve una **lista** con todas las filas de ese valor; `404` si no existe.

### Campos de cada fila

| Campo | Tipo |
|---|---|
| `campo_codigo` | entero |
| `campo_nombre` | texto o null |
| `domicilio` | texto o null |
| `codigo_postal` | texto o null |
| `cpo_localidad` | texto o null |
| `kilometros` | texto o null |
| `productor_codigo` | texto o null |
| `productor_nombre` | texto o null |
| `productor_cuit` | texto o null |
| `url` | texto o null |

---

## Distancias de cada campo a las plantas: kilómetros según el formulario 1116A y según el transportista — `/v1/campos-plantas-distancias`

Vista `IA_CAMPOS_PLANTAS_DISTANCIAS`. Distancias de cada campo a las plantas: kilómetros según el formulario 1116A y según el transportista.

**Notas**

- 45076 filas, 14603 campos. Ninguna combinación de columnas es única: hay filas
  repetidas idénticas (37722 distintas) y 30183 filas sin planta (PLANTA_CODIGO nulo).
  El orden desempata por todas las columnas, así que solo empatan filas idénticas.
- El detalle por campo devuelve una lista (hasta 42 filas por campo).
- PLANTA_NOMBRE trae espacios de relleno: la respuesta los quita.

### `GET /v1/campos-plantas-distancias` — listado paginado

| Parámetro | Tipo | Valores / límites | Descripción |
|---|---|---|---|
| `planta_codigo` | entero | ≥ 0 | Igualdad exacta |
| `sort` | texto | `campo_codigo` (default), `planta_codigo`, `planta_nombre` | Columna de orden |
| `order` | texto | `asc` (default), `desc` | Dirección del orden |
| `page` | entero | ≥ 1, ≤ 100000, default `1` | Número de página (desde 1) |
| `limit` | entero | ≥ 1, ≤ 100, default `20` | Registros por página (1 a 100) |

### `GET /v1/campos-plantas-distancias/{campo_codigo}` — detalle

`campo_codigo`: entero, ≥ 1, ≤ 9999999. Devuelve una **lista** con todas las filas de ese valor; `404` si no existe.

### Campos de cada fila

| Campo | Tipo |
|---|---|
| `campo_codigo` | entero |
| `planta_codigo` | entero o null |
| `planta_nombre` | texto o null |
| `kms_1116a` | número o null |
| `kms_transportista` | número o null |

---

## Relación campo - productor (las columnas de campo y productor de IA_CAMPOS) — `/v1/campos-productores`

Vista `IA_CAMPOS_PRODUCTORES`. Relación campo - productor (las columnas de campo y productor de IA_CAMPOS).

**Notas**

- Clave única (CAMPO_CODIGO, PRODUCTOR_CODIGO): 4334 filas, 4311 campos. Un campo puede
  tener varios productores, por eso el detalle devuelve una lista.
- PRODUCTOR_CODIGO viene con espacios de relleno ("   4904"): los filtros comparan con
  TRIM y la respuesta devuelve el código recortado.
- PRODUCTOR_CUIT puede ser un dato personal (CUIT de persona física).

### `GET /v1/campos-productores` — listado paginado

| Parámetro | Tipo | Valores / límites | Descripción |
|---|---|---|---|
| `productor_codigo` | texto | 1 a 10 caracteres | Igualdad exacta |
| `productor_cuit` | texto | 1 a 14 caracteres | Igualdad exacta |
| `sort` | texto | `campo_codigo` (default), `campo_nombre`, `productor_codigo`, `productor_nombre` | Columna de orden |
| `order` | texto | `asc` (default), `desc` | Dirección del orden |
| `page` | entero | ≥ 1, ≤ 100000, default `1` | Número de página (desde 1) |
| `limit` | entero | ≥ 1, ≤ 100, default `20` | Registros por página (1 a 100) |

### `GET /v1/campos-productores/{campo_codigo}` — detalle

`campo_codigo`: entero, ≥ 1, ≤ 9999999. Devuelve una **lista** con todas las filas de ese valor; `404` si no existe.

### Campos de cada fila

| Campo | Tipo |
|---|---|
| `campo_codigo` | entero |
| `campo_nombre` | texto o null |
| `productor_codigo` | texto o null |
| `productor_nombre` | texto o null |
| `productor_cuit` | texto o null |

---

## Tarifas CATAC: precio por tonelada según kilómetros y fecha de vigencia — `/v1/catac`

Vista `IA_CATAC`. Tarifas CATAC: precio por tonelada según kilómetros y fecha de vigencia.

**Notas**

- Clave única (TARIFA_CODIGO, FECHA_VIGENCIA_DESDE, KILOMETROS): 134510 filas, 159
  tarifas, vigencias de 2006 a 2023.
- Sin endpoint de detalle: una tarifa tiene hasta 2400 filas. Se consulta con filtros
  (tarifa_codigo, kilometros, fecha_desde / fecha_hasta sobre FECHA_VIGENCIA_DESDE).
- SEGUNDA_TARIFA estaba vacía en todas las filas.

### `GET /v1/catac` — listado paginado

| Parámetro | Tipo | Valores / límites | Descripción |
|---|---|---|---|
| `tarifa_codigo` | entero | ≥ 0 | Igualdad exacta |
| `kilometros` | entero | ≥ 0 | Igualdad exacta |
| `sort` | texto | `tarifa_codigo` (default), `tarifa_nombre`, `fecha_vigencia_desde`, `kilometros` | Columna de orden |
| `order` | texto | `asc` (default), `desc` | Dirección del orden |
| `page` | entero | ≥ 1, ≤ 100000, default `1` | Número de página (desde 1) |
| `limit` | entero | ≥ 1, ≤ 100, default `20` | Registros por página (1 a 100) |
| `fecha_desde` | fecha `AAAA-MM-DD` |  | Fecha mínima (inclusive) |
| `fecha_hasta` | fecha `AAAA-MM-DD` |  | Fecha máxima (inclusive) |

### Campos de cada fila

| Campo | Tipo |
|---|---|
| `tarifa_codigo` | entero |
| `tarifa_nombre` | texto o null |
| `fecha_vigencia_desde` | fecha y hora (ISO 8601) o null |
| `kilometros` | entero o null |
| `tarifa_por_tn` | número o null |
| `segunda_tarifa` | número o null |

---

## Maestro de choferes — `/v1/choferes`

Vista `IA_CHOFERES`. Maestro de choferes.

**Notas**

- CODIGO es texto (solo dígitos, sin relleno). 54810 filas, 54775 códigos: hay 35 filas
  repetidas idénticas, por eso el detalle devuelve una sola fila.
- PRO_EMPRESA_TRANSPORTE viene con espacios de relleno ("  42420"): filtros con TRIM.
- ACTIVO: "Si", "No" o "Ap" (1 fila; significado a confirmar). Para choferes activos
  usar este listado con activo=Si.
- ZONA es un código corto, sin ceros a la izquierda ni relleno (p. ej. "1" = Carlos
  Casares); el nombre viene en ZONA_DESCRIPCION.
- Datos personales: NOMBRE, CUIT, PRO_CARNET_CONDUCTOR y patentes.

### `GET /v1/choferes` — listado paginado

| Parámetro | Tipo | Valores / límites | Descripción |
|---|---|---|---|
| `cuit` | texto | 1 a 14 caracteres | Igualdad exacta |
| `comercial_codigo` | texto | 1 a 20 caracteres | Igualdad exacta |
| `zona` | texto | 1 a 5 caracteres | Igualdad exacta |
| `categoria` | entero | ≥ 0 | Igualdad exacta |
| `activo` | texto | 1 a 2 caracteres | Si, No o Ap |
| `pro_empresa_transporte` | texto | 1 a 10 caracteres | Igualdad exacta |
| `pro_patente_camion` | texto | 1 a 10 caracteres | Igualdad exacta |
| `sort` | texto | `codigo` (default), `nombre`, `zona`, `categoria` | Columna de orden |
| `order` | texto | `asc` (default), `desc` | Dirección del orden |
| `page` | entero | ≥ 1, ≤ 100000, default `1` | Número de página (desde 1) |
| `limit` | entero | ≥ 1, ≤ 100, default `20` | Registros por página (1 a 100) |

### `GET /v1/choferes/{codigo}` — detalle

`codigo`: texto, 1 a 20 caracteres, solo letras y números. Devuelve **un objeto** (una fila); `404` si no existe.

### Campos de cada fila

| Campo | Tipo |
|---|---|
| `codigo` | texto |
| `nombre` | texto o null |
| `cuit` | texto o null |
| `comercial_codigo` | texto o null |
| `comercial_nombre` | texto o null |
| `zona` | texto o null |
| `zona_descripcion` | texto o null |
| `categoria` | entero o null |
| `categoria_nombre` | texto o null |
| `activo` | texto o null |
| `pro_empresa_transporte` | texto o null |
| `ent_nombre` | texto o null |
| `pro_carnet_conductor` | texto o null |
| `pro_patente_camion` | texto o null |
| `pro_patente_acoplado` | texto o null |
| `tipo_camion` | texto o null |
| `pro_kilos_maximos` | entero o null |

---

## Choferes activos — `/v1/choferes-activos`

Vista `IA_CHOFERES_ACTIVOS`. Choferes activos.

**Notas**

- ATENCIÓN: la vista devolvía lo mismo que IA_CHOFERES (54810 filas, incluidas 12567 con
  ACTIVO = "No"). Revisar la definición de la vista con quien la mantiene. Mientras
  tanto, para choferes activos usar `/v1/choferes` con activo=Si.
- Mismo contenido y criterios que `/v1/choferes` (CODIGO texto, filas
  repetidas idénticas, relleno en PRO_EMPRESA_TRANSPORTE, datos personales).

### `GET /v1/choferes-activos` — listado paginado

| Parámetro | Tipo | Valores / límites | Descripción |
|---|---|---|---|
| `cuit` | texto | 1 a 14 caracteres | Igualdad exacta |
| `comercial_codigo` | texto | 1 a 20 caracteres | Igualdad exacta |
| `zona` | texto | 1 a 5 caracteres | Igualdad exacta |
| `categoria` | entero | ≥ 0 | Igualdad exacta |
| `activo` | texto | 1 a 2 caracteres | Si, No o Ap |
| `pro_empresa_transporte` | texto | 1 a 10 caracteres | Igualdad exacta |
| `pro_patente_camion` | texto | 1 a 10 caracteres | Igualdad exacta |
| `sort` | texto | `codigo` (default), `nombre`, `zona`, `categoria` | Columna de orden |
| `order` | texto | `asc` (default), `desc` | Dirección del orden |
| `page` | entero | ≥ 1, ≤ 100000, default `1` | Número de página (desde 1) |
| `limit` | entero | ≥ 1, ≤ 100, default `20` | Registros por página (1 a 100) |

### `GET /v1/choferes-activos/{codigo}` — detalle

`codigo`: texto, 1 a 20 caracteres, solo letras y números. Devuelve **un objeto** (una fila); `404` si no existe.

### Campos de cada fila

| Campo | Tipo |
|---|---|
| `codigo` | texto |
| `nombre` | texto o null |
| `cuit` | texto o null |
| `comercial_codigo` | texto o null |
| `comercial_nombre` | texto o null |
| `zona` | texto o null |
| `zona_descripcion` | texto o null |
| `categoria` | entero o null |
| `categoria_nombre` | texto o null |
| `activo` | texto o null |
| `pro_empresa_transporte` | texto o null |
| `ent_nombre` | texto o null |
| `pro_carnet_conductor` | texto o null |
| `pro_patente_camion` | texto o null |
| `pro_patente_acoplado` | texto o null |
| `tipo_camion` | texto o null |
| `pro_kilos_maximos` | entero o null |

---

## Choferes no activos — `/v1/choferes-no-activos`

Vista `IA_CHOFERES_NO_ACTIVOS`. Choferes no activos.

**Notas**

- ATENCIÓN: la vista estaba vacía (0 filas), aunque IA_CHOFERES tiene 12567 choferes con
  ACTIVO = "No". Revisar la definición de la vista con quien la mantiene. Mientras
  tanto, usar `/v1/choferes` con activo=No.
- Mismo contenido y criterios que `/v1/choferes`.

### `GET /v1/choferes-no-activos` — listado paginado

| Parámetro | Tipo | Valores / límites | Descripción |
|---|---|---|---|
| `cuit` | texto | 1 a 14 caracteres | Igualdad exacta |
| `comercial_codigo` | texto | 1 a 20 caracteres | Igualdad exacta |
| `zona` | texto | 1 a 5 caracteres | Igualdad exacta |
| `categoria` | entero | ≥ 0 | Igualdad exacta |
| `activo` | texto | 1 a 2 caracteres | Si, No o Ap |
| `pro_empresa_transporte` | texto | 1 a 10 caracteres | Igualdad exacta |
| `pro_patente_camion` | texto | 1 a 10 caracteres | Igualdad exacta |
| `sort` | texto | `codigo` (default), `nombre`, `zona`, `categoria` | Columna de orden |
| `order` | texto | `asc` (default), `desc` | Dirección del orden |
| `page` | entero | ≥ 1, ≤ 100000, default `1` | Número de página (desde 1) |
| `limit` | entero | ≥ 1, ≤ 100, default `20` | Registros por página (1 a 100) |

### `GET /v1/choferes-no-activos/{codigo}` — detalle

`codigo`: texto, 1 a 20 caracteres, solo letras y números. Devuelve **un objeto** (una fila); `404` si no existe.

### Campos de cada fila

| Campo | Tipo |
|---|---|
| `codigo` | texto |
| `nombre` | texto o null |
| `cuit` | texto o null |
| `comercial_codigo` | texto o null |
| `comercial_nombre` | texto o null |
| `zona` | texto o null |
| `zona_descripcion` | texto o null |
| `categoria` | entero o null |
| `categoria_nombre` | texto o null |
| `activo` | texto o null |
| `pro_empresa_transporte` | texto o null |
| `ent_nombre` | texto o null |
| `pro_carnet_conductor` | texto o null |
| `pro_patente_camion` | texto o null |
| `pro_patente_acoplado` | texto o null |
| `tipo_camion` | texto o null |
| `pro_kilos_maximos` | entero o null |

---

## Renglones de comprobantes de compra pendientes de facturar — `/v1/compras-pendientes-facturas`

Vista `IA_COMPRAS_PENDIENTES_FACTURAS`. Renglones de comprobantes de compra pendientes de facturar.

**Notas**

- Clave única (HCA_CODIGO, HCA_SUCURSAL, HCA_NUMERO, HCA_RENGLON): 34 filas.
- Sin endpoint de detalle: un comprobante se consulta filtrando hca_codigo,
  hca_sucursal y hca_numero (devuelve todos sus renglones).
- HCV_ENTIDAD (proveedor) y HCA_ENTIDAD vienen con espacios de relleno: filtros con TRIM.
- Varias columnas son VARCHAR2(0) (siempre nulas) o estaban vacías; se publican igual
  para respetar la definición de la vista.

### `GET /v1/compras-pendientes-facturas` — listado paginado

| Parámetro | Tipo | Valores / límites | Descripción |
|---|---|---|---|
| `hca_codigo` | texto | 1 a 2 caracteres | Igualdad exacta |
| `hca_sucursal` | entero | ≥ 0 | Igualdad exacta |
| `hca_numero` | entero | ≥ 0 | Igualdad exacta |
| `hcv_entidad` | texto | 1 a 60 caracteres | Código del proveedor |
| `hca_articulo` | texto | 1 a 20 caracteres | Igualdad exacta |
| `sort` | texto | `hca_codigo` (default), `hca_fecha`, `hca_numero`, `ent_nombre`, `hcu_fecha_vencimiento` | Columna de orden |
| `order` | texto | `asc` (default), `desc` | Dirección del orden |
| `page` | entero | ≥ 1, ≤ 100000, default `1` | Número de página (desde 1) |
| `limit` | entero | ≥ 1, ≤ 100, default `20` | Registros por página (1 a 100) |
| `fecha_desde` | fecha `AAAA-MM-DD` |  | Fecha mínima (inclusive) |
| `fecha_hasta` | fecha `AAAA-MM-DD` |  | Fecha máxima (inclusive) |

### Campos de cada fila

| Campo | Tipo |
|---|---|
| `hca_compra_venta` | texto o null |
| `hca_codigo` | texto |
| `hca_sucursal` | entero o null |
| `hca_numero` | entero o null |
| `hca_fecha` | fecha y hora (ISO 8601) o null |
| `hca_renglon` | entero o null |
| `hca_codigo1` | texto o null |
| `hca_sucursal1` | entero o null |
| `hca_numero1` | entero o null |
| `hca_fecha1` | fecha y hora (ISO 8601) o null |
| `xarticulo` | texto o null |
| `hca_articulo` | texto o null |
| `hca_cantidad` | número o null |
| `cantidad_pendiente` | número o null |
| `hca_precio_unitario` | número o null |
| `importe` | número o null |
| `art_descripcion` | texto o null |
| `comprobante` | texto o null |
| `hcv_tipo_entidad` | entero o null |
| `hcv_entidad` | texto o null |
| `ent_nombre` | texto o null |
| `hcv_nombre_cuenta` | texto o null |
| `hcv_comentarios` | texto o null |
| `hca_fecha_de_entrega` | fecha y hora (ISO 8601) o null |
| `hcv_codigo_postal_entrega` | entero o null |
| `hcv_sufijo_postal_entrega` | texto o null |
| `localidad_entrega` | texto o null |
| `hcv_lugar_entrega` | texto o null |
| `hca_partida` | texto o null |
| `hca_tipo_entidad` | entero o null |
| `hca_entidad` | texto o null |
| `hca_deposito` | entero o null |
| `hca_fecha_vencimiento` | fecha y hora (ISO 8601) o null |
| `hcv_codigo_vendedor` | texto o null |
| `nombre_vendedor` | texto o null |
| `hcv_condicion_compra` | texto o null |
| `coc_descripcion` | texto o null |
| `hcu_fecha_vencimiento` | fecha y hora (ISO 8601) o null |
| `ent_zona` | texto o null |
| `hcv_campo` | entero o null |
| `cam_descripcion` | texto o null |
| `x_campo` | texto o null |
| `x_campo_descripcion` | texto o null |
| `hcv_especie` | texto o null |
| `hcv_cosecha` | texto o null |
| `x_deposito` | texto o null |
| `x_deposito_descripcion` | texto o null |
| `hcv_moneda_original` | texto o null |
| `unidades_origen` | número o null |
| `hcv_tipo_entidad_transportista` | entero o null |
| `hcv_transportista` | texto o null |
| `hcv_nombre_transportista` | texto o null |
| `hcv_tipo_entidad_emp_transport` | entero o null |
| `hcv_emp_transporte` | texto o null |
| `hcv_nombre_emp_transporte` | texto o null |
| `hcv_domicilio_emp_transporte` | texto o null |
| `hcv_codigo_postal_emp_transpor` | entero o null |
| `hcv_sufijo_postal_emp_transpor` | texto o null |
| `hcv_cuit_emp_transporte` | texto o null |
| `unidades_pendientes` | número o null |
| `comp_ambos` | texto o null |
| `art_principio_activo` | texto o null |
| `condicion_compra_origen` | texto o null |
| `dsc_condicion_compra_origen` | texto o null |
| `fecha_vencimiento_origen` | fecha y hora (ISO 8601) o null |
| `hcv_bloqueado_remitir` | texto o null |
| `hcv_control_crediticio` | texto o null |
| `hca_tarifa_flete` | número o null |
| `hca_tarifa_descarga` | número o null |
| `hca_tarifa_servicio` | número o null |
| `root_compra_venta` | texto o null |
| `root_codigo_comp_cv` | texto o null |
| `root_sucursal` | texto o null |
| `root_numero` | texto o null |
| `root_fecha` | texto o null |
| `hcv_patente_camion` | texto o null |
| `hcv_patente_acoplado` | texto o null |
| `hcv_liquida_viaje` | texto o null |
| `hcv_no_calcula_flete` | texto o null |
| `hcv_segun_flete_articulos` | texto o null |
| `hcv_numero_documento_fiscal` | texto o null |
| `desc_condicion_flete` | texto o null |
| `hcv_sucursal_emisora` | texto o null |
| `cuit_transportista` | texto o null |
| `descipcion_rubro` | texto o null |
| `descipcion_subrubro` | texto o null |
| `hca_precio_interno` | número o null |
| `hcv_cod_entidad_cta_y_orden` | texto o null |
| `proveedor_cyo` | texto o null |
| `tc` | número o null |
| `remitos_sf` | texto o null |
| `nombre_productor_partida` | texto o null |
| `art_categoria_toxicologica` | texto o null |
| `presentacion_vta` | texto o null |
| `dsc_presentacion_vta` | texto o null |
| `hca_lista_precio` | entero o null |
| `hcv_circuito_cv` | texto o null |
| `hcv_cv_hcv_generado` | texto o null |
| `hcv_cod_hcv_generado` | texto o null |
| `hcv_deposito_transferencia` | texto o null |
| `root_nro_comp_ext` | texto o null |
| `art_unidad_medida` | texto o null |
| `umd_descripcion` | texto o null |
| `hcc_centro_costo` | texto o null |
| `hcc_importe` | número o null |
| `hcc_unidades` | número o null |
| `hcv_tipo_operacion` | texto o null |
| `hca_cuenta_contable` | texto o null |
| `hcv_ejercicio` | texto o null |
| `hca_ejercicio` | texto o null |
| `hca_observacion_articulo` | texto o null |
| `hcv_cod_comp_externo` | texto o null |
| `hcv_suc_comp_externo` | entero o null |
| `hcv_nro_comp_externo` | entero o null |

---

## Renglones de compras pendientes de notas de crédito / débito — `/v1/compras-pendientes-ncnd`

Vista `IA_COMPRAS_PENDIENTES_NCND`. Renglones de compras pendientes de notas de crédito / débito.

**Notas**

- Clave única (HCA_CODIGO, HCA_SUCURSAL, HCA_NUMERO, HCA_RENGLON): 2 filas.
- Sin endpoint de detalle: un comprobante se consulta filtrando hca_codigo,
  hca_sucursal y hca_numero (devuelve todos sus renglones).
- HCV_ENTIDAD (proveedor) y HCA_ENTIDAD vienen con espacios de relleno: filtros con TRIM.
- Varias columnas son VARCHAR2(0) (siempre nulas) o estaban vacías; se publican igual
  para respetar la definición de la vista.

### `GET /v1/compras-pendientes-ncnd` — listado paginado

| Parámetro | Tipo | Valores / límites | Descripción |
|---|---|---|---|
| `hca_codigo` | texto | 1 a 2 caracteres | Igualdad exacta |
| `hca_sucursal` | entero | ≥ 0 | Igualdad exacta |
| `hca_numero` | entero | ≥ 0 | Igualdad exacta |
| `hcv_entidad` | texto | 1 a 60 caracteres | Código del proveedor |
| `hca_articulo` | texto | 1 a 20 caracteres | Igualdad exacta |
| `sort` | texto | `hca_codigo` (default), `hca_fecha`, `hca_numero`, `ent_nombre`, `hcu_fecha_vencimiento` | Columna de orden |
| `order` | texto | `asc` (default), `desc` | Dirección del orden |
| `page` | entero | ≥ 1, ≤ 100000, default `1` | Número de página (desde 1) |
| `limit` | entero | ≥ 1, ≤ 100, default `20` | Registros por página (1 a 100) |
| `fecha_desde` | fecha `AAAA-MM-DD` |  | Fecha mínima (inclusive) |
| `fecha_hasta` | fecha `AAAA-MM-DD` |  | Fecha máxima (inclusive) |

### Campos de cada fila

| Campo | Tipo |
|---|---|
| `hca_compra_venta` | texto o null |
| `hca_codigo` | texto |
| `hca_sucursal` | entero o null |
| `hca_numero` | entero o null |
| `hca_fecha` | fecha y hora (ISO 8601) o null |
| `hca_renglon` | entero o null |
| `hca_codigo1` | texto o null |
| `hca_sucursal1` | entero o null |
| `hca_numero1` | entero o null |
| `hca_fecha1` | fecha y hora (ISO 8601) o null |
| `xarticulo` | texto o null |
| `hca_articulo` | texto o null |
| `hca_cantidad` | número o null |
| `cantidad_pendiente` | número o null |
| `hca_precio_unitario` | número o null |
| `importe` | número o null |
| `art_descripcion` | texto o null |
| `comprobante` | texto o null |
| `hcv_tipo_entidad` | entero o null |
| `hcv_entidad` | texto o null |
| `ent_nombre` | texto o null |
| `hcv_nombre_cuenta` | texto o null |
| `hcv_comentarios` | texto o null |
| `hca_fecha_de_entrega` | fecha y hora (ISO 8601) o null |
| `hcv_codigo_postal_entrega` | entero o null |
| `hcv_sufijo_postal_entrega` | texto o null |
| `localidad_entrega` | texto o null |
| `hcv_lugar_entrega` | texto o null |
| `hca_partida` | texto o null |
| `hca_tipo_entidad` | entero o null |
| `hca_entidad` | texto o null |
| `hca_deposito` | entero o null |
| `hca_fecha_vencimiento` | fecha y hora (ISO 8601) o null |
| `hcv_codigo_vendedor` | texto o null |
| `nombre_vendedor` | texto o null |
| `hcv_condicion_compra` | texto o null |
| `coc_descripcion` | texto o null |
| `hcu_fecha_vencimiento` | fecha y hora (ISO 8601) o null |
| `ent_zona` | texto o null |
| `hcv_campo` | entero o null |
| `cam_descripcion` | texto o null |
| `x_campo` | texto o null |
| `x_campo_descripcion` | texto o null |
| `hcv_especie` | texto o null |
| `hcv_cosecha` | texto o null |
| `x_deposito` | texto o null |
| `x_deposito_descripcion` | texto o null |
| `hcv_moneda_original` | texto o null |
| `unidades_origen` | número o null |
| `hcv_tipo_entidad_transportista` | entero o null |
| `hcv_transportista` | texto o null |
| `hcv_nombre_transportista` | texto o null |
| `hcv_tipo_entidad_emp_transport` | entero o null |
| `hcv_emp_transporte` | texto o null |
| `hcv_nombre_emp_transporte` | texto o null |
| `hcv_domicilio_emp_transporte` | texto o null |
| `hcv_codigo_postal_emp_transpor` | entero o null |
| `hcv_sufijo_postal_emp_transpor` | texto o null |
| `hcv_cuit_emp_transporte` | texto o null |
| `unidades_pendientes` | número o null |
| `comp_ambos` | texto o null |
| `art_principio_activo` | texto o null |
| `condicion_compra_origen` | texto o null |
| `dsc_condicion_compra_origen` | texto o null |
| `fecha_vencimiento_origen` | fecha y hora (ISO 8601) o null |
| `hcv_bloqueado_remitir` | texto o null |
| `hcv_control_crediticio` | texto o null |
| `hca_tarifa_flete` | número o null |
| `hca_tarifa_descarga` | número o null |
| `hca_tarifa_servicio` | número o null |
| `root_compra_venta` | texto o null |
| `root_codigo_comp_cv` | texto o null |
| `root_sucursal` | texto o null |
| `root_numero` | texto o null |
| `root_fecha` | texto o null |
| `hcv_patente_camion` | texto o null |
| `hcv_patente_acoplado` | texto o null |
| `hcv_liquida_viaje` | texto o null |
| `hcv_no_calcula_flete` | texto o null |
| `hcv_segun_flete_articulos` | texto o null |
| `hcv_numero_documento_fiscal` | texto o null |
| `desc_condicion_flete` | texto o null |
| `hcv_sucursal_emisora` | texto o null |
| `cuit_transportista` | texto o null |
| `descipcion_rubro` | texto o null |
| `descipcion_subrubro` | texto o null |
| `hca_precio_interno` | número o null |
| `hcv_cod_entidad_cta_y_orden` | texto o null |
| `proveedor_cyo` | texto o null |
| `tc` | número o null |
| `remitos_sf` | texto o null |
| `nombre_productor_partida` | texto o null |
| `art_categoria_toxicologica` | texto o null |
| `presentacion_vta` | texto o null |
| `dsc_presentacion_vta` | texto o null |
| `hca_lista_precio` | entero o null |
| `hcv_circuito_cv` | texto o null |
| `hcv_cv_hcv_generado` | texto o null |
| `hcv_cod_hcv_generado` | texto o null |
| `hcv_deposito_transferencia` | texto o null |
| `root_nro_comp_ext` | texto o null |
| `art_unidad_medida` | texto o null |
| `umd_descripcion` | texto o null |
| `hcc_centro_costo` | texto o null |
| `hcc_importe` | número o null |
| `hcc_unidades` | número o null |
| `hcv_tipo_operacion` | texto o null |
| `hca_cuenta_contable` | texto o null |
| `hcv_ejercicio` | texto o null |
| `hca_ejercicio` | texto o null |
| `hca_observacion_articulo` | texto o null |

---

## Maestro de empresas de transporte — `/v1/empresas-transporte`

Vista `IA_EMPRESA_TRANSPORTE`. Maestro de empresas de transporte.

**Notas**

- CODIGO es texto (solo dígitos, sin relleno) y único: 23407 filas.
- ACTIVO: "Si" o "No".
- ZONA es un código corto, sin ceros a la izquierda ni relleno (p. ej. "1" = Carlos
  Casares); el nombre viene en ZONA_DESCRIPCION.
- CUIT puede ser un dato personal (CUIT de persona física).

### `GET /v1/empresas-transporte` — listado paginado

| Parámetro | Tipo | Valores / límites | Descripción |
|---|---|---|---|
| `cuit` | texto | 1 a 14 caracteres | Igualdad exacta |
| `comercial_codigo` | texto | 1 a 20 caracteres | Igualdad exacta |
| `zona` | texto | 1 a 5 caracteres | Igualdad exacta |
| `categoria` | entero | ≥ 0 | Igualdad exacta |
| `activo` | texto | 1 a 2 caracteres | Si o No |
| `sort` | texto | `codigo` (default), `nombre`, `zona`, `categoria` | Columna de orden |
| `order` | texto | `asc` (default), `desc` | Dirección del orden |
| `page` | entero | ≥ 1, ≤ 100000, default `1` | Número de página (desde 1) |
| `limit` | entero | ≥ 1, ≤ 100, default `20` | Registros por página (1 a 100) |

### `GET /v1/empresas-transporte/{codigo}` — detalle

`codigo`: texto, 1 a 20 caracteres, solo letras y números. Devuelve **un objeto** (una fila); `404` si no existe.

### Campos de cada fila

| Campo | Tipo |
|---|---|
| `codigo` | texto |
| `nombre` | texto o null |
| `cuit` | texto o null |
| `comercial_codigo` | texto o null |
| `comercial_nombre` | texto o null |
| `zona` | texto o null |
| `zona_descripcion` | texto o null |
| `categoria` | entero o null |
| `categoria_nombre` | texto o null |
| `activo` | texto o null |

---

## Regímenes de impuestos (retenciones y percepciones) — `/v1/impuestos-regimenes`

Vista `IA_IMPUESTOS_REGIMENES`. Regímenes de impuestos (retenciones y percepciones).

**Notas**

- RGI_CODIGO_REGIMEN es único: 263 filas.
- Los valores llevan acento: RGI_HABILITADO "Sí" / "No", RGI_TIPO_OPERACION
  "Retención" / "Percepción".

### `GET /v1/impuestos-regimenes` — listado paginado

| Parámetro | Tipo | Valores / límites | Descripción |
|---|---|---|---|
| `rgi_codigo_impuesto` | entero | ≥ 0 | Igualdad exacta |
| `rgi_tipo_operacion` | texto | 1 a 20 caracteres | Retención o Percepción |
| `rgi_provincia` | texto | 1 a 3 caracteres | Igualdad exacta |
| `rgi_habilitado` | texto | 1 a 2 caracteres | Sí (con acento) o No |
| `sort` | texto | `rgi_codigo_regimen` (default), `rgi_descripcion`, `rgi_codigo_impuesto` | Columna de orden |
| `order` | texto | `asc` (default), `desc` | Dirección del orden |
| `page` | entero | ≥ 1, ≤ 100000, default `1` | Número de página (desde 1) |
| `limit` | entero | ≥ 1, ≤ 100, default `20` | Registros por página (1 a 100) |

### `GET /v1/impuestos-regimenes/{rgi_codigo_regimen}` — detalle

`rgi_codigo_regimen`: entero, ≥ 1, ≤ 99999. Devuelve **un objeto** (una fila); `404` si no existe.

### Campos de cada fila

| Campo | Tipo |
|---|---|
| `rgi_codigo_regimen` | entero |
| `rgi_descripcion` | texto o null |
| `rgi_descripcion_reducida` | texto o null |
| `rgi_codigo_impuesto` | entero o null |
| `rgi_tipo_operacion` | texto o null |
| `rgi_provincia` | texto o null |
| `rgi_codigo_importe_iva` | entero o null |
| `rgi_habilitado` | texto o null |
| `rgi_calcula_siempre` | texto o null |
| `rgi_talonario` | entero o null |
| `rgi_regimen_afip` | entero o null |
| `rgi_calcula_segun_articulo` | texto o null |
| `rgi_base_para_calculo` | texto o null |
| `rgi_impuesto_interno` | texto o null |
| `rgi_fecha_a_usar` | texto o null |
| `rgi_numero_agente_retencion` | texto o null |
| `rgi_pide_periodos` | texto o null |
| `rgi_calculo_por_comprobante` | texto o null |
| `rgi_permite_negativos` | texto o null |
| `rgi_retiene_sobre_total` | texto o null |
| `rgi_calculo_no_proporcional` | texto o null |
| `rgi_ret_ent_cta_y_orden` | texto o null |

---

## Plantas — `/v1/plantas`

Vista `IA_PLANTAS`. Plantas.

**Notas**

- PLA_PLANTA es único: 68 filas.
- PLA_INACTIVO: "Sí" (con acento) o "No".
- Incluye domicilio, teléfonos y email de cada planta.

### `GET /v1/plantas` — listado paginado

| Parámetro | Tipo | Valores / límites | Descripción |
|---|---|---|---|
| `pla_inactivo` | texto | 1 a 2 caracteres | Sí (con acento) o No |
| `pla_codigo_postal` | entero | ≥ 0 | Igualdad exacta |
| `sort` | texto | `pla_planta` (default), `pla_descripcion`, `pla_codigo_postal` | Columna de orden |
| `order` | texto | `asc` (default), `desc` | Dirección del orden |
| `page` | entero | ≥ 1, ≤ 100000, default `1` | Número de página (desde 1) |
| `limit` | entero | ≥ 1, ≤ 100, default `20` | Registros por página (1 a 100) |

### `GET /v1/plantas/{pla_planta}` — detalle

`pla_planta`: entero, ≥ 1, ≤ 99999. Devuelve **un objeto** (una fila); `404` si no existe.

### Campos de cada fila

| Campo | Tipo |
|---|---|
| `pla_planta` | entero |
| `pla_descripcion` | texto o null |
| `pla_dom_calle` | texto o null |
| `pla_dom_numero` | texto o null |
| `pla_dom_piso` | texto o null |
| `pla_dom_depto` | texto o null |
| `pla_codigo_postal` | entero o null |
| `pla_sufijo_postal` | texto o null |
| `pla_telefonos` | texto o null |
| `pla_fax` | texto o null |
| `pla_e_mail` | texto o null |
| `pla_delegacion_sagpya` | texto o null |
| `pla_capacidad` | entero o null |
| `pla_talonario_1116a` | entero o null |
| `pla_talonario_1116b` | entero o null |
| `pla_talonario_1116c` | entero o null |
| `pla_talonario_int_1116a` | entero o null |
| `pla_talonario_int_1116b` | entero o null |
| `pla_talonario_int_1116c` | entero o null |
| `pla_planta_c14` | entero o null |
| `pla_numero_oncca` | entero o null |
| `pla_planta_agrupacion` | entero o null |
| `pla_sucursal_opera` | texto o null |
| `pla_talonario_1116rt` | entero o null |
| `pla_talonario_int_1116rt` | entero o null |
| `pla_talonario_cartas_porte` | entero o null |
| `pla_talonario_1116a_pp` | entero o null |
| `pla_talonario_int_1116a_pp` | entero o null |
| `pla_talonario_1116bc_pp` | entero o null |
| `pla_talonario_int_1116bc_pp` | entero o null |
| `pla_lugar_descarga` | texto o null |
| `pla_puerto` | texto o null |
| `pla_entregador` | texto o null |
| `pla_destinatario` | texto o null |
| `pla_destino` | texto o null |
| `pla_punto_ingreso` | entero o null |
| `pla_inactivo` | texto o null |
| `pla_municipio` | texto o null |
| `pla_especie_exclusiva` | texto o null |
| `pla_diferencial_flete` | número o null |
| `pla_destino_control_flete` | texto o null |
| `pla_planta_directo` | texto o null |
| `pla_terceros` | texto o null |

---

## Maestro de productores — `/v1/productores`

Vista `IA_PRODUCTORES`. Maestro de productores.

**Notas**

- CODIGO es texto (solo dígitos, sin relleno) y único: 16927 filas. En IA_CAMPOS el
  código del productor viene con relleno; la API lo devuelve recortado, así que coinciden.
- ACTIVO: "Si" o "No".
- ZONA es un código corto, sin ceros a la izquierda ni relleno (p. ej. "1" = Carlos
  Casares); el nombre viene en ZONA_DESCRIPCION.
- Datos personales: NOMBRE y CUIT.

### `GET /v1/productores` — listado paginado

| Parámetro | Tipo | Valores / límites | Descripción |
|---|---|---|---|
| `cuit` | texto | 1 a 14 caracteres | Igualdad exacta |
| `comercial_codigo` | texto | 1 a 20 caracteres | Igualdad exacta |
| `zona` | texto | 1 a 5 caracteres | Igualdad exacta |
| `categoria` | entero | ≥ 0 | Igualdad exacta |
| `activo` | texto | 1 a 2 caracteres | Si o No |
| `sort` | texto | `codigo` (default), `nombre`, `zona`, `categoria` | Columna de orden |
| `order` | texto | `asc` (default), `desc` | Dirección del orden |
| `page` | entero | ≥ 1, ≤ 100000, default `1` | Número de página (desde 1) |
| `limit` | entero | ≥ 1, ≤ 100, default `20` | Registros por página (1 a 100) |

### `GET /v1/productores/{codigo}` — detalle

`codigo`: texto, 1 a 20 caracteres, solo letras y números. Devuelve **un objeto** (una fila); `404` si no existe.

### Campos de cada fila

| Campo | Tipo |
|---|---|
| `codigo` | texto |
| `nombre` | texto o null |
| `cuit` | texto o null |
| `comercial_codigo` | texto o null |
| `comercial_nombre` | texto o null |
| `zona` | texto o null |
| `zona_descripcion` | texto o null |
| `categoria` | entero o null |
| `categoria_nombre` | texto o null |
| `activo` | texto o null |

---

## Padrón SISA de AFIP (Sistema de Información Simplificado Agrícola): estado de cada CUIT en el padrón y su categoría (productor, corredor, acopiador) — `/v1/padron-sisa`

Vista `IA_PADRON_SISA`. Padrón SISA de AFIP (Sistema de Información Simplificado Agrícola): estado de cada CUIT en el padrón y su categoría (productor, corredor, acopiador).

**Notas**

- ATENCIÓN: es una foto del padrón generada el 05/10/2023 (FECHA_GENERACION); no está
  actualizada. Confirmar con quien mantiene la vista si se va a refrescar.
- Clave única (CUIT, CODIGO_ENTIDAD, CODIGO_CATEGORIA): 16720 filas, 14910 CUIT. Un mismo
  CUIT puede figurar como productor y como corredor y con varios códigos de entidad (hasta
  556 filas para un CUIT), por eso el detalle por CUIT devuelve una lista.
- CUIT es numérico, sin guiones (30715648225); en /v1/productores y /v1/choferes es texto
  con guiones ("30-71564822-5").
- CODIGO_ENTIDAD es el código del productor: viene con espacios de relleno ("  49653"),
  los filtros comparan con TRIM y la respuesta lo devuelve recortado; coincide con
  CODIGO de /v1/productores en 16391 de 16720 filas.
- CODIGO_CATEGORIA / CATEGORIA: 1 PRODUCTOR, 2 CORREDOR, 6 ACOPIADOR.
- ESTADO_CUIT: 0 (16717 filas) o 1 (3); SITUACION_CATEGORIA: "NI" (16717) o "AL" (3).
  Significado según el padrón de AFIP, a confirmar.
- OBSERVACIONES y CONSUMO_PROPIO estaban vacías; TIPO_ENTIDAD siempre 3.
- No se publica CBU (cuenta bancaria): dato financiero sensible. Si algún sistema lo
  necesita, agregarlo a SPEC.columns y al modelo.
- Columnas de la vista que NO se publican (--exclude):
    CBU VARCHAR2(27)

### `GET /v1/padron-sisa` — listado paginado

| Parámetro | Tipo | Valores / límites | Descripción |
|---|---|---|---|
| `cuit` | entero | ≥ 0 | CUIT numérico, sin guiones |
| `codigo_entidad` | texto | 1 a 20 caracteres | Código del productor (como en /v1/productores) |
| `codigo_categoria` | entero | ≥ 0 | 1 productor, 2 corredor, 6 acopiador |
| `situacion_categoria` | texto | 1 a 2 caracteres | NI o AL |
| `estado_cuit` | entero | ≥ 0 | 0 o 1 |
| `sort` | texto | `cuit` (default), `razon_social`, `codigo_entidad`, `codigo_categoria` | Columna de orden |
| `order` | texto | `asc` (default), `desc` | Dirección del orden |
| `page` | entero | ≥ 1, ≤ 100000, default `1` | Número de página (desde 1) |
| `limit` | entero | ≥ 1, ≤ 100, default `20` | Registros por página (1 a 100) |

### `GET /v1/padron-sisa/{cuit}` — detalle

`cuit`: entero, ≥ 1, ≤ 999999999999. Devuelve una **lista** con todas las filas de ese valor; `404` si no existe.

### Campos de cada fila

| Campo | Tipo |
|---|---|
| `cuit` | entero |
| `razon_social` | texto o null |
| `estado_cuit` | entero o null |
| `fecha_vigencia_estado` | fecha y hora (ISO 8601) o null |
| `fecha_notif_dfe_estado` | fecha y hora (ISO 8601) o null |
| `fecha_actualizacion_cbu` | fecha y hora (ISO 8601) o null |
| `codigo_categoria` | entero o null |
| `categoria` | texto o null |
| `situacion_categoria` | texto o null |
| `fecha_vigencia_categoria` | fecha y hora (ISO 8601) o null |
| `fecha_notif_dfe_categoria` | fecha y hora (ISO 8601) o null |
| `observaciones` | texto o null |
| `fecha_generacion` | fecha y hora (ISO 8601) o null |
| `fecha_control` | fecha y hora (ISO 8601) o null |
| `fecha_cambio` | fecha y hora (ISO 8601) o null |
| `tipo_entidad` | entero o null |
| `codigo_entidad` | texto o null |
| `consumo_propio` | texto o null |

---

## Monitoreo de cupos por contrato de venta: kilos y toneladas pactados, asignados, enviados sin descargar y descargados, y cantidad de cupos, por contrato — `/v1/monitoreo-cupos-contratos`

Vista `VW_MONITOREO_CUPOS_CONTRATOS`. Monitoreo de cupos por contrato de venta: kilos y toneladas pactados, asignados, enviados sin descargar y descargados, y cantidad de cupos, por contrato.

**Notas**

- Una fila por contrato de venta (CNT_TIPO_CONTRATO = "V") confirmado, no cumplido, no
  cerrado y con fecha de entrega hasta de los últimos 180 días o futura (filtro de la vista).
- CNT_NUMERO es la clave: texto de solo dígitos con espacios de relleno ("   6364"). El
  detalle acepta el número sin relleno: /v1/monitoreo-cupos-contratos/6364.
  PK_COMPROBANTE = CNT_TIPO_CONTRATO || CNT_NUMERO ("V   6364").
- CNT_COMPRADOR (código del comprador) viene con relleno: filtros con TRIM. COMPRADOR,
  DESTINO, PRODUCTOR_CORREDOR y LOCALIDAD_ORIGEN traen "código-nombre" ("8008-Molinos...").
- ESPECIE es el código corto de 4 letras (MAIZ, SOJA, GIRA, TRIG...); COSECHA, 4 dígitos
  (2526 = 2025/26); TRANSPORTE: "Ambos", "Camión" o "Barco".
- ATENCIÓN: vista lenta. Con 110 contratos cada consulta tarda 3,5 a 5 s y cada request
  hace dos (conteo y página): puede superar DB_CALL_TIMEOUT_MS (5 s). Usar filtros y
  timeouts holgados en el cliente; conviene optimizar la vista o subir el timeout.
- 27 columnas son VARCHAR2(0) (siempre nulas) y otras estaban vacías; se publican igual
  para respetar la definición de la vista.
- En la base de prueba SYSADMIN tenía 1 fila (la copia de SYSADMIN_PRUEBA, 110).

### `GET /v1/monitoreo-cupos-contratos` — listado paginado

| Parámetro | Tipo | Valores / límites | Descripción |
|---|---|---|---|
| `especie` | texto | 1 a 4 caracteres | Código de 4 letras: MAIZ, SOJA, GIRA, TRIG... |
| `cosecha` | texto | 1 a 4 caracteres | 4 dígitos, p. ej. 2526 |
| `pde_codigo` | texto | 1 a 5 caracteres | Código del destino (p. ej. 253 Ingeniero White) |
| `cnt_comprador` | texto | 1 a 10 caracteres | Código del comprador, sin relleno |
| `transporte` | texto | 1 a 15 caracteres | Ambos, Camión o Barco |
| `sort` | texto | `cnt_numero` (default), `especie`, `cosecha`, `comprador`, `destino`, `cnv_fecha_entrega_hasta`, `kg_pendiente_entregar` | Columna de orden |
| `order` | texto | `asc` (default), `desc` | Dirección del orden |
| `page` | entero | ≥ 1, ≤ 100000, default `1` | Número de página (desde 1) |
| `limit` | entero | ≥ 1, ≤ 100, default `20` | Registros por página (1 a 100) |

### `GET /v1/monitoreo-cupos-contratos/{cnt_numero}` — detalle

`cnt_numero`: texto, 1 a 15 caracteres, solo letras y números. Devuelve **un objeto** (una fila); `404` si no existe.

### Campos de cada fila

| Campo | Tipo |
|---|---|
| `pk_comprobante` | texto o null |
| `productor_corredor` | texto o null |
| `comprador` | texto o null |
| `destino` | texto o null |
| `localidad_origen` | texto o null |
| `kilos_cupeables` | número o null |
| `tn_cupeables` | número o null |
| `especie` | texto o null |
| `transporte` | texto o null |
| `cnt_tipo_contrato` | texto o null |
| `cnt_numero` | texto |
| `pde_codigo` | texto o null |
| `cosecha` | texto o null |
| `kg_pendiente_entregar` | número o null |
| `kg_asignados` | número o null |
| `tn_asignados` | número o null |
| `kg_aplicados` | número o null |
| `cantidad_cupos_asignados` | número o null |
| `cantidad_cupos_aplicados` | número o null |
| `cantidad_cupos_pactados` | número o null |
| `cantidad_cup_env_sin_descargar` | número o null |
| `cantidad_cupos_descargado_neto` | número o null |
| `kilos_pactados` | número o null |
| `tn_pactados` | número o null |
| `kilos_enviados_sin_descargar` | número o null |
| `tn_enviados_sin_descargar` | número o null |
| `kilos_descargados_neto` | número o null |
| `tn_descargados_neto` | número o null |
| `especie_cosecha` | texto o null |
| `seccion` | texto o null |
| `confirmacion_comp` | texto o null |
| `comprobante_cp` | texto o null |
| `enviado_sin_desc_contrato` | texto o null |
| `descargado_neto_contrato` | texto o null |
| `aplicados_confirmacion` | texto o null |
| `aplicados_confirmacion_total` | texto o null |
| `enviado_sin_desc_contrato_prop` | texto o null |
| `descargado_neto_contrato_prop` | texto o null |
| `kilos_asignados_2` | texto o null |
| `kilos_aplicados_2` | texto o null |
| `cnv_fecha_entrega_desde` | fecha y hora (ISO 8601) o null |
| `cnv_fecha_entrega_hasta` | fecha y hora (ISO 8601) o null |
| `cnv_campo` | texto o null |
| `cam_descripcion` | texto o null |
| `cantidad_cupos_pendientes` | número o null |
| `cantidad_cupos_sin_asignar` | número o null |
| `cup_fecha_entrega` | texto o null |
| `cantidad_cupos_x_entrega` | texto o null |
| `kilos_cupos_x_entrega` | texto o null |
| `cnt_destinatario` | texto o null |
| `cnt_comprador` | texto o null |
| `cup_comprador_reporte_cp` | texto o null |
| `nombre_comprador_reporte_cp` | texto o null |
| `cup_corredor_reporte_cp` | texto o null |
| `nombre_corredor_reporte_cp` | texto o null |
| `cup_destinatario` | texto o null |
| `nombre_destinatario` | texto o null |
| `cup_lugar_descarga` | texto o null |
| `nombre_lugares_descarga` | texto o null |
| `toc_descripcion` | texto o null |
| `cnt_contrato_comprador` | texto o null |
| `cnt_contrato_corredor` | texto o null |
| `contrato_vigente` | texto o null |
| `condicion_contrato` | texto o null |

---

## Stock físico de fertilizantes (sin foliares) por artículo y depósito propio — `/v1/fertilizantes-stock`

Consulta propia de la API. Stock físico de fertilizantes (sin foliares) por artículo y depósito propio.

**Notas**

- Definida el 19/11/2026 para la app Monitoreo de Fertilizantes. Desde el 11/12/2026 es una
consulta fija de la API: no hace falta crear nada en la base. Es el SELECT de
sql/IA_FERTI_STOCK.sql del repo thsa-monitoreo-fertilizantes, sobre VW_FERTI_STOCK (la vista
del Power BI "Monitoreo de Fertilizantes"), que no se toca.
- El usuario de la base tiene que leer VW_FERTI_STOCK, ARTICULOS y SUBRUBROS_ARTICULOS de
  SYSADMIN: no alcanza con un GRANT sobre vistas IA_*.
- Medida el 11/12/2026 en la base productiva: 79 filas y 2.000.251 kg, en unos 3 s. El 19/11
  daba lo mismo que VW_FERTI_STOCK con el filtro de foliares del Power BI.
- Una fila por artículo y depósito (suma las partidas, que hoy vienen vacías). Clave
  (ARTICULO_CODIGO, DEPOSITO_CODIGO). Sin detalle: se consulta el listado entero o con filtros.
- SUBRUBRO con el formato "10 - FERTILIZANTES BASICOS", igual que los otros dos endpoints de
  fertilizantes (VW_FERTI_STOCK trae el nombre sin el código).
- STOCK_TN = STOCK_KG / 1000; UNIDAD es "Kilos" en todos los artículos del rubro.
- Los tipos se tomaron de las tablas de origen; no se pueden leer con --from-db.

### `GET /v1/fertilizantes-stock` — listado paginado

| Parámetro | Tipo | Valores / límites | Descripción |
|---|---|---|---|
| `articulo_codigo` | texto | 1 a 20 caracteres | Igualdad exacta |
| `deposito_codigo` | entero | ≥ 0 | Igualdad exacta |
| `sort` | texto | `articulo_codigo` (default), `articulo`, `deposito`, `stock_kg` | Columna de orden |
| `order` | texto | `asc` (default), `desc` | Dirección del orden |
| `page` | entero | ≥ 1, ≤ 100000, default `1` | Número de página (desde 1) |
| `limit` | entero | ≥ 1, ≤ 100, default `20` | Registros por página (1 a 100) |

### Campos de cada fila

| Campo | Tipo |
|---|---|
| `articulo_codigo` | texto |
| `articulo` | texto o null |
| `subrubro` | texto o null |
| `deposito_codigo` | entero o null |
| `deposito` | texto o null |
| `stock_kg` | número o null |
| `stock_tn` | número o null |
| `unidad` | texto o null |

---

## Compras de fertilizantes (sin foliares) pendientes de recibir, una fila por renglón — `/v1/fertilizantes-pendiente-recibir`

Consulta propia de la API. Compras de fertilizantes (sin foliares) pendientes de recibir, una fila por renglón.

**Notas**

- Definida el 19/11/2026 para la app Monitoreo de Fertilizantes. Desde el 11/12/2026 es una
consulta fija de la API: no hace falta crear nada en la base. Es el SELECT de
sql/IA_FERTI_PEND_RECIBIR.sql del repo thsa-monitoreo-fertilizantes, con la misma lógica que
VW_FERTI_PEND_RECIBIR (la del Power BI), que no se toca.
- El usuario de la base tiene que leer las tablas de SYSADMIN que nombra la consulta
  (comprobantes, artículos, entidades, estados): no alcanza con un GRANT sobre vistas IA_*.
- Por qué no se publica VW_FERTI_PEND_RECIBIR directo: tarda 15 a 18 s por consulta (calcula el
  saldo de todas las compras y recién al final filtra fertilizantes) y su columna de depósito se
  llama "dd_dep_descripcion" (minúsculas), que la API no acepta. Esta consulta filtra el rubro
  dentro del cálculo: unos 2 s.
- Validada contra la base productiva el 19/11/2026: igual que VW_FERTI_PEND_RECIBIR con el
  filtro de foliares del Power BI. El 11/12/2026: 176 renglones, 9.079.394 kg pendientes y
  US$ 5.395.270,85.
- CANTIDAD es la cantidad original del renglón; PENDIENTE_KG, lo que falta recibir. IMPORTE_
  PENDIENTE = PENDIENTE_KG x PRECIO_UNITARIO (0 si la moneda es pesos, como la vista original).
- Clave (COMPROBANTE, COMPROBANTE_TIPO, FECHA, RENGLON, PROVEEDOR_CODIGO): cada proveedor numera
  sus comprobantes, así que el número solo se repite entre proveedores. 187 de 187 únicas.
- DEPOSITO es el depósito del proveedor donde está la mercadería ("Bunge (Norte)").
- Sin CUIT ni patentes. Los tipos se tomaron de las tablas de origen; no se pueden leer con
  --from-db.

### `GET /v1/fertilizantes-pendiente-recibir` — listado paginado

| Parámetro | Tipo | Valores / límites | Descripción |
|---|---|---|---|
| `proveedor_codigo` | texto | 1 a 60 caracteres | Igualdad exacta |
| `articulo_codigo` | texto | 1 a 20 caracteres | Igualdad exacta |
| `deposito_codigo` | entero | ≥ 0 | Igualdad exacta |
| `comprobante_tipo` | texto | 1 a 6 caracteres | Igualdad exacta |
| `sort` | texto | `comprobante` (default), `fecha`, `proveedor`, `pendiente_kg` | Columna de orden |
| `order` | texto | `asc` (default), `desc` | Dirección del orden |
| `page` | entero | ≥ 1, ≤ 100000, default `1` | Número de página (desde 1) |
| `limit` | entero | ≥ 1, ≤ 100, default `20` | Registros por página (1 a 100) |
| `fecha_desde` | fecha `AAAA-MM-DD` |  | Fecha mínima (inclusive) |
| `fecha_hasta` | fecha `AAAA-MM-DD` |  | Fecha máxima (inclusive) |

### Campos de cada fila

| Campo | Tipo |
|---|---|
| `comprobante_tipo` | texto o null |
| `comprobante` | texto |
| `fecha` | fecha y hora (ISO 8601) o null |
| `renglon` | entero o null |
| `proveedor_codigo` | texto o null |
| `proveedor` | texto o null |
| `articulo_codigo` | texto o null |
| `articulo` | texto o null |
| `subrubro` | texto o null |
| `deposito_codigo` | entero o null |
| `deposito` | texto o null |
| `cantidad` | número o null |
| `pendiente_kg` | número o null |
| `pendiente_tn` | número o null |
| `precio_unitario` | número o null |
| `importe_pendiente` | número o null |
| `moneda` | texto o null |
| `condicion_compra` | texto o null |
| `fecha_vencimiento_pago` | fecha y hora (ISO 8601) o null |
| `localidad_entrega` | texto o null |
| `comentarios` | texto o null |

---

## Solicitudes de despacho (SD y SDD) de fertilizantes con saldo pendiente de Orden de Despacho, una fila por renglón — `/v1/fertilizantes-sd-pendientes`

Consulta propia de la API. Solicitudes de despacho (SD y SDD) de fertilizantes con saldo pendiente de Orden de Despacho, una fila por renglón.

**Notas**

- Definida el 19/11/2026 para la app Monitoreo de Fertilizantes (hoja "SD por cliente"). Desde
el 11/12/2026 es una consulta fija de la API: no hace falta crear nada en la base. Es el SELECT
de sql/IA_FERTI_SD_PENDIENTES.sql del repo thsa-monitoreo-fertilizantes, la misma consulta que
usa el Power BI "Monitoreo de Fertilizantes" (sin el CUIT).
- El usuario de la base tiene que leer HISTORICO_COMP_CV_ARTICULOS, HISTORICO_COMP_CV,
  HIST_COMP_CV_ART_ESTADOS_VW, ARTICULOS, SUBRUBROS_ARTICULOS, DEPOSITOS y ENTIDADES de
  SYSADMIN: no alcanza con un GRANT sobre vistas IA_*.
- Medida el 11/12/2026 en la base productiva: 54 renglones, 48 SD, 32 clientes y 1.204,27 t,
  en unos 2 s.
- Circuito del ERP: FAC / FACTER / PED -> SD o SDD -> OD. Saldo = cantidad de la SD menos lo
  que le aplicaron las OD, con la misma lógica de estados que VW_FERTI_PEND_RECIBIR.
- Filtros de la consulta: rubro 2 sin foliares (subrubro 24), SD desde el 01/01/2021 y saldo
  de al menos 1 kg.
- Sin endpoint de detalle: una SD se consulta filtrando cliente_codigo o se recorre el
  listado entero (son decenas de filas: con limit=100 alcanza una o dos páginas).
- Clave de la fila: SD_NUMERO (sucursal-número, "0001-00019390"), SD_TIPO, SD_FECHA y
  SD_RENGLON. Los códigos ya vienen sin espacios de relleno (la consulta hace TRIM).
- No publica CUIT ni otros datos personales del cliente: sólo código y nombre de la cuenta.
- PENDIENTE_TN = PENDIENTE_KG / 1000 (todos los artículos del rubro van en kilos).
- Agrega todo el circuito SD -> OD en cada consulta, y cada request hace dos (conteo y
  página): unos 4 s en total, contra el corte de DB_CALL_TIMEOUT_MS a los 15 s.
- Los tipos de la estructura de abajo se cargaron a mano; no se pueden leer con --from-db.

### `GET /v1/fertilizantes-sd-pendientes` — listado paginado

| Parámetro | Tipo | Valores / límites | Descripción |
|---|---|---|---|
| `cliente_codigo` | texto | 1 a 60 caracteres | Igualdad exacta |
| `articulo_codigo` | texto | 1 a 20 caracteres | Igualdad exacta |
| `deposito_codigo` | entero | ≥ 0 | Igualdad exacta |
| `sd_tipo` | texto | 1 a 6 caracteres | Igualdad exacta |
| `sort` | texto | `sd_numero` (default), `sd_fecha`, `cliente`, `pendiente_tn` | Columna de orden |
| `order` | texto | `asc` (default), `desc` | Dirección del orden |
| `page` | entero | ≥ 1, ≤ 100000, default `1` | Número de página (desde 1) |
| `limit` | entero | ≥ 1, ≤ 100, default `20` | Registros por página (1 a 100) |
| `fecha_desde` | fecha `AAAA-MM-DD` |  | Fecha mínima (inclusive) |
| `fecha_hasta` | fecha `AAAA-MM-DD` |  | Fecha máxima (inclusive) |

### Campos de cada fila

| Campo | Tipo |
|---|---|
| `cliente_codigo` | texto o null |
| `cliente` | texto o null |
| `sd_tipo` | texto o null |
| `sd_numero` | texto |
| `sd_fecha` | fecha y hora (ISO 8601) o null |
| `sd_renglon` | entero o null |
| `articulo_codigo` | texto o null |
| `articulo` | texto o null |
| `subrubro` | texto o null |
| `cantidad_sd` | número o null |
| `pendiente_kg` | número o null |
| `pendiente_tn` | número o null |
| `deposito_codigo` | entero o null |
| `deposito` | texto o null |
| `origen` | texto o null |
| `origen_fecha` | fecha y hora (ISO 8601) o null |
| `vendedor` | texto o null |
| `comentarios` | texto o null |
