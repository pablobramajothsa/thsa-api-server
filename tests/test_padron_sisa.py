"""Tests de /v1/padron-sisa (vista IA_PADRON_SISA).

Lo común a todas las vistas (lista blanca de orden, modelo, token, errores de base)
ya lo cubre tests/test_contratos.py."""

from datetime import datetime

import pytest

URL = "/v1/padron-sisa"

FILA = {
    "cuit": 1,
    "razon_social": "TEXTO",
    "estado_cuit": 10,
    "fecha_vigencia_estado": datetime(2024, 1, 15, 10, 30),
    "fecha_notif_dfe_estado": datetime(2024, 1, 15, 10, 30),
    "fecha_actualizacion_cbu": datetime(2024, 1, 15, 10, 30),
    "codigo_categoria": 10,
    "categoria": "TEXTO",
    "situacion_categoria": "TE",
    "fecha_vigencia_categoria": datetime(2024, 1, 15, 10, 30),
    "fecha_notif_dfe_categoria": datetime(2024, 1, 15, 10, 30),
    "observaciones": "TEXTO",
    "fecha_generacion": datetime(2024, 1, 15, 10, 30),
    "fecha_control": datetime(2024, 1, 15, 10, 30),
    "fecha_cambio": datetime(2024, 1, 15, 10, 30),
    "tipo_entidad": 10,
    "codigo_entidad": "TEXTO",
    "consumo_propio": "TE",
}


def test_listado_formato_y_sql(client, fake_db, auth):
    fake_db.total = 1
    fake_db.rows = [FILA]

    response = client.get(URL, headers=auth)
    sql, binds = fake_db.last("all")

    assert response.status_code == 200, response.text
    assert response.json()["total"] == 1
    assert response.json()["data"][0]["cuit"] == FILA["cuit"]
    assert "FROM IA_PADRON_SISA" in sql
    assert "ORDER BY CUIT ASC" in sql
    assert binds["min_row"] == 0
    assert binds["max_row"] == 20


def test_filtros_viajan_como_binds(client, fake_db, auth):
    fake_db.total = 1
    malicioso = "X'"
    response = client.get(
        URL,
        params={
            "cuit": 5,
            "codigo_entidad": malicioso,
            "codigo_categoria": 5,
            "situacion_categoria": malicioso,
            "estado_cuit": 5,
        },
        headers=auth,
    )
    sql, binds = fake_db.last("all")

    assert response.status_code == 200, response.text
    assert malicioso not in sql
    assert "CUIT = :cuit" in sql
    assert binds["cuit"] == 5
    assert "TRIM(CODIGO_ENTIDAD) = :codigo_entidad" in sql
    assert binds["codigo_entidad"] == malicioso
    assert "CODIGO_CATEGORIA = :codigo_categoria" in sql
    assert binds["codigo_categoria"] == 5
    assert "TRIM(SITUACION_CATEGORIA) = :situacion_categoria" in sql
    assert binds["situacion_categoria"] == malicioso
    assert "ESTADO_CUIT = :estado_cuit" in sql
    assert binds["estado_cuit"] == 5


def test_detalle_devuelve_todas_las_filas(client, fake_db, auth):
    fake_db.rows = [FILA]
    response = client.get(f"{URL}/1", headers=auth)
    sql, binds = fake_db.last("all")

    assert response.status_code == 200, response.text
    assert len(response.json()) == 1
    assert "WHERE CUIT = :item_id" in sql
    assert binds == {"item_id": 1}


def test_detalle_inexistente_404(client, fake_db, auth):
    fake_db.rows = []
    response = client.get(f"{URL}/999", headers=auth)
    assert response.status_code == 404
    assert response.json() == {"detail": "Not found"}


@pytest.mark.parametrize("valor", ["0", "-1", "abc", "1.5"])
def test_id_invalido_422(client, fake_db, auth, valor):
    assert client.get(f"{URL}/{valor}", headers=auth).status_code == 422
    assert fake_db.calls == []
