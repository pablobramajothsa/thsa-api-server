"""Genera la skill de Claude `thsa-api-server` a partir del código de la API.

La skill documenta cómo conectarse y todos los endpoints publicados (parámetros, filtros,
orden, detalle, campos y notas de cada vista). Se genera desde:

    skill_fuente/SKILL.md          texto fijo, con marcas {{ENDPOINTS}} y {{VERSION}}
    skill_fuente/**                otros archivos fijos (ejemplos, cliente Python)
    app/routers/__init__.py        VIEW_MODULES: qué vistas están publicadas
    app/routers/<recurso>.py       SPEC, MODEL y el docstring (notas de la vista)
    OpenAPI de la app              parámetros con tipos, límites y valores permitidos

Uso (desde la carpeta del proyecto):

    .venv\\Scripts\\python scripts\\generar_skill.py              # regenera skill/thsa-api-server
    .venv\\Scripts\\python scripts\\generar_skill.py --instalar   # y la copia a ~/.claude/skills
    .venv\\Scripts\\python scripts\\generar_skill.py --verificar  # exit 1 si está desactualizada

Se ejecuta solo: al crear una API con scripts/new_api.py y en cada commit que toque app/
(hook .githooks/pre-commit). tests/test_skill.py falla si quedó desactualizada.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import logging
import re
import sys
import types
import typing
from datetime import date, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

NOMBRE = "thsa-api-server"
FUENTE = ROOT / "skill_fuente"
DESTINO = ROOT / "skill" / NOMBRE
INSTALADA = Path.home() / ".claude" / "skills" / NOMBRE
AVISO = (
    "<!-- Generado por scripts/generar_skill.py desde el código de thsa-api-server. "
    "No editar a mano: editar skill_fuente/ o app/routers/ y regenerar. -->"
)
PARAMS_COMUNES = {"page", "limit", "sort", "order"}


# --- Lectura de la app ------------------------------------------------------------


class _SinBase:
    """La app se construye solo para leer sus rutas: nunca consulta la base."""

    def fetch_all(self, sql: str, binds: Any) -> list[Any]:
        return []

    def fetch_one(self, sql: str, binds: Any) -> None:
        return None

    def scalar(self, sql: str, binds: Any) -> int:
        return 0

    def close(self) -> None:
        pass


def leer_app() -> tuple[list[types.ModuleType], dict[str, Any]]:
    from app.config import Settings
    from app.main import create_app
    from app.routers import VIEW_MODULES
    from app.users import UserStore

    settings = Settings(
        _env_file=None, env="test", log_level="ERROR", jwt_secret="x" * 40, users_file="-"
    )
    logging.disable(logging.WARNING)
    try:
        app = create_app(settings, database=_SinBase(), users=UserStore(ROOT / "__sin_usuarios__"))
        spec = app.openapi()
    finally:
        logging.disable(logging.NOTSET)
    modulos = [m for m in VIEW_MODULES if not getattr(m, "EJEMPLO", False)]
    return modulos, spec


# --- Notas de cada vista (docstring del router) -----------------------------------


def _parrafos(texto: str) -> list[str]:
    return [p.strip("\n") for p in re.split(r"\n\s*\n", texto.strip()) if p.strip()]


def leer_docstring(modulo: types.ModuleType, prefijos: dict[str, str]) -> tuple[str, list[str]]:
    """(descripción corta, párrafos de notas) a partir del docstring del router."""
    parrafos = _parrafos(modulo.__doc__ or "")[1:]  # el primero es "Vista X."
    parrafos = [p for p in parrafos if not p.startswith("Estructura relevada:")]
    descripcion = ""
    # La descripción es el primer párrafo de texto corrido (no una lista ni la fecha).
    if parrafos and not parrafos[0].startswith(("-", "Relevada", "ATENCI")):
        descripcion = " ".join(linea.strip() for linea in parrafos.pop(0).splitlines())
    notas = []
    for p in parrafos:
        lineas = p.splitlines()
        if lineas and lineas[0].startswith("Relevada el"):
            lineas = lineas[1:]
        texto = "\n".join(lineas).strip()
        # Las referencias a otros routers se muestran como su endpoint.
        texto = re.sub(r"app/routers/(\w+)\.py", lambda m: f"`{prefijos.get(m[1], m[0])}`", texto)
        if texto:
            notas.append(texto)
    return descripcion, notas


# --- Descripción de parámetros y campos ------------------------------------------


def _esquema(param: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    """(esquema sin la alternativa null, admite null)."""
    schema = param.get("schema", {})
    if "anyOf" in schema:
        no_nulos = [s for s in schema["anyOf"] if s.get("type") != "null"]
        base = dict(no_nulos[0]) if no_nulos else {}
        for clave in ("default", "description"):
            if clave in schema:
                base.setdefault(clave, schema[clave])
        return base, len(no_nulos) < len(schema["anyOf"])
    return schema, False


def _tipo(schema: dict[str, Any]) -> str:
    if schema.get("format") == "date":
        return "fecha `AAAA-MM-DD`"
    return {"string": "texto", "integer": "entero", "number": "número", "boolean": "booleano"}.get(
        schema.get("type", ""), schema.get("type", "?")
    )


def _restricciones(schema: dict[str, Any]) -> str:
    partes = []
    if "enum" in schema:
        valores = [
            f"`{v}`" + (" (default)" if v == schema.get("default") else "") for v in schema["enum"]
        ]
        return ", ".join(valores)
    if "minLength" in schema or "maxLength" in schema:
        partes.append(f"{schema.get('minLength', 0)} a {schema.get('maxLength', '…')} caracteres")
    if schema.get("pattern") == "^[A-Za-z0-9]+$":
        partes.append("solo letras y números")
    elif "pattern" in schema:
        partes.append(f"formato `{schema['pattern']}`")
    if "minimum" in schema:
        partes.append(f"≥ {schema['minimum']}")
    if "maximum" in schema:
        partes.append(f"≤ {schema['maximum']}")
    if "default" in schema and schema["default"] is not None:
        partes.append(f"default `{schema['default']}`")
    return ", ".join(partes)


def _celda(texto: str) -> str:
    return texto.replace("|", "\\|").replace("\n", " ")


def tabla_parametros(params: list[dict[str, Any]]) -> list[str]:
    lineas = ["| Parámetro | Tipo | Valores / límites | Descripción |", "|---|---|---|---|"]
    for p in params:
        schema, _ = _esquema(p)
        desc = p.get("description") or schema.get("description") or ""
        if p["name"] == "sort":
            desc = desc or "Columna de orden"
        elif p["name"] == "order":
            desc = desc or "Dirección del orden"
        elif p["name"] not in PARAMS_COMUNES and not desc:
            desc = "Igualdad exacta"
        valores = _celda(_restricciones(schema))
        lineas.append(f"| `{p['name']}` | {_tipo(schema)} | {valores} | {_celda(desc)} |")
    return lineas


def _tipo_campo(anotacion: Any) -> str:
    nulo = False
    if typing.get_origin(anotacion) in (typing.Union, types.UnionType):
        args = [a for a in typing.get_args(anotacion) if a is not type(None)]
        nulo = len(args) < len(typing.get_args(anotacion))
        anotacion = args[0] if args else anotacion
    nombre = {
        int: "entero",
        float: "número",
        str: "texto",
        bool: "booleano",
        datetime: "fecha y hora (ISO 8601)",
        date: "fecha (ISO 8601)",
    }.get(anotacion, getattr(anotacion, "__name__", str(anotacion)))
    return f"{nombre} o null" if nulo else nombre


def _filtros(params: list[dict[str, Any]]) -> list[str]:
    return [p["name"] for p in params if p["in"] == "query" and p["name"] not in PARAMS_COMUNES]


# --- Armado de la skill -------------------------------------------------------------


def _ancla(texto: str) -> str:
    return re.sub(r"[^a-z0-9 -]", "", texto.lower()).strip().replace(" ", "-")


def generar_recurso(modulo, spec, prefijos) -> tuple[str, list[str]]:
    """(fila de la tabla de SKILL.md, sección de references/endpoints.md)."""
    prefijo = modulo.router.prefix
    spec_vista = modulo.SPEC
    vista = f"{spec_vista.schema}.{spec_vista.view}" if spec_vista.schema else spec_vista.view
    # Una consulta fija (ViewSpec.query) no es una vista de la base.
    origen = "Consulta propia de la API" if spec_vista.query else f"Vista `{vista}`"
    descripcion, notas = leer_docstring(modulo, prefijos)
    titulo = descripcion.rstrip(".") or modulo.SPEC.view
    # Las notas que empiezan con ATENCIÓN se destacan en la tabla principal.
    advertencia = any("ATENCIÓN" in n for n in notas)

    listado = spec["paths"][prefijo]["get"]
    params = listado.get("parameters", [])
    detalle_ruta = next(
        (
            r
            for r in spec["paths"]
            if r.startswith(prefijo + "/{") and r.count("/") == prefijo.count("/") + 1
        ),
        None,
    )

    s = [
        f"## {titulo} — `{prefijo}`",
        "",
        f"{origen}." + (f" {descripcion}" if descripcion else ""),
        "",
    ]
    if notas:
        s += ["**Notas**", ""] + [n if n.startswith("-") else f"- {n}" for n in notas] + [""]
    s += [f"### `GET {prefijo}` — listado paginado", "", *tabla_parametros(params), ""]

    detalle_txt = "sin detalle (consultar con filtros)"
    if detalle_ruta:
        op = spec["paths"][detalle_ruta]["get"]
        path_param = next(p for p in op["parameters"] if p["in"] == "path")
        respuesta = op["responses"]["200"]["content"]["application/json"]["schema"]
        es_lista = respuesta.get("type") == "array"
        schema, _ = _esquema(path_param)
        devuelve = (
            "una **lista** con todas las filas de ese valor"
            if es_lista
            else "**un objeto** (una fila)"
        )
        s += [
            f"### `GET {detalle_ruta}` — detalle",
            "",
            f"`{path_param['name']}`: {_tipo(schema)}, {_restricciones(schema)}. "
            f"Devuelve {devuelve}; `404` si no existe.",
            "",
        ]
        tramo = detalle_ruta[len(prefijo) :]
        detalle_txt = f"`{tramo}` → {'lista' if es_lista else 'objeto'}"

    s += ["### Campos de cada fila", "", "| Campo | Tipo |", "|---|---|"]
    for nombre, campo in modulo.MODEL.model_fields.items():
        s.append(f"| `{nombre}` | {_tipo_campo(campo.annotation)} |")
    s.append("")

    filtros = _filtros(params)
    fila = (
        f"| `GET {prefijo}` | {_celda(titulo)}"
        f"{' **(⚠ ver notas: no usar sin leerlas)**' if advertencia else ''} | "
        f"{', '.join(f'`{f}`' for f in filtros) or '—'} | {detalle_txt} |"
    )
    return fila, s


def _referencias(obj: Any, encontradas: set[str]) -> None:
    if isinstance(obj, dict):
        ref = obj.get("$ref")
        if isinstance(ref, str) and ref.startswith("#/components/schemas/"):
            encontradas.add(ref.rsplit("/", 1)[-1])
        for v in obj.values():
            _referencias(v, encontradas)
    elif isinstance(obj, list):
        for v in obj:
            _referencias(v, encontradas)


def openapi_publicado(spec: dict[str, Any], prefijos: list[str]) -> dict[str, Any]:
    """OpenAPI solo con login y las vistas publicadas (sin los ejemplos)."""
    paths = {
        r: op
        for r, op in spec["paths"].items()
        if r == "/v1/auth/token" or any(r == p or r.startswith(p + "/") for p in prefijos)
    }
    esquemas = spec.get("components", {}).get("schemas", {})
    usados: set[str] = set()
    _referencias(paths, usados)
    pendientes = list(usados)
    while pendientes:
        nombre = pendientes.pop()
        nuevas: set[str] = set()
        _referencias(esquemas.get(nombre, {}), nuevas)
        for n in nuevas - usados:
            usados.add(n)
            pendientes.append(n)
    componentes = dict(spec.get("components", {}))
    componentes["schemas"] = {k: v for k, v in esquemas.items() if k in usados}
    return {**spec, "paths": paths, "components": componentes}


def generar() -> dict[str, str]:
    """Contenido de cada archivo de la skill: {ruta relativa: texto}."""
    modulos, spec = leer_app()
    prefijos = {m.__name__.rsplit(".", 1)[-1]: m.router.prefix for m in modulos}

    filas, secciones, indice = [], [], []
    for modulo in modulos:
        fila, seccion = generar_recurso(modulo, spec, prefijos)
        filas.append(fila)
        secciones.append(seccion)
        indice.append(f"- [{seccion[0][3:]}](#{_ancla(seccion[0][3:])})")

    tabla = [
        "| Listado | Contenido | Filtros | Detalle |",
        "|---|---|---|---|",
        *filas,
    ]
    version = f"Recursos publicados: {len(modulos)} · versión de la API {spec['info']['version']}."
    plantilla = (FUENTE / "SKILL.md").read_text(encoding="utf-8")
    cuerpo = plantilla.replace("{{ENDPOINTS}}", "\n".join(tabla)).replace("{{VERSION}}", version)
    fin_frontmatter = cuerpo.index("\n---", 3) + len("\n---")
    skill_md = cuerpo[:fin_frontmatter] + "\n\n" + AVISO + cuerpo[fin_frontmatter:]

    endpoints = [
        "# Endpoints de la THSA API Server",
        "",
        AVISO,
        "",
        "Todos requieren `Authorization: Bearer <token>` (ver SKILL.md). Los listados responden",
        '`{"page", "limit", "total", "data"}`; `data` es una lista de filas con los campos de la',
        "tabla de cada recurso.",
        "",
        "## Contenido",
        "",
        *indice,
        "",
    ]
    for seccion in secciones:
        endpoints += ["---", "", *seccion]

    archivos = {
        "SKILL.md": skill_md,
        "references/endpoints.md": "\n".join(endpoints).rstrip() + "\n",
        "references/openapi.json": json.dumps(
            openapi_publicado(spec, list(prefijos.values())), ensure_ascii=False, indent=2
        )
        + "\n",
    }
    for ruta in sorted(FUENTE.rglob("*")):
        rel = ruta.relative_to(FUENTE).as_posix()
        if ruta.is_file() and rel != "SKILL.md" and "__pycache__" not in rel:
            archivos[rel] = ruta.read_text(encoding="utf-8")
    return archivos


# --- Escritura, verificación e instalación -----------------------------------------


def _normalizar(texto: str) -> str:
    return texto.replace("\r\n", "\n")


def escribir(archivos: dict[str, str], destino: Path) -> None:
    """Sobrescribe los archivos y borra solo los que sobran.

    No se borra la carpeta entera: el proyecto está en una carpeta sincronizada (OneDrive /
    SharePoint) que bloquea por un momento las carpetas recién modificadas.
    """
    skill_md = destino / "SKILL.md"
    # Si en el destino hay otra skill con ese nombre de carpeta, no se pisa.
    if skill_md.exists() and f"name: {NOMBRE}" not in skill_md.read_text(encoding="utf-8"):
        raise SystemExit(f"{destino} tiene otra skill (no {NOMBRE}): no se toca")
    for rel, texto in archivos.items():
        ruta = destino / rel
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(texto, encoding="utf-8", newline="\n")
    for ruta in sorted(destino.rglob("*"), reverse=True):
        rel = ruta.relative_to(destino).as_posix()
        if ruta.is_file() and rel not in archivos:
            ruta.unlink()
        elif ruta.is_dir() and not any(ruta.iterdir()):
            with contextlib.suppress(OSError):
                ruta.rmdir()


def diferencias(archivos: dict[str, str], destino: Path) -> list[str]:
    actuales = (
        {
            p.relative_to(destino).as_posix(): p
            for p in destino.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts
        }
        if destino.exists()
        else {}
    )
    cambios = [f"falta {r}" for r in archivos if r not in actuales]
    cambios += [f"sobra {r}" for r in actuales if r not in archivos]
    cambios += [
        f"cambió {r}"
        for r, texto in archivos.items()
        if r in actuales
        and _normalizar(actuales[r].read_text(encoding="utf-8")) != _normalizar(texto)
    ]
    return cambios


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--instalar", action="store_true", help=f"copiar también a {INSTALADA}")
    parser.add_argument(
        "--verificar", action="store_true", help="solo comprobar que skill/ esté al día"
    )
    args = parser.parse_args(argv)

    archivos = generar()
    if args.verificar:
        cambios = diferencias(archivos, DESTINO)
        if cambios:
            print("La skill está desactualizada:", *cambios, sep="\n  ")
            print("Regenerar con: .venv\\Scripts\\python scripts\\generar_skill.py --instalar")
            return 1
        print("La skill está al día.")
        return 0

    cambios = diferencias(archivos, DESTINO)
    escribir(archivos, DESTINO)
    print(f"Skill generada en {DESTINO.relative_to(ROOT)} ({len(archivos)} archivos)")
    for c in cambios:
        print(f"  {c}")
    if args.instalar:
        escribir(archivos, INSTALADA)
        print(f"Skill instalada en {INSTALADA}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
