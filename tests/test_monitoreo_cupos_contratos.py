"""Tests de /v1/monitoreo-cupos-contratos (vista VW_MONITOREO_CUPOS_CONTRATOS).

Lo común a todas las vistas (lista blanca de orden, modelo, token, errores de base)
ya lo cubre tests/test_contratos.py."""

from datetime import datetime

import pytest

URL = "/v1/monitoreo-cupos-contratos"

FILA = {
    "pk_comprobante": "TEXTO",
    "productor_corredor": "TEXTO",
    "comprador": "TEXTO",
    "destino": "TEXTO",
    "localidad_origen": "TEXTO",
    "kilos_cupeables": 1.5,
    "tn_cupeables": 1.5,
    "especie": "TEXT",
    "transporte": "TEXTO",
    "cnt_tipo_contrato": "T",
    "cnt_numero": "123",
    "pde_codigo": "TEXTO",
    "cosecha": "TEXT",
    "kg_pendiente_entregar": 1.5,
    "kg_asignados": 1.5,
    "tn_asignados": 1.5,
    "kg_aplicados": 1.5,
    "cantidad_cupos_asignados": 1.5,
    "cantidad_cupos_aplicados": 1.5,
    "cantidad_cupos_pactados": 1.5,
    "cantidad_cup_env_sin_descargar": 1.5,
    "cantidad_cupos_descargado_neto": 1.5,
    "kilos_pactados": 1.5,
    "tn_pactados": 1.5,
    "kilos_enviados_sin_descargar": 1.5,
    "tn_enviados_sin_descargar": 1.5,
    "kilos_descargados_neto": 1.5,
    "tn_descargados_neto": 1.5,
    "especie_cosecha": "TEXTO",
    "seccion": "TEXTO",
    "confirmacion_comp": "TEXTO",
    "comprobante_cp": "TEXTO",
    "enviado_sin_desc_contrato": "TEXTO",
    "descargado_neto_contrato": "TEXTO",
    "aplicados_confirmacion": "TEXTO",
    "aplicados_confirmacion_total": "TEXTO",
    "enviado_sin_desc_contrato_prop": "TEXTO",
    "descargado_neto_contrato_prop": "TEXTO",
    "kilos_asignados_2": "TEXTO",
    "kilos_aplicados_2": "TEXTO",
    "cnv_fecha_entrega_desde": datetime(2024, 1, 15, 10, 30),
    "cnv_fecha_entrega_hasta": datetime(2024, 1, 15, 10, 30),
    "cnv_campo": "TEXTO",
    "cam_descripcion": "TEXTO",
    "cantidad_cupos_pendientes": 1.5,
    "cantidad_cupos_sin_asignar": 1.5,
    "cup_fecha_entrega": "TEXTO",
    "cantidad_cupos_x_entrega": "TEXTO",
    "kilos_cupos_x_entrega": "TEXTO",
    "cnt_destinatario": "TEXTO",
    "cnt_comprador": "TEXTO",
    "cup_comprador_reporte_cp": "TEXTO",
    "nombre_comprador_reporte_cp": "TEXTO",
    "cup_corredor_reporte_cp": "TEXTO",
    "nombre_corredor_reporte_cp": "TEXTO",
    "cup_destinatario": "TEXTO",
    "nombre_destinatario": "TEXTO",
    "cup_lugar_descarga": "TEXTO",
    "nombre_lugares_descarga": "TEXTO",
    "toc_descripcion": "TEXTO",
    "cnt_contrato_comprador": "TEXTO",
    "cnt_contrato_corredor": "TEXTO",
    "contrato_vigente": "TEXTO",
    "condicion_contrato": "TEXTO",
}


def test_listado_formato_y_sql(client, fake_db, auth):
    fake_db.total = 1
    fake_db.rows = [FILA]

    response = client.get(URL, headers=auth)
    sql, binds = fake_db.last("all")

    assert response.status_code == 200, response.text
    assert response.json()["total"] == 1
    assert response.json()["data"][0]["cnt_numero"] == FILA["cnt_numero"]
    assert "FROM VW_MONITOREO_CUPOS_CONTRATOS" in sql
    assert "ORDER BY CNT_NUMERO ASC" in sql
    assert binds["min_row"] == 0
    assert binds["max_row"] == 20


def test_filtros_viajan_como_binds(client, fake_db, auth):
    fake_db.total = 1
    malicioso = "X' O"
    response = client.get(
        URL,
        params={
            "especie": malicioso,
            "cosecha": malicioso,
            "pde_codigo": malicioso,
            "cnt_comprador": malicioso,
            "transporte": malicioso,
        },
        headers=auth,
    )
    sql, binds = fake_db.last("all")

    assert response.status_code == 200, response.text
    assert malicioso not in sql
    assert "TRIM(ESPECIE) = :especie" in sql
    assert binds["especie"] == malicioso
    assert "TRIM(COSECHA) = :cosecha" in sql
    assert binds["cosecha"] == malicioso
    assert "TRIM(PDE_CODIGO) = :pde_codigo" in sql
    assert binds["pde_codigo"] == malicioso
    assert "TRIM(CNT_COMPRADOR) = :cnt_comprador" in sql
    assert binds["cnt_comprador"] == malicioso
    assert "TRIM(TRANSPORTE) = :transporte" in sql
    assert binds["transporte"] == malicioso


def test_detalle_existente(client, fake_db, auth):
    fake_db.detail = FILA
    response = client.get(f"{URL}/123", headers=auth)
    sql, binds = fake_db.last("one")

    assert response.status_code == 200, response.text
    assert response.json()["cnt_numero"] == "123"
    assert "WHERE TRIM(CNT_NUMERO) = :item_id" in sql
    assert binds == {"item_id": "123"}


def test_detalle_inexistente_404(client, fake_db, auth):
    fake_db.detail = None
    response = client.get(f"{URL}/999", headers=auth)
    assert response.status_code == 404
    assert response.json() == {"detail": "Not found"}


@pytest.mark.parametrize("valor", ["xxxxxxxxxxxxxxxx", "a b", "1;DROP", "1%27"])
def test_id_invalido_422(client, fake_db, auth, valor):
    assert client.get(f"{URL}/{valor}", headers=auth).status_code == 422
    assert fake_db.calls == []
