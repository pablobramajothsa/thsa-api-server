---
name: thsa-api-server
description: >-
  API REST interna de Tomás Hnos. (THSA) con datos del ERP Oracle: campos, productores,
  choferes, empresas de transporte, plantas, distancias campo-planta, tarifas CATAC, compras
  pendientes de facturar y regímenes de impuestos. Explica cómo conectarse (login con
  usuario y contraseña, token JWT), todos los endpoints con sus filtros, orden, paginación y
  campos de respuesta, y trae un cliente listo para copiar. Usala SIEMPRE que haya que leer,
  consultar, integrar, sincronizar o mostrar cualquiera de esos datos desde otro sistema,
  app, script, dashboard o planilla de TH (por ejemplo thsa-gestion-de-cargas,
  Calculadora-Comercial, thsa-stock-insumos, thsa-nucleo-productor), o escribir código cliente
  en Python, JavaScript/TypeScript, PowerShell o curl, aunque el usuario no diga "la API" y
  hable de "traer los choferes", "la tarifa CATAC", "los kilómetros a planta" o "el maestro
  de productores".
---

<!-- Generado por scripts/generar_skill.py desde el código de thsa-api-server. No editar a mano: editar skill_fuente/ o app/routers/ y regenerar. -->

# THSA API Server: datos del ERP de Tomás Hnos.

API REST **de solo lectura** que publica vistas de Oracle (`SYSADMIN.IA_*`). Todo es `GET`
salvo el login. Esta skill se genera desde el código de la API (`thsa-api-server`): lo que
dice acá es lo que la API acepta hoy.

Recursos publicados: 18 · versión de la API 1.0.0.

## Entornos

| Entorno | URL base | Notas |
|---|---|---|
| Testing | `http://192.168.16.39:8002` | Servidor `TH-SRV-PPRD`, red interna. HTTP sin cifrar. |
| Local (desarrollo de la API) | `http://127.0.0.1:8000` | Solo en la PC donde corre `run_local.bat`. |
| Producción | — | Pendiente (irá detrás de IIS con HTTPS). |

Con la API en marcha, la documentación interactiva está en `<URL base>/docs` y el esquema
completo en `<URL base>/openapi.json` (no en producción). Si algo de esta skill no coincide
con lo que responde el servidor, el servidor manda: puede tener una versión más nueva.

## Credenciales

Los usuarios de la API los crea el administrador de la API (`scripts/manage_users.py`).
Pedile al usuario un usuario/contraseña de la API; no inventes ni reutilices claves de
Oracle. En el código cliente leelas de variables de entorno (nunca escritas en el código ni
en el repositorio):

```
THSA_API_URL=http://192.168.16.39:8002
THSA_API_USER=<usuario de la API>
THSA_API_PASSWORD=<contraseña>
```

## Conectarse

1. **Login**: `POST /v1/auth/token` con cuerpo `application/x-www-form-urlencoded`
   (`username=...&password=...`; no es JSON). Respuesta:
   `{"access_token": "...", "token_type": "bearer", "expires_in": 1800}`.
2. **Requests**: header `Authorization: Bearer <access_token>` en cada `GET /v1/...`.
3. **Vencimiento**: el token dura `expires_in` segundos (30 min). Ante un `401`, pedir
   otro token y reintentar una vez. Reusar el token mientras sirva: el login tiene un
   límite propio (10 por minuto por IP).

El cliente `scripts/thsa_api.py` de esta skill (solo librería estándar de Python) hace todo
esto: login, renovación del token, reintentos ante `429` y recorrido de todas las páginas.
Copialo al proyecto que lo necesite. Ejemplos en otros lenguajes:
`references/ejemplos.md`.

## Listados, filtros y orden

Todos los listados (`GET /v1/<recurso>`) responden igual:

```json
{"page": 1, "limit": 20, "total": 4334, "data": [ {...}, {...} ]}
```

- `page` (desde 1) y `limit` (1 a 100, default 20). Para traer todo, recorrer páginas hasta
  juntar `total` filas con `limit=100`.
- Filtros: igualdad exacta, combinables (AND). Los textos se comparan sin espacios de
  relleno. `fecha_desde` / `fecha_hasta` son `AAAA-MM-DD` e inclusivos.
- `sort` acepta solo los valores listados para cada recurso; `order` es `asc` o `desc`.
  El orden es estable entre páginas.
- Cualquier parámetro inválido o desconocido en `sort`/`order` da `422`; un filtro que no
  existe se ignora, así que revisá el nombre exacto en la tabla.
- Los nombres de campo son las columnas de la vista en minúsculas. Fechas en ISO 8601
  (`2026-06-29T00:00:00`), números como números JSON, textos sin espacios de relleno.

## Endpoints

| Listado | Contenido | Filtros | Detalle |
|---|---|---|---|
| `GET /v1/campos` | Campos con su ubicación y el productor asociado (una fila por productor) | `productor_codigo`, `productor_cuit`, `codigo_postal`, `localidad` | `/{campo_codigo}` → lista |
| `GET /v1/campos-plantas-distancias` | Distancias de cada campo a las plantas: kilómetros según el formulario 1116A y según el transportista | `planta_codigo` | `/{campo_codigo}` → lista |
| `GET /v1/campos-productores` | Relación campo - productor (las columnas de campo y productor de IA_CAMPOS) | `productor_codigo`, `productor_cuit` | `/{campo_codigo}` → lista |
| `GET /v1/catac` | Tarifas CATAC: precio por tonelada según kilómetros y fecha de vigencia | `tarifa_codigo`, `kilometros`, `fecha_desde`, `fecha_hasta` | sin detalle (consultar con filtros) |
| `GET /v1/choferes` | Maestro de choferes | `cuit`, `comercial_codigo`, `zona`, `categoria`, `activo`, `pro_empresa_transporte`, `pro_patente_camion` | `/{codigo}` → objeto |
| `GET /v1/choferes-activos` | Choferes activos **(⚠ ver notas: no usar sin leerlas)** | `cuit`, `comercial_codigo`, `zona`, `categoria`, `activo`, `pro_empresa_transporte`, `pro_patente_camion` | `/{codigo}` → objeto |
| `GET /v1/choferes-no-activos` | Choferes no activos **(⚠ ver notas: no usar sin leerlas)** | `cuit`, `comercial_codigo`, `zona`, `categoria`, `activo`, `pro_empresa_transporte`, `pro_patente_camion` | `/{codigo}` → objeto |
| `GET /v1/compras-pendientes-facturas` | Renglones de comprobantes de compra pendientes de facturar | `hca_codigo`, `hca_sucursal`, `hca_numero`, `hcv_entidad`, `hca_articulo`, `fecha_desde`, `fecha_hasta` | sin detalle (consultar con filtros) |
| `GET /v1/compras-pendientes-ncnd` | Renglones de compras pendientes de notas de crédito / débito | `hca_codigo`, `hca_sucursal`, `hca_numero`, `hcv_entidad`, `hca_articulo`, `fecha_desde`, `fecha_hasta` | sin detalle (consultar con filtros) |
| `GET /v1/empresas-transporte` | Maestro de empresas de transporte | `cuit`, `comercial_codigo`, `zona`, `categoria`, `activo` | `/{codigo}` → objeto |
| `GET /v1/impuestos-regimenes` | Regímenes de impuestos (retenciones y percepciones) | `rgi_codigo_impuesto`, `rgi_tipo_operacion`, `rgi_provincia`, `rgi_habilitado` | `/{rgi_codigo_regimen}` → objeto |
| `GET /v1/plantas` | Plantas | `pla_inactivo`, `pla_codigo_postal` | `/{pla_planta}` → objeto |
| `GET /v1/productores` | Maestro de productores | `cuit`, `comercial_codigo`, `zona`, `categoria`, `activo` | `/{codigo}` → objeto |
| `GET /v1/padron-sisa` | Padrón SISA de AFIP (Sistema de Información Simplificado Agrícola): estado de cada CUIT en el padrón y su categoría (productor, corredor, acopiador) **(⚠ ver notas: no usar sin leerlas)** | `cuit`, `codigo_entidad`, `codigo_categoria`, `situacion_categoria`, `estado_cuit` | `/{cuit}` → lista |
| `GET /v1/monitoreo-cupos-contratos` | Monitoreo de cupos por contrato de venta: kilos y toneladas pactados, asignados, enviados sin descargar y descargados, y cantidad de cupos, por contrato **(⚠ ver notas: no usar sin leerlas)** | `especie`, `cosecha`, `pde_codigo`, `cnt_comprador`, `transporte` | `/{cnt_numero}` → objeto |
| `GET /v1/fertilizantes-stock` | Stock físico de fertilizantes (sin foliares) por artículo y depósito propio | `articulo_codigo`, `deposito_codigo` | sin detalle (consultar con filtros) |
| `GET /v1/fertilizantes-pendiente-recibir` | Compras de fertilizantes (sin foliares) pendientes de recibir, una fila por renglón | `proveedor_codigo`, `articulo_codigo`, `deposito_codigo`, `comprobante_tipo`, `fecha_desde`, `fecha_hasta` | sin detalle (consultar con filtros) |
| `GET /v1/fertilizantes-sd-pendientes` | Solicitudes de despacho (SD y SDD) de fertilizantes con saldo pendiente de Orden de Despacho, una fila por renglón **(⚠ ver notas: no usar sin leerlas)** | `cliente_codigo`, `articulo_codigo`, `deposito_codigo`, `sd_tipo`, `fecha_desde`, `fecha_hasta` | sin detalle (consultar con filtros) |

Parámetros, tipos y campos de cada uno: `references/endpoints.md` (leer la sección del
recurso que se va a usar). Esquema OpenAPI completo: `references/openapi.json`.

## Errores

| Código | Significado | Qué hacer |
|---|---|---|
| `401` | Falta el token, venció, es inválido o el usuario está desactivado. También en un login fallido. | Pedir token nuevo; si sigue, revisar credenciales. |
| `404` | El registro del detalle no existe. | Tratar como "no encontrado". |
| `422` | Parámetro inválido (tipo, rango, `sort`, fecha, id con formato incorrecto). | Corregir el request; el cuerpo explica el campo. |
| `429` | Límite de requests (60 por minuto por IP, todas las rutas juntas). | Esperar `Retry-After` segundos. |
| `500` | Error interno o de la base. Cuerpo: `{"detail": "Internal server error", "request_id": "..."}`. | Reintentar más tarde; reportar el `request_id` al administrador. |
| `503` | Solo `/health`: la base no está disponible. | |

`GET /health` (sin token) responde `{"status": "ok"}` si la API llega a Oracle.

## Antes de escribir código

- Es solo lectura: no hay endpoints para crear ni modificar datos.
- Con 60 requests por minuto, para volúmenes grandes paginá con `limit=100` y cacheá en el
  sistema consumidor en lugar de consultar fila por fila. El `total` de la primera página
  dice cuántas hay: recorrer todo cuesta `total / 100` requests (p. ej. 54810 choferes ≈
  549 requests ≈ 10 minutos); filtrá todo lo posible en la API.
- Los recursos marcados con ⚠ en la tabla tienen problemas conocidos en la vista: leé
  sus notas antes de usarlos (suelen indicar qué endpoint usar en su lugar).
- Revisá en `references/endpoints.md` las **notas** de cada recurso: hay vistas con filas
  repetidas, valores Sí/No con y sin acento, códigos que son texto y vistas lentas.
