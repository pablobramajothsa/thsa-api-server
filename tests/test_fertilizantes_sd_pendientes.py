"""Tests de /v1/fertilizantes-sd-pendientes (consulta fija FERTI_SD_PENDIENTES).

Lo común a todas las vistas (lista blanca de orden, modelo, token, errores de base)
ya lo cubre tests/test_contratos.py."""

from datetime import datetime

URL = "/v1/fertilizantes-sd-pendientes"

FILA = {
    "cliente_codigo": "TEXTO",
    "cliente": "TEXTO",
    "sd_tipo": "TEXTO",
    "sd_numero": "123",
    "sd_fecha": datetime(2024, 1, 15, 10, 30),
    "sd_renglon": 10,
    "articulo_codigo": "TEXTO",
    "articulo": "TEXTO",
    "subrubro": "TEXTO",
    "cantidad_sd": 1.5,
    "pendiente_kg": 1.5,
    "pendiente_tn": 1.5,
    "deposito_codigo": 10,
    "deposito": "TEXTO",
    "origen": "TEXTO",
    "origen_fecha": datetime(2024, 1, 15, 10, 30),
    "vendedor": "TEXTO",
    "comentarios": "TEXTO",
}


def test_listado_formato_y_sql(client, fake_db, auth):
    fake_db.total = 1
    fake_db.rows = [FILA]

    response = client.get(URL, headers=auth)
    sql, binds = fake_db.last("all")

    assert response.status_code == 200, response.text
    assert response.json()["total"] == 1
    assert response.json()["data"][0]["sd_numero"] == FILA["sd_numero"]
    assert "FROM (SELECT" in sql
    assert "SYSADMIN.HIST_COMP_CV_ART_ESTADOS_VW" in sql
    assert ") FERTI_SD_PENDIENTES " in sql
    assert "ORDER BY SD_NUMERO ASC" in sql
    assert binds["min_row"] == 0
    assert binds["max_row"] == 20


def test_filtros_viajan_como_binds(client, fake_db, auth):
    fake_db.total = 1
    malicioso = "X' OR "
    response = client.get(
        URL,
        params={
            "cliente_codigo": malicioso,
            "articulo_codigo": malicioso,
            "deposito_codigo": 5,
            "sd_tipo": malicioso,
        },
        headers=auth,
    )
    sql, binds = fake_db.last("all")

    assert response.status_code == 200, response.text
    assert malicioso not in sql
    assert "CLIENTE_CODIGO = :cliente_codigo" in sql
    assert binds["cliente_codigo"] == malicioso
    assert "ARTICULO_CODIGO = :articulo_codigo" in sql
    assert binds["articulo_codigo"] == malicioso
    assert "DEPOSITO_CODIGO = :deposito_codigo" in sql
    assert binds["deposito_codigo"] == 5
    assert "SD_TIPO = :sd_tipo" in sql
    assert binds["sd_tipo"] == malicioso


def test_rango_de_fechas(client, fake_db, auth):
    fake_db.total = 1
    response = client.get(
        URL, params={"fecha_desde": "2024-01-01", "fecha_hasta": "2024-01-31"}, headers=auth
    )
    sql, _ = fake_db.last("all")

    assert response.status_code == 200, response.text
    assert "SD_FECHA >= :fecha_desde" in sql
    assert "SD_FECHA < :fecha_hasta_excl" in sql


def test_no_hay_detalle(client, fake_db, auth):
    assert client.get(f"{URL}/1", headers=auth).status_code == 404
    assert fake_db.calls == []
