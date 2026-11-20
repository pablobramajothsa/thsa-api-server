"""Vista SYSADMIN.IA_FERTI_SD_PENDIENTES.

Solicitudes de despacho (SD y SDD) de fertilizantes con saldo pendiente de Orden de
Despacho, una fila por renglón.

Definida el 19/11/2026 para la app Monitoreo de Fertilizantes (hoja "SD por cliente"). El SQL
de la vista está en el repo thsa-monitoreo-fertilizantes (sql/IA_FERTI_SD_PENDIENTES.sql).
Se validó como consulta contra la base productiva el 18/11/2026 (62 renglones, 60 SD,
43 clientes, 1.546,17 t); todavía no existe en la base de prueba.
- Circuito del ERP: FAC / FACTER / PED -> SD o SDD -> OD. Saldo = cantidad de la SD menos lo
  que le aplicaron las OD, con la misma lógica de estados que VW_FERTI_PEND_RECIBIR.
- Filtros de la vista: rubro 2 sin foliares (subrubro 24), SD desde el 01/01/2021 y saldo
  de al menos 1 kg.
- Sin endpoint de detalle: una SD se consulta filtrando cliente_codigo o se recorre el
  listado entero (son decenas de filas: con limit=100 alcanza una o dos páginas).
- Clave de la fila: SD_NUMERO (sucursal-número, "0001-00019390"), SD_TIPO, SD_FECHA y
  SD_RENGLON. Los códigos ya vienen sin espacios de relleno (la vista hace TRIM).
- No publica CUIT ni otros datos personales del cliente: sólo código y nombre de la cuenta.
- PENDIENTE_TN = PENDIENTE_KG / 1000 (todos los artículos del rubro van en kilos).
- ATENCIÓN: la vista agrega todo el circuito SD -> OD en cada consulta. Como consulta de
  Power BI tardó unos segundos; medirla en la base antes de publicar, porque cada request
  hace dos (conteo y página) y DB_CALL_TIMEOUT_MS corta a los 15 s en testing.
- Los tipos de la estructura de abajo se cargaron a mano: confirmarlos con --from-db cuando
  la vista exista.

Estructura relevada:
    CLIENTE_CODIGO VARCHAR2(60)
    CLIENTE VARCHAR2(60)
    SD_TIPO VARCHAR2(6)
    SD_NUMERO VARCHAR2(13)
    SD_FECHA DATE
    SD_RENGLON NUMBER(5)
    ARTICULO_CODIGO VARCHAR2(20)
    ARTICULO VARCHAR2(60)
    SUBRUBRO VARCHAR2(80)
    CANTIDAD_SD NUMBER(12,2)
    PENDIENTE_KG NUMBER
    PENDIENTE_TN NUMBER
    DEPOSITO_CODIGO NUMBER(5)
    DEPOSITO VARCHAR2(50)
    ORIGEN VARCHAR2(30)
    ORIGEN_FECHA DATE
    VENDEDOR VARCHAR2(50)
    COMENTARIOS VARCHAR2(2000)
"""

from datetime import datetime
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, ConfigDict

from app.config import Settings, get_settings
from app.db import Database, get_db
from app.params import Page, PageParams, date_range_filters, page_params
from app.query import Filter, SortOrder, ViewSpec, fetch_page
from app.security import require_user

SortField = Literal["sd_numero", "sd_fecha", "cliente", "pendiente_tn"]

SPEC = ViewSpec(
    view="IA_FERTI_SD_PENDIENTES",
    schema="SYSADMIN",
    columns=(
        "CLIENTE_CODIGO",
        "CLIENTE",
        "SD_TIPO",
        "SD_NUMERO",
        "SD_FECHA",
        "SD_RENGLON",
        "ARTICULO_CODIGO",
        "ARTICULO",
        "SUBRUBRO",
        "CANTIDAD_SD",
        "PENDIENTE_KG",
        "PENDIENTE_TN",
        "DEPOSITO_CODIGO",
        "DEPOSITO",
        "ORIGEN",
        "ORIGEN_FECHA",
        "VENDEDOR",
        "COMENTARIOS",
    ),
    id_column="SD_NUMERO",
    tiebreak_columns=(
        "SD_NUMERO",
        "SD_TIPO",
        "SD_FECHA",
        "SD_RENGLON",
    ),
    sort_columns={
        "sd_numero": "SD_NUMERO",
        "sd_fecha": "SD_FECHA",
        "cliente": "CLIENTE",
        "pendiente_tn": "PENDIENTE_TN",
    },
    filters=(
        Filter("cliente_codigo", "CLIENTE_CODIGO", "="),
        Filter("articulo_codigo", "ARTICULO_CODIGO", "="),
        Filter("deposito_codigo", "DEPOSITO_CODIGO", "="),
        Filter("sd_tipo", "SD_TIPO", "="),
        Filter("fecha_desde", "SD_FECHA", ">="),
        Filter("fecha_hasta_excl", "SD_FECHA", "<"),
    ),
)


class FertilizanteSdPendiente(BaseModel):
    # Quita los espacios de relleno que pueda traer la vista.
    model_config = ConfigDict(str_strip_whitespace=True)

    cliente_codigo: str | None = None
    cliente: str | None = None
    sd_tipo: str | None = None
    sd_numero: str
    sd_fecha: datetime | None = None
    sd_renglon: int | None = None
    articulo_codigo: str | None = None
    articulo: str | None = None
    subrubro: str | None = None
    cantidad_sd: float | None = None
    pendiente_kg: float | None = None
    pendiente_tn: float | None = None
    deposito_codigo: int | None = None
    deposito: str | None = None
    origen: str | None = None
    origen_fecha: datetime | None = None
    vendedor: str | None = None
    comentarios: str | None = None


MODEL = FertilizanteSdPendiente

router = APIRouter(
    prefix="/v1/fertilizantes-sd-pendientes",
    tags=["fertilizantes_sd_pendientes"],
    dependencies=[Depends(require_user)],
)


@router.get("", response_model=Page[FertilizanteSdPendiente])
def listar_fertilizantes_sd_pendientes(
    db: Annotated[Database, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
    paging: Annotated[PageParams, Depends(page_params)],
    dates: Annotated[dict[str, Any], Depends(date_range_filters)],
    cliente_codigo: Annotated[str | None, Query(min_length=1, max_length=60)] = None,
    articulo_codigo: Annotated[str | None, Query(min_length=1, max_length=20)] = None,
    deposito_codigo: Annotated[int | None, Query(ge=0)] = None,
    sd_tipo: Annotated[str | None, Query(min_length=1, max_length=6)] = None,
    sort: SortField = "sd_numero",
    order: SortOrder = "asc",
) -> dict[str, Any]:
    total, rows = fetch_page(
        db,
        SPEC,
        settings.view_schema,
        {
            "cliente_codigo": cliente_codigo,
            "articulo_codigo": articulo_codigo,
            "deposito_codigo": deposito_codigo,
            "sd_tipo": sd_tipo,
            **dates,
        },
        sort=sort,
        order=order,
        page=paging.page,
        limit=paging.limit,
    )
    return {"page": paging.page, "limit": paging.limit, "total": total, "data": rows}
