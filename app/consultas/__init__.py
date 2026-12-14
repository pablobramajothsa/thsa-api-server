"""Consultas fijas: el SELECT de endpoints que no tienen una vista en la base.

Cada archivo `<nombre>.sql` de esta carpeta es un único SELECT que la API usa como vista en
línea (`ViewSpec(query=...)`, ver app/query.py). Se escribe como una vista: columnas con alias
en mayúsculas (los nombres que publica el endpoint) y esquemas explícitos (`SYSADMIN.TABLA`).

Reglas, que valida ViewSpec al importar el router:
- comentarios sólo en líneas propias que empiecen con `--` (se quitan al leer);
- sin `;`, sin binds (`:x`, `?`) y sólo ASCII: un acento se compara con LIKE 'S%' o similar.

Los filtros, el orden y la paginación los agrega app/query.py por fuera, igual que con una vista.
"""

from functools import cache
from pathlib import Path

_CARPETA = Path(__file__).parent


@cache
def cargar(nombre: str) -> str:
    """Texto de `<nombre>.sql` sin las líneas de comentario."""
    texto = (_CARPETA / f"{nombre}.sql").read_text(encoding="utf-8")
    lineas = [linea.rstrip() for linea in texto.splitlines()]
    return "\n".join(linea for linea in lineas if linea and not linea.lstrip().startswith("--"))
