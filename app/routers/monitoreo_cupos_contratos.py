"""Vista VW_MONITOREO_CUPOS_CONTRATOS.

Monitoreo de cupos por contrato de venta: kilos y toneladas pactados, asignados, enviados
sin descargar y descargados, y cantidad de cupos, por contrato.

Relevada el 16/11/2026 en la base de prueba (Oracle 11.2.0.4).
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

Estructura relevada:
    PK_COMPROBANTE VARCHAR2(16)
    PRODUCTOR_CORREDOR VARCHAR2(71)
    COMPRADOR VARCHAR2(71)
    DESTINO VARCHAR2(56)
    LOCALIDAD_ORIGEN VARCHAR2(93)
    KILOS_CUPEABLES NUMBER
    TN_CUPEABLES NUMBER
    ESPECIE VARCHAR2(4)
    TRANSPORTE VARCHAR2(15)
    CNT_TIPO_CONTRATO VARCHAR2(1)
    CNT_NUMERO VARCHAR2(15)
    PDE_CODIGO VARCHAR2(5)
    COSECHA VARCHAR2(4)
    KG_PENDIENTE_ENTREGAR NUMBER
    KG_ASIGNADOS NUMBER
    TN_ASIGNADOS NUMBER
    KG_APLICADOS NUMBER
    CANTIDAD_CUPOS_ASIGNADOS NUMBER
    CANTIDAD_CUPOS_APLICADOS NUMBER
    CANTIDAD_CUPOS_PACTADOS NUMBER
    CANTIDAD_CUP_ENV_SIN_DESCARGAR NUMBER
    CANTIDAD_CUPOS_DESCARGADO_NETO NUMBER
    KILOS_PACTADOS NUMBER
    TN_PACTADOS NUMBER
    KILOS_ENVIADOS_SIN_DESCARGAR NUMBER
    TN_ENVIADOS_SIN_DESCARGAR NUMBER
    KILOS_DESCARGADOS_NETO NUMBER
    TN_DESCARGADOS_NETO NUMBER
    ESPECIE_COSECHA VARCHAR2(62)
    SECCION VARCHAR2(0)
    CONFIRMACION_COMP VARCHAR2(0)
    COMPROBANTE_CP VARCHAR2(0)
    ENVIADO_SIN_DESC_CONTRATO VARCHAR2(0)
    DESCARGADO_NETO_CONTRATO VARCHAR2(0)
    APLICADOS_CONFIRMACION VARCHAR2(0)
    APLICADOS_CONFIRMACION_TOTAL VARCHAR2(0)
    ENVIADO_SIN_DESC_CONTRATO_PROP VARCHAR2(0)
    DESCARGADO_NETO_CONTRATO_PROP VARCHAR2(0)
    KILOS_ASIGNADOS_2 VARCHAR2(0)
    KILOS_APLICADOS_2 VARCHAR2(0)
    CNV_FECHA_ENTREGA_DESDE DATE
    CNV_FECHA_ENTREGA_HASTA DATE
    CNV_CAMPO VARCHAR2(0)
    CAM_DESCRIPCION VARCHAR2(0)
    CANTIDAD_CUPOS_PENDIENTES NUMBER
    CANTIDAD_CUPOS_SIN_ASIGNAR NUMBER
    CUP_FECHA_ENTREGA VARCHAR2(0)
    CANTIDAD_CUPOS_X_ENTREGA VARCHAR2(0)
    KILOS_CUPOS_X_ENTREGA VARCHAR2(0)
    CNT_DESTINATARIO VARCHAR2(0)
    CNT_COMPRADOR VARCHAR2(10)
    CUP_COMPRADOR_REPORTE_CP VARCHAR2(0)
    NOMBRE_COMPRADOR_REPORTE_CP VARCHAR2(0)
    CUP_CORREDOR_REPORTE_CP VARCHAR2(0)
    NOMBRE_CORREDOR_REPORTE_CP VARCHAR2(0)
    CUP_DESTINATARIO VARCHAR2(0)
    NOMBRE_DESTINATARIO VARCHAR2(0)
    CUP_LUGAR_DESCARGA VARCHAR2(0)
    NOMBRE_LUGARES_DESCARGA VARCHAR2(0)
    TOC_DESCRIPCION VARCHAR2(50)
    CNT_CONTRATO_COMPRADOR VARCHAR2(20)
    CNT_CONTRATO_CORREDOR VARCHAR2(20)
    CONTRATO_VIGENTE VARCHAR2(20)
    CONDICION_CONTRATO VARCHAR2(50)
"""

from datetime import datetime
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, HTTPException, Path, Query
from pydantic import BaseModel, ConfigDict

from app.config import Settings, get_settings
from app.db import Database, get_db
from app.params import Page, PageParams, page_params
from app.query import Filter, SortOrder, ViewSpec, fetch_by_id, fetch_page
from app.security import require_user

SortField = Literal[
    "cnt_numero",
    "especie",
    "cosecha",
    "comprador",
    "destino",
    "cnv_fecha_entrega_hasta",
    "kg_pendiente_entregar",
]

SPEC = ViewSpec(
    view="VW_MONITOREO_CUPOS_CONTRATOS",
    columns=(
        "PK_COMPROBANTE",
        "PRODUCTOR_CORREDOR",
        "COMPRADOR",
        "DESTINO",
        "LOCALIDAD_ORIGEN",
        "KILOS_CUPEABLES",
        "TN_CUPEABLES",
        "ESPECIE",
        "TRANSPORTE",
        "CNT_TIPO_CONTRATO",
        "CNT_NUMERO",
        "PDE_CODIGO",
        "COSECHA",
        "KG_PENDIENTE_ENTREGAR",
        "KG_ASIGNADOS",
        "TN_ASIGNADOS",
        "KG_APLICADOS",
        "CANTIDAD_CUPOS_ASIGNADOS",
        "CANTIDAD_CUPOS_APLICADOS",
        "CANTIDAD_CUPOS_PACTADOS",
        "CANTIDAD_CUP_ENV_SIN_DESCARGAR",
        "CANTIDAD_CUPOS_DESCARGADO_NETO",
        "KILOS_PACTADOS",
        "TN_PACTADOS",
        "KILOS_ENVIADOS_SIN_DESCARGAR",
        "TN_ENVIADOS_SIN_DESCARGAR",
        "KILOS_DESCARGADOS_NETO",
        "TN_DESCARGADOS_NETO",
        "ESPECIE_COSECHA",
        "SECCION",
        "CONFIRMACION_COMP",
        "COMPROBANTE_CP",
        "ENVIADO_SIN_DESC_CONTRATO",
        "DESCARGADO_NETO_CONTRATO",
        "APLICADOS_CONFIRMACION",
        "APLICADOS_CONFIRMACION_TOTAL",
        "ENVIADO_SIN_DESC_CONTRATO_PROP",
        "DESCARGADO_NETO_CONTRATO_PROP",
        "KILOS_ASIGNADOS_2",
        "KILOS_APLICADOS_2",
        "CNV_FECHA_ENTREGA_DESDE",
        "CNV_FECHA_ENTREGA_HASTA",
        "CNV_CAMPO",
        "CAM_DESCRIPCION",
        "CANTIDAD_CUPOS_PENDIENTES",
        "CANTIDAD_CUPOS_SIN_ASIGNAR",
        "CUP_FECHA_ENTREGA",
        "CANTIDAD_CUPOS_X_ENTREGA",
        "KILOS_CUPOS_X_ENTREGA",
        "CNT_DESTINATARIO",
        "CNT_COMPRADOR",
        "CUP_COMPRADOR_REPORTE_CP",
        "NOMBRE_COMPRADOR_REPORTE_CP",
        "CUP_CORREDOR_REPORTE_CP",
        "NOMBRE_CORREDOR_REPORTE_CP",
        "CUP_DESTINATARIO",
        "NOMBRE_DESTINATARIO",
        "CUP_LUGAR_DESCARGA",
        "NOMBRE_LUGARES_DESCARGA",
        "TOC_DESCRIPCION",
        "CNT_CONTRATO_COMPRADOR",
        "CNT_CONTRATO_CORREDOR",
        "CONTRATO_VIGENTE",
        "CONDICION_CONTRATO",
    ),
    id_column="CNT_NUMERO",
    id_trim=True,  # el id viene con espacios de relleno
    sort_columns={
        "cnt_numero": "CNT_NUMERO",
        "especie": "ESPECIE",
        "cosecha": "COSECHA",
        "comprador": "COMPRADOR",
        "destino": "DESTINO",
        "cnv_fecha_entrega_hasta": "CNV_FECHA_ENTREGA_HASTA",
        "kg_pendiente_entregar": "KG_PENDIENTE_ENTREGAR",
    },
    filters=(
        Filter("especie", "ESPECIE", "=", trim=True),
        Filter("cosecha", "COSECHA", "=", trim=True),
        Filter("pde_codigo", "PDE_CODIGO", "=", trim=True),
        Filter("cnt_comprador", "CNT_COMPRADOR", "=", trim=True),
        Filter("transporte", "TRANSPORTE", "=", trim=True),
    ),
)


class MonitoreoCupoContrato(BaseModel):
    # Quita los espacios de relleno que pueda traer la vista.
    model_config = ConfigDict(str_strip_whitespace=True)

    pk_comprobante: str | None = None
    productor_corredor: str | None = None
    comprador: str | None = None
    destino: str | None = None
    localidad_origen: str | None = None
    kilos_cupeables: float | None = None
    tn_cupeables: float | None = None
    especie: str | None = None
    transporte: str | None = None
    cnt_tipo_contrato: str | None = None
    cnt_numero: str
    pde_codigo: str | None = None
    cosecha: str | None = None
    kg_pendiente_entregar: float | None = None
    kg_asignados: float | None = None
    tn_asignados: float | None = None
    kg_aplicados: float | None = None
    cantidad_cupos_asignados: float | None = None
    cantidad_cupos_aplicados: float | None = None
    cantidad_cupos_pactados: float | None = None
    cantidad_cup_env_sin_descargar: float | None = None
    cantidad_cupos_descargado_neto: float | None = None
    kilos_pactados: float | None = None
    tn_pactados: float | None = None
    kilos_enviados_sin_descargar: float | None = None
    tn_enviados_sin_descargar: float | None = None
    kilos_descargados_neto: float | None = None
    tn_descargados_neto: float | None = None
    especie_cosecha: str | None = None
    seccion: str | None = None
    confirmacion_comp: str | None = None
    comprobante_cp: str | None = None
    enviado_sin_desc_contrato: str | None = None
    descargado_neto_contrato: str | None = None
    aplicados_confirmacion: str | None = None
    aplicados_confirmacion_total: str | None = None
    enviado_sin_desc_contrato_prop: str | None = None
    descargado_neto_contrato_prop: str | None = None
    kilos_asignados_2: str | None = None
    kilos_aplicados_2: str | None = None
    cnv_fecha_entrega_desde: datetime | None = None
    cnv_fecha_entrega_hasta: datetime | None = None
    cnv_campo: str | None = None
    cam_descripcion: str | None = None
    cantidad_cupos_pendientes: float | None = None
    cantidad_cupos_sin_asignar: float | None = None
    cup_fecha_entrega: str | None = None
    cantidad_cupos_x_entrega: str | None = None
    kilos_cupos_x_entrega: str | None = None
    cnt_destinatario: str | None = None
    cnt_comprador: str | None = None
    cup_comprador_reporte_cp: str | None = None
    nombre_comprador_reporte_cp: str | None = None
    cup_corredor_reporte_cp: str | None = None
    nombre_corredor_reporte_cp: str | None = None
    cup_destinatario: str | None = None
    nombre_destinatario: str | None = None
    cup_lugar_descarga: str | None = None
    nombre_lugares_descarga: str | None = None
    toc_descripcion: str | None = None
    cnt_contrato_comprador: str | None = None
    cnt_contrato_corredor: str | None = None
    contrato_vigente: str | None = None
    condicion_contrato: str | None = None


MODEL = MonitoreoCupoContrato

router = APIRouter(
    prefix="/v1/monitoreo-cupos-contratos",
    tags=["monitoreo_cupos_contratos"],
    dependencies=[Depends(require_user)],
)


@router.get("", response_model=Page[MonitoreoCupoContrato])
def listar_monitoreo_cupos_contratos(
    db: Annotated[Database, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
    paging: Annotated[PageParams, Depends(page_params)],
    especie: Annotated[
        str | None,
        Query(
            min_length=1, max_length=4, description="Código de 4 letras: MAIZ, SOJA, GIRA, TRIG..."
        ),
    ] = None,
    cosecha: Annotated[
        str | None, Query(min_length=1, max_length=4, description="4 dígitos, p. ej. 2526")
    ] = None,
    pde_codigo: Annotated[
        str | None,
        Query(
            min_length=1,
            max_length=5,
            description="Código del destino (p. ej. 253 Ingeniero White)",
        ),
    ] = None,
    cnt_comprador: Annotated[
        str | None,
        Query(min_length=1, max_length=10, description="Código del comprador, sin relleno"),
    ] = None,
    transporte: Annotated[
        str | None, Query(min_length=1, max_length=15, description="Ambos, Camión o Barco")
    ] = None,
    sort: SortField = "cnt_numero",
    order: SortOrder = "asc",
) -> dict[str, Any]:
    total, rows = fetch_page(
        db,
        SPEC,
        settings.view_schema,
        {
            "especie": especie,
            "cosecha": cosecha,
            "pde_codigo": pde_codigo,
            "cnt_comprador": cnt_comprador,
            "transporte": transporte,
        },
        sort=sort,
        order=order,
        page=paging.page,
        limit=paging.limit,
    )
    return {"page": paging.page, "limit": paging.limit, "total": total, "data": rows}


@router.get("/{cnt_numero}", response_model=MonitoreoCupoContrato)
def obtener_monitoreo_cupos_contratos(
    db: Annotated[Database, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
    cnt_numero: Annotated[str, Path(min_length=1, max_length=15, pattern=r"^[A-Za-z0-9]+$")],
) -> dict[str, Any]:
    row = fetch_by_id(db, SPEC, settings.view_schema, cnt_numero)
    if row is None:
        raise HTTPException(status_code=404, detail="Not found")
    return row
