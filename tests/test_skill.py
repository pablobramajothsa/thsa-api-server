"""La skill thsa-api-server (skill/) tiene que coincidir con el código de la API.

Si este test falla, regenerarla con:
    .venv\\Scripts\\python scripts\\generar_skill.py --instalar
(el hook .githooks/pre-commit lo hace solo en cada commit que toque app/).
"""

import importlib.util
import json
import re
from pathlib import Path

import pytest

from app.routers import VIEW_MODULES

ROOT = Path(__file__).resolve().parent.parent


def _cargar_generador():
    spec = importlib.util.spec_from_file_location(
        "generar_skill", ROOT / "scripts" / "generar_skill.py"
    )
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


@pytest.fixture(scope="module")
def generador():
    return _cargar_generador()


@pytest.fixture(scope="module")
def archivos(generador):
    return generador.generar()


def test_skill_al_dia_con_el_codigo(generador, archivos):
    cambios = generador.diferencias(archivos, generador.DESTINO)
    assert not cambios, (
        "skill/ desactualizada respecto del código: "
        + ", ".join(cambios)
        + ". Ejecutar: .venv\\Scripts\\python scripts\\generar_skill.py --instalar"
    )


def test_frontmatter_valido(archivos):
    texto = archivos["SKILL.md"]
    assert texto.startswith("---\nname: thsa-api-server\n")
    frontmatter = texto.split("\n---", 1)[0]
    assert "description:" in frontmatter
    assert "{{" not in texto, "quedó una marca sin reemplazar"


def test_documenta_todas_las_vistas_publicadas_y_no_los_ejemplos(archivos):
    skill, endpoints = archivos["SKILL.md"], archivos["references/endpoints.md"]
    openapi = json.loads(archivos["references/openapi.json"])
    for modulo in VIEW_MODULES:
        prefijo = modulo.router.prefix
        if getattr(modulo, "EJEMPLO", False):
            assert f"`GET {prefijo}`" not in skill
            assert prefijo not in openapi["paths"]
        else:
            assert f"`GET {prefijo}`" in skill
            assert f"— `{prefijo}`" in endpoints
            assert prefijo in openapi["paths"]
            for campo in modulo.MODEL.model_fields:
                assert f"| `{campo}` |" in endpoints


def test_sin_secretos_en_la_skill(archivos):
    texto = "\n".join(archivos.values())
    assert not re.search(r"(?i)(password|clave|secret)\s*=\s*['\"][^'\"<$]{6,}", texto)
    assert "jdbc:oracle" not in texto
