"""Vista SYSADMIN.IA_FERTI_STOCK.

Stock físico de fertilizantes (sin foliares) por artículo y depósito propio.

Definida el 19/11/2026 para la app Monitoreo de Fertilizantes. El SQL está en el repo
thsa-monitoreo-fertilizantes (sql/IA_FERTI_STOCK.sql): es una vista contrato sobre
VW_FERTI_STOCK (la del Power BI "Monitoreo de Fertilizantes"), que no se toca. Todavía no
existe en ninguna base.
- Validada como consulta contra la base productiva el 19/11/2026: 80 filas (22 artículos,
  13 depósitos) y 2.242.071 kg, igual que VW_FERTI_STOCK con el filtro de foliares del Power BI.
  Responde en menos de un segundo.
- Una fila por artículo y depósito (suma las partidas, que hoy vienen vacías). Clave
  (ARTICULO_CODIGO, DEPOSITO_CODIGO). Sin detalle: se consulta el listado entero o con filtros.
- SUBRUBRO con el formato "10 - FERTILIZANTES BASICOS", igual que los otros dos endpoints de
  fertilizantes (VW_FERTI_STOCK trae el nombre sin el código).
- STOCK_TN = STOCK_KG / 1000; UNIDAD es "Kilos" en todos los artículos del rubro.
- Los tipos se tomaron de la definición de la vista: confirmarlos con --from-db cuando exista.

Estructura relevada:
    ARTICULO_CODIGO VARCHAR2(20)
    ARTICULO VARCHAR2(60)
    SUBRUBRO VARCHAR2(80)
    DEPOSITO_CODIGO NUMBER(5)
    DEPOSITO VARCHAR2(50)
    STOCK_KG NUMBER
    STOCK_TN NUMBER
    UNIDAD VARCHAR2(50)
"""

from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, ConfigDict

from app.config import Settings, get_settings
from app.db import Database, get_db
from app.params import Page, PageParams, page_params
from app.query import Filter, SortOrder, ViewSpec, fetch_page
from app.security import require_user

SortField = Literal["articulo_codigo", "articulo", "deposito", "stock_kg"]

SPEC = ViewSpec(
    view="IA_FERTI_STOCK",
    schema="SYSADMIN",
    columns=(
        "ARTICULO_CODIGO",
        "ARTICULO",
        "SUBRUBRO",
        "DEPOSITO_CODIGO",
        "DEPOSITO",
        "STOCK_KG",
        "STOCK_TN",
        "UNIDAD",
    ),
    id_column="ARTICULO_CODIGO",
    tiebreak_columns=(
        "ARTICULO_CODIGO",
        "DEPOSITO_CODIGO",
    ),
    sort_columns={
        "articulo_codigo": "ARTICULO_CODIGO",
        "articulo": "ARTICULO",
        "deposito": "DEPOSITO",
        "stock_kg": "STOCK_KG",
    },
    filters=(
        Filter("articulo_codigo", "ARTICULO_CODIGO", "="),
        Filter("deposito_codigo", "DEPOSITO_CODIGO", "="),
    ),
)


class FertilizanteStock(BaseModel):
    # Quita los espacios de relleno que pueda traer la vista.
    model_config = ConfigDict(str_strip_whitespace=True)

    articulo_codigo: str
    articulo: str | None = None
    subrubro: str | None = None
    deposito_codigo: int | None = None
    deposito: str | None = None
    stock_kg: float | None = None
    stock_tn: float | None = None
    unidad: str | None = None


MODEL = FertilizanteStock

router = APIRouter(
    prefix="/v1/fertilizantes-stock",
    tags=["fertilizantes_stock"],
    dependencies=[Depends(require_user)],
)


@router.get("", response_model=Page[FertilizanteStock])
def listar_fertilizantes_stock(
    db: Annotated[Database, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
    paging: Annotated[PageParams, Depends(page_params)],
    articulo_codigo: Annotated[str | None, Query(min_length=1, max_length=20)] = None,
    deposito_codigo: Annotated[int | None, Query(ge=0)] = None,
    sort: SortField = "articulo_codigo",
    order: SortOrder = "asc",
) -> dict[str, Any]:
    total, rows = fetch_page(
        db,
        SPEC,
        settings.view_schema,
        {"articulo_codigo": articulo_codigo, "deposito_codigo": deposito_codigo},
        sort=sort,
        order=order,
        page=paging.page,
        limit=paging.limit,
    )
    return {"page": paging.page, "limit": paging.limit, "total": total, "data": rows}
