"""Consulta fija FERTI_PEND_RECIBIR (app/consultas/ferti_pend_recibir.sql), sin vista en la base.

Compras de fertilizantes (sin foliares) pendientes de recibir, una fila por renglón.

Definida el 19/11/2026 para la app Monitoreo de Fertilizantes. Desde el 11/12/2026 es una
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

Estructura relevada:
    COMPROBANTE_TIPO VARCHAR2(6)
    COMPROBANTE VARCHAR2(13)
    FECHA DATE
    RENGLON NUMBER(5)
    PROVEEDOR_CODIGO VARCHAR2(60)
    PROVEEDOR VARCHAR2(50)
    ARTICULO_CODIGO VARCHAR2(20)
    ARTICULO VARCHAR2(60)
    SUBRUBRO VARCHAR2(80)
    DEPOSITO_CODIGO NUMBER(5)
    DEPOSITO VARCHAR2(50)
    CANTIDAD NUMBER(9,2)
    PENDIENTE_KG NUMBER
    PENDIENTE_TN NUMBER
    PRECIO_UNITARIO NUMBER
    IMPORTE_PENDIENTE NUMBER
    MONEDA VARCHAR2(1)
    CONDICION_COMPRA VARCHAR2(50)
    FECHA_VENCIMIENTO_PAGO DATE
    LOCALIDAD_ENTREGA VARCHAR2(50)
    COMENTARIOS VARCHAR2(2000)
"""

from datetime import datetime
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, ConfigDict

from app.config import Settings, get_settings
from app.consultas import cargar
from app.db import Database, get_db
from app.params import Page, PageParams, date_range_filters, page_params
from app.query import Filter, SortOrder, ViewSpec, fetch_page
from app.security import require_user

SortField = Literal["comprobante", "fecha", "proveedor", "pendiente_kg"]

SPEC = ViewSpec(
    view="FERTI_PEND_RECIBIR",
    query=cargar("ferti_pend_recibir"),
    columns=(
        "COMPROBANTE_TIPO",
        "COMPROBANTE",
        "FECHA",
        "RENGLON",
        "PROVEEDOR_CODIGO",
        "PROVEEDOR",
        "ARTICULO_CODIGO",
        "ARTICULO",
        "SUBRUBRO",
        "DEPOSITO_CODIGO",
        "DEPOSITO",
        "CANTIDAD",
        "PENDIENTE_KG",
        "PENDIENTE_TN",
        "PRECIO_UNITARIO",
        "IMPORTE_PENDIENTE",
        "MONEDA",
        "CONDICION_COMPRA",
        "FECHA_VENCIMIENTO_PAGO",
        "LOCALIDAD_ENTREGA",
        "COMENTARIOS",
    ),
    id_column="COMPROBANTE",
    tiebreak_columns=(
        "COMPROBANTE",
        "COMPROBANTE_TIPO",
        "FECHA",
        "RENGLON",
        "PROVEEDOR_CODIGO",
    ),
    sort_columns={
        "comprobante": "COMPROBANTE",
        "fecha": "FECHA",
        "proveedor": "PROVEEDOR",
        "pendiente_kg": "PENDIENTE_KG",
    },
    filters=(
        Filter("proveedor_codigo", "PROVEEDOR_CODIGO", "="),
        Filter("articulo_codigo", "ARTICULO_CODIGO", "="),
        Filter("deposito_codigo", "DEPOSITO_CODIGO", "="),
        Filter("comprobante_tipo", "COMPROBANTE_TIPO", "="),
        Filter("fecha_desde", "FECHA", ">="),
        Filter("fecha_hasta_excl", "FECHA", "<"),
    ),
)


class FertilizantePendienteRecibir(BaseModel):
    # Quita los espacios de relleno que pueda traer la vista.
    model_config = ConfigDict(str_strip_whitespace=True)

    comprobante_tipo: str | None = None
    comprobante: str
    fecha: datetime | None = None
    renglon: int | None = None
    proveedor_codigo: str | None = None
    proveedor: str | None = None
    articulo_codigo: str | None = None
    articulo: str | None = None
    subrubro: str | None = None
    deposito_codigo: int | None = None
    deposito: str | None = None
    cantidad: float | None = None
    pendiente_kg: float | None = None
    pendiente_tn: float | None = None
    precio_unitario: float | None = None
    importe_pendiente: float | None = None
    moneda: str | None = None
    condicion_compra: str | None = None
    fecha_vencimiento_pago: datetime | None = None
    localidad_entrega: str | None = None
    comentarios: str | None = None


MODEL = FertilizantePendienteRecibir

router = APIRouter(
    prefix="/v1/fertilizantes-pendiente-recibir",
    tags=["fertilizantes_pendiente_recibir"],
    dependencies=[Depends(require_user)],
)


@router.get("", response_model=Page[FertilizantePendienteRecibir])
def listar_fertilizantes_pendiente_recibir(
    db: Annotated[Database, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
    paging: Annotated[PageParams, Depends(page_params)],
    dates: Annotated[dict[str, Any], Depends(date_range_filters)],
    proveedor_codigo: Annotated[str | None, Query(min_length=1, max_length=60)] = None,
    articulo_codigo: Annotated[str | None, Query(min_length=1, max_length=20)] = None,
    deposito_codigo: Annotated[int | None, Query(ge=0)] = None,
    comprobante_tipo: Annotated[str | None, Query(min_length=1, max_length=6)] = None,
    sort: SortField = "comprobante",
    order: SortOrder = "asc",
) -> dict[str, Any]:
    total, rows = fetch_page(
        db,
        SPEC,
        settings.view_schema,
        {
            "proveedor_codigo": proveedor_codigo,
            "articulo_codigo": articulo_codigo,
            "deposito_codigo": deposito_codigo,
            "comprobante_tipo": comprobante_tipo,
            **dates,
        },
        sort=sort,
        order=order,
        page=paging.page,
        limit=paging.limit,
    )
    return {"page": paging.page, "limit": paging.limit, "total": total, "data": rows}
