"""Tests de /v1/fertilizantes-pendiente-recibir (consulta fija FERTI_PEND_RECIBIR).

Lo común a todas las vistas (lista blanca de orden, modelo, token, errores de base)
ya lo cubre tests/test_contratos.py."""

from datetime import datetime

URL = "/v1/fertilizantes-pendiente-recibir"

FILA = {
    "comprobante_tipo": "TEXTO",
    "comprobante": "123",
    "fecha": datetime(2024, 1, 15, 10, 30),
    "renglon": 10,
    "proveedor_codigo": "TEXTO",
    "proveedor": "TEXTO",
    "articulo_codigo": "TEXTO",
    "articulo": "TEXTO",
    "subrubro": "TEXTO",
    "deposito_codigo": 10,
    "deposito": "TEXTO",
    "cantidad": 1.5,
    "pendiente_kg": 1.5,
    "pendiente_tn": 1.5,
    "precio_unitario": 1.5,
    "importe_pendiente": 1.5,
    "moneda": "T",
    "condicion_compra": "TEXTO",
    "fecha_vencimiento_pago": datetime(2024, 1, 15, 10, 30),
    "localidad_entrega": "TEXTO",
    "comentarios": "TEXTO",
}


def test_listado_formato_y_sql(client, fake_db, auth):
    fake_db.total = 1
    fake_db.rows = [FILA]

    response = client.get(URL, headers=auth)
    sql, binds = fake_db.last("all")

    assert response.status_code == 200, response.text
    assert response.json()["total"] == 1
    assert response.json()["data"][0]["comprobante"] == FILA["comprobante"]
    assert "FROM (SELECT" in sql
    assert "SYSADMIN.HISTORICO_COMP_CV_ARTICULOS" in sql
    assert ") FERTI_PEND_RECIBIR " in sql
    assert "ORDER BY COMPROBANTE ASC" in sql
    assert binds["min_row"] == 0
    assert binds["max_row"] == 20


def test_filtros_viajan_como_binds(client, fake_db, auth):
    fake_db.total = 1
    malicioso = "X' OR "
    response = client.get(
        URL,
        params={
            "proveedor_codigo": malicioso,
            "articulo_codigo": malicioso,
            "deposito_codigo": 5,
            "comprobante_tipo": malicioso,
        },
        headers=auth,
    )
    sql, binds = fake_db.last("all")

    assert response.status_code == 200, response.text
    assert malicioso not in sql
    assert "PROVEEDOR_CODIGO = :proveedor_codigo" in sql
    assert binds["proveedor_codigo"] == malicioso
    assert "ARTICULO_CODIGO = :articulo_codigo" in sql
    assert binds["articulo_codigo"] == malicioso
    assert "DEPOSITO_CODIGO = :deposito_codigo" in sql
    assert binds["deposito_codigo"] == 5
    assert "COMPROBANTE_TIPO = :comprobante_tipo" in sql
    assert binds["comprobante_tipo"] == malicioso


def test_rango_de_fechas(client, fake_db, auth):
    fake_db.total = 1
    response = client.get(
        URL, params={"fecha_desde": "2024-01-01", "fecha_hasta": "2024-01-31"}, headers=auth
    )
    sql, _ = fake_db.last("all")

    assert response.status_code == 200, response.text
    assert "FECHA >= :fecha_desde" in sql
    assert "FECHA < :fecha_hasta_excl" in sql


def test_no_hay_detalle(client, fake_db, auth):
    assert client.get(f"{URL}/1", headers=auth).status_code == 404
    assert fake_db.calls == []
