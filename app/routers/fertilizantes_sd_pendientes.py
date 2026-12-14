"""Consulta fija FERTI_SD_PENDIENTES (app/consultas/ferti_sd_pendientes.sql), sin vista en la base.

Solicitudes de despacho (SD y SDD) de fertilizantes con saldo pendiente de Orden de
Despacho, una fila por renglón.

Definida el 19/11/2026 para la app Monitoreo de Fertilizantes (hoja "SD por cliente"). Desde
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
from app.consultas import cargar
from app.db import Database, get_db
from app.params import Page, PageParams, date_range_filters, page_params
from app.query import Filter, SortOrder, ViewSpec, fetch_page
from app.security import require_user

SortField = Literal["sd_numero", "sd_fecha", "cliente", "pendiente_tn"]

SPEC = ViewSpec(
    view="FERTI_SD_PENDIENTES",
    query=cargar("ferti_sd_pendientes"),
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
