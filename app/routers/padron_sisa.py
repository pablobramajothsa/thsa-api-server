"""Vista IA_PADRON_SISA.

Padrón SISA de AFIP (Sistema de Información Simplificado Agrícola): estado de cada CUIT
en el padrón y su categoría (productor, corredor, acopiador).

Relevada el 16/11/2026 en la base de prueba (Oracle 11.2.0.4).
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

Estructura relevada:
    CUIT NUMBER(12)
    RAZON_SOCIAL VARCHAR2(200)
    ESTADO_CUIT NUMBER(1)
    FECHA_VIGENCIA_ESTADO DATE
    FECHA_NOTIF_DFE_ESTADO DATE
    FECHA_ACTUALIZACION_CBU DATE
    CODIGO_CATEGORIA NUMBER(2)
    CATEGORIA VARCHAR2(200)
    SITUACION_CATEGORIA VARCHAR2(2)
    FECHA_VIGENCIA_CATEGORIA DATE
    FECHA_NOTIF_DFE_CATEGORIA DATE
    OBSERVACIONES VARCHAR2(1000)
    FECHA_GENERACION DATE
    FECHA_CONTROL DATE
    FECHA_CAMBIO DATE
    TIPO_ENTIDAD NUMBER(2)
    CODIGO_ENTIDAD VARCHAR2(20)
    CONSUMO_PROPIO VARCHAR2(2)

Columnas de la vista que NO se publican (--exclude):
    CBU VARCHAR2(27)
"""

from datetime import datetime
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, HTTPException, Path, Query
from pydantic import BaseModel, ConfigDict

from app.config import Settings, get_settings
from app.db import Database, get_db
from app.params import Page, PageParams, page_params
from app.query import Filter, SortOrder, ViewSpec, fetch_all_by_id, fetch_page
from app.security import require_user

MAX_CUIT = 999_999_999_999  # NUMBER(12)

SortField = Literal["cuit", "razon_social", "codigo_entidad", "codigo_categoria"]

SPEC = ViewSpec(
    view="IA_PADRON_SISA",
    columns=(
        "CUIT",
        "RAZON_SOCIAL",
        "ESTADO_CUIT",
        "FECHA_VIGENCIA_ESTADO",
        "FECHA_NOTIF_DFE_ESTADO",
        "FECHA_ACTUALIZACION_CBU",
        "CODIGO_CATEGORIA",
        "CATEGORIA",
        "SITUACION_CATEGORIA",
        "FECHA_VIGENCIA_CATEGORIA",
        "FECHA_NOTIF_DFE_CATEGORIA",
        "OBSERVACIONES",
        "FECHA_GENERACION",
        "FECHA_CONTROL",
        "FECHA_CAMBIO",
        "TIPO_ENTIDAD",
        "CODIGO_ENTIDAD",
        "CONSUMO_PROPIO",
    ),
    id_column="CUIT",
    tiebreak_columns=(
        "CUIT",
        "CODIGO_ENTIDAD",
        "CODIGO_CATEGORIA",
    ),
    sort_columns={
        "cuit": "CUIT",
        "razon_social": "RAZON_SOCIAL",
        "codigo_entidad": "CODIGO_ENTIDAD",
        "codigo_categoria": "CODIGO_CATEGORIA",
    },
    filters=(
        Filter("cuit", "CUIT", "="),
        Filter("codigo_entidad", "CODIGO_ENTIDAD", "=", trim=True),
        Filter("codigo_categoria", "CODIGO_CATEGORIA", "="),
        Filter("situacion_categoria", "SITUACION_CATEGORIA", "=", trim=True),
        Filter("estado_cuit", "ESTADO_CUIT", "="),
    ),
)


class PadronSisa(BaseModel):
    # Quita los espacios de relleno que pueda traer la vista.
    model_config = ConfigDict(str_strip_whitespace=True)

    cuit: int
    razon_social: str | None = None
    estado_cuit: int | None = None
    fecha_vigencia_estado: datetime | None = None
    fecha_notif_dfe_estado: datetime | None = None
    fecha_actualizacion_cbu: datetime | None = None
    codigo_categoria: int | None = None
    categoria: str | None = None
    situacion_categoria: str | None = None
    fecha_vigencia_categoria: datetime | None = None
    fecha_notif_dfe_categoria: datetime | None = None
    observaciones: str | None = None
    fecha_generacion: datetime | None = None
    fecha_control: datetime | None = None
    fecha_cambio: datetime | None = None
    tipo_entidad: int | None = None
    codigo_entidad: str | None = None
    consumo_propio: str | None = None


MODEL = PadronSisa

router = APIRouter(
    prefix="/v1/padron-sisa", tags=["padron_sisa"], dependencies=[Depends(require_user)]
)


@router.get("", response_model=Page[PadronSisa])
def listar_padron_sisa(
    db: Annotated[Database, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
    paging: Annotated[PageParams, Depends(page_params)],
    cuit: Annotated[int | None, Query(ge=0, description="CUIT numérico, sin guiones")] = None,
    codigo_entidad: Annotated[
        str | None,
        Query(
            min_length=1,
            max_length=20,
            description="Código del productor (como en /v1/productores)",
        ),
    ] = None,
    codigo_categoria: Annotated[
        int | None, Query(ge=0, description="1 productor, 2 corredor, 6 acopiador")
    ] = None,
    situacion_categoria: Annotated[
        str | None, Query(min_length=1, max_length=2, description="NI o AL")
    ] = None,
    estado_cuit: Annotated[int | None, Query(ge=0, description="0 o 1")] = None,
    sort: SortField = "cuit",
    order: SortOrder = "asc",
) -> dict[str, Any]:
    total, rows = fetch_page(
        db,
        SPEC,
        settings.view_schema,
        {
            "cuit": cuit,
            "codigo_entidad": codigo_entidad,
            "codigo_categoria": codigo_categoria,
            "situacion_categoria": situacion_categoria,
            "estado_cuit": estado_cuit,
        },
        sort=sort,
        order=order,
        page=paging.page,
        limit=paging.limit,
    )
    return {"page": paging.page, "limit": paging.limit, "total": total, "data": rows}


@router.get("/{cuit}", response_model=list[PadronSisa])
def obtener_padron_sisa(
    db: Annotated[Database, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
    cuit: Annotated[int, Path(ge=1, le=MAX_CUIT)],
) -> list[dict[str, Any]]:
    """Todas las filas con ese id. 404 si no existe."""
    rows = fetch_all_by_id(db, SPEC, settings.view_schema, cuit)
    if not rows:
        raise HTTPException(status_code=404, detail="Not found")
    return rows
