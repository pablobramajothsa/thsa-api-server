"""Cliente mínimo de la THSA API Server (solo librería estándar, Python 3.8+).

Copiar este archivo al proyecto que consume la API. Credenciales por variables de entorno:

    THSA_API_URL=http://192.168.16.39:8002
    THSA_API_USER=<usuario de la API>
    THSA_API_PASSWORD=<contraseña>

Uso como librería:

    from thsa_api import ClienteThsa

    api = ClienteThsa()                                   # toma las variables de entorno
    pagina = api.get("/v1/choferes", zona="1", activo="Si", limit=100)
    for chofer in api.iterar("/v1/choferes", zona="1"):   # todas las páginas
        ...
    planta = api.get("/v1/plantas/1")                     # detalle (404 -> None con obtener)
    planta = api.obtener("/v1/plantas/1")

Uso por consola (imprime JSON):

    python thsa_api.py /v1/plantas pla_inactivo=No
    python thsa_api.py /v1/choferes zona=1 --todo        # todas las páginas
"""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Iterator
from typing import Any

LIMITE_MAXIMO = 100


class ErrorApi(Exception):
    def __init__(self, status: int, detalle: Any, request_id: str | None = None) -> None:
        super().__init__(
            f"HTTP {status}: {detalle}" + (f" (request_id {request_id})" if request_id else "")
        )
        self.status = status
        self.detalle = detalle
        self.request_id = request_id


class ClienteThsa:
    def __init__(
        self,
        url: str | None = None,
        usuario: str | None = None,
        clave: str | None = None,
        timeout: float = 60.0,
        reintentos_429: int = 3,
    ) -> None:
        self.url = (url or os.environ.get("THSA_API_URL") or "http://192.168.16.39:8002").rstrip(
            "/"
        )
        self.usuario = usuario or os.environ.get("THSA_API_USER")
        self.clave = clave or os.environ.get("THSA_API_PASSWORD")
        if not self.usuario or not self.clave:
            raise ValueError("Faltan THSA_API_USER / THSA_API_PASSWORD (o usuario/clave)")
        # Hay vistas lentas (compras pendientes, monitoreo de cupos): un request hace dos
        # consultas y el servidor permite hasta 15 s cada una, así que el timeout es holgado.
        self.timeout = timeout
        self.reintentos_429 = reintentos_429
        self._token: str | None = None
        self._vence = 0.0

    # --- autenticación ------------------------------------------------------------

    def login(self) -> None:
        cuerpo = urllib.parse.urlencode({"username": self.usuario, "password": self.clave}).encode()
        req = urllib.request.Request(  # noqa: S310 - URL http(s) configurada por el usuario
            f"{self.url}/v1/auth/token",
            data=cuerpo,
            method="POST",
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        datos = self._enviar(req)
        self._token = datos["access_token"]
        # Se renueva un minuto antes de que venza.
        self._vence = time.monotonic() + int(datos.get("expires_in", 1800)) - 60

    def _token_vigente(self) -> str:
        if not self._token or time.monotonic() >= self._vence:
            self.login()
        if self._token is None:
            raise ErrorApi(401, "no se obtuvo token")
        return self._token

    # --- requests -----------------------------------------------------------------

    def get(self, ruta: str, **params: Any) -> Any:
        """GET con token. Lanza ErrorApi si la respuesta no es 2xx."""
        query = {k: v for k, v in params.items() if v is not None}
        url = f"{self.url}{ruta}" + (f"?{urllib.parse.urlencode(query)}" if query else "")
        for intento in range(2):
            req = urllib.request.Request(  # noqa: S310
                url, headers={"Authorization": f"Bearer {self._token_vigente()}"}
            )
            try:
                return self._enviar(req)
            except ErrorApi as exc:
                if exc.status == 401 and intento == 0:
                    self._token = None  # token vencido o revocado: login y un reintento
                    continue
                raise
        raise AssertionError("inalcanzable")

    def obtener(self, ruta: str) -> Any | None:
        """Detalle: devuelve None si no existe (404)."""
        try:
            return self.get(ruta)
        except ErrorApi as exc:
            if exc.status == 404:
                return None
            raise

    def iterar(self, ruta: str, **filtros: Any) -> Iterator[dict[str, Any]]:
        """Recorre todas las páginas de un listado y devuelve fila por fila."""
        filtros.setdefault("limit", LIMITE_MAXIMO)
        pagina, vistas = 1, 0
        while True:
            respuesta = self.get(ruta, page=pagina, **filtros)
            filas = respuesta["data"]
            yield from filas
            vistas += len(filas)
            if not filas or vistas >= respuesta["total"]:
                return
            pagina += 1

    def todos(self, ruta: str, **filtros: Any) -> list[dict[str, Any]]:
        return list(self.iterar(ruta, **filtros))

    def _enviar(self, req: urllib.request.Request) -> Any:
        for intento in range(self.reintentos_429 + 1):
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:  # noqa: S310 - URL configurada por el usuario
                    return json.loads(resp.read().decode("utf-8"))
            except urllib.error.HTTPError as exc:
                cuerpo = exc.read().decode("utf-8", "replace")
                try:
                    datos = json.loads(cuerpo)
                except ValueError:
                    datos = {"detail": cuerpo}
                if exc.code == 429 and intento < self.reintentos_429:
                    time.sleep(int(exc.headers.get("Retry-After", "5")))
                    continue
                detalle = datos.get("detail", datos) if isinstance(datos, dict) else datos
                request_id = datos.get("request_id") if isinstance(datos, dict) else None
                raise ErrorApi(exc.code, detalle, request_id) from None
        raise AssertionError("inalcanzable")


def _main(argv: list[str]) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    ruta, resto = argv[0], argv[1:]
    todo = "--todo" in resto
    params = dict(p.split("=", 1) for p in resto if "=" in p)
    api = ClienteThsa()
    resultado = api.todos(ruta, **params) if todo else api.get(ruta, **params)
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(_main(sys.argv[1:]))
