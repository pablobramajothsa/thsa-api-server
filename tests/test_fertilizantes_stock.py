"""Tests de /v1/fertilizantes-stock (consulta fija FERTI_STOCK).

Lo común a todas las vistas (lista blanca de orden, modelo, token, errores de base)
ya lo cubre tests/test_contratos.py."""

URL = "/v1/fertilizantes-stock"

FILA = {
    "articulo_codigo": "123",
    "articulo": "TEXTO",
    "subrubro": "TEXTO",
    "deposito_codigo": 10,
    "deposito": "TEXTO",
    "stock_kg": 1.5,
    "stock_tn": 1.5,
    "unidad": "TEXTO",
}


def test_listado_formato_y_sql(client, fake_db, auth):
    fake_db.total = 1
    fake_db.rows = [FILA]

    response = client.get(URL, headers=auth)
    sql, binds = fake_db.last("all")

    assert response.status_code == 200, response.text
    assert response.json()["total"] == 1
    assert response.json()["data"][0]["articulo_codigo"] == FILA["articulo_codigo"]
    assert "FROM (SELECT" in sql
    assert "SYSADMIN.VW_FERTI_STOCK" in sql
    assert ") FERTI_STOCK " in sql
    assert "ORDER BY ARTICULO_CODIGO ASC" in sql
    assert binds["min_row"] == 0
    assert binds["max_row"] == 20


def test_filtros_viajan_como_binds(client, fake_db, auth):
    fake_db.total = 1
    malicioso = "X' OR '1'='1"
    response = client.get(
        URL, params={"articulo_codigo": malicioso, "deposito_codigo": 5}, headers=auth
    )
    sql, binds = fake_db.last("all")

    assert response.status_code == 200, response.text
    assert malicioso not in sql
    assert "ARTICULO_CODIGO = :articulo_codigo" in sql
    assert binds["articulo_codigo"] == malicioso
    assert "DEPOSITO_CODIGO = :deposito_codigo" in sql
    assert binds["deposito_codigo"] == 5


def test_no_hay_detalle(client, fake_db, auth):
    assert client.get(f"{URL}/1", headers=auth).status_code == 404
    assert fake_db.calls == []
