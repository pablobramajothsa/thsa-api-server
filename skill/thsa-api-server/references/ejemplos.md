# Ejemplos de código cliente

Todos leen la URL y las credenciales de variables de entorno (`THSA_API_URL`,
`THSA_API_USER`, `THSA_API_PASSWORD`). El flujo es siempre el mismo: login
form-urlencoded → token → `Authorization: Bearer` → ante `401`, nuevo login.

## Contenido

- Python con el cliente de la skill
- Python con `requests` / `httpx`
- JavaScript / TypeScript (`fetch`, Node 18+ o navegador)
- PowerShell
- curl

---

## Python con el cliente de la skill (recomendado)

Copiar `scripts/thsa_api.py` al proyecto (no tiene dependencias).

```python
from thsa_api import ClienteThsa, ErrorApi

api = ClienteThsa()  # THSA_API_URL / THSA_API_USER / THSA_API_PASSWORD

# Una página
pagina = api.get("/v1/productores", activo="Si", zona="1", limit=50, sort="nombre")
print(pagina["total"], [p["nombre"] for p in pagina["data"]])

# Todas las páginas (respeta limit=100 y el rate limit)
choferes = api.todos("/v1/choferes", zona="1", activo="Si")

# Detalle: None si no existe
planta = api.obtener("/v1/plantas/1")

# Errores
try:
    api.get("/v1/catac", tarifa_codigo=1, sort="no_existe")
except ErrorApi as exc:
    print(exc.status, exc.detalle)  # 422 ...
```

## Python con `requests` (o `httpx`, misma API)

```python
import os
import requests

URL = os.environ["THSA_API_URL"]
session = requests.Session()


def login() -> None:
    r = session.post(
        f"{URL}/v1/auth/token",
        data={  # data= (form), no json=
            "username": os.environ["THSA_API_USER"],
            "password": os.environ["THSA_API_PASSWORD"],
        },
        timeout=30,
    )
    r.raise_for_status()
    session.headers["Authorization"] = f"Bearer {r.json()['access_token']}"


def get(path: str, **params):
    r = session.get(f"{URL}{path}", params=params, timeout=30)
    if r.status_code == 401:  # token vencido
        login()
        r = session.get(f"{URL}{path}", params=params, timeout=30)
    r.raise_for_status()
    return r.json()


login()
tarifas = get(
    "/v1/catac",
    tarifa_codigo=1,
    kilometros=100,
    fecha_desde="2023-01-01",
    sort="fecha_vigencia_desde",
    order="desc",
)
```

## JavaScript / TypeScript (`fetch`)

En el navegador, el origen de la página tiene que estar en `CORS_ORIGINS` de la API. No
guardar la contraseña en el frontend: lo habitual es que el backend del sistema consumidor
haga el login y exponga solo lo necesario.

```js
const URL = process.env.THSA_API_URL;
let token = null;

async function login() {
  const r = await fetch(`${URL}/v1/auth/token`, {
    method: "POST",
    body: new URLSearchParams({              // form-urlencoded, no JSON
      username: process.env.THSA_API_USER,
      password: process.env.THSA_API_PASSWORD,
    }),
  });
  if (!r.ok) throw new Error(`login ${r.status}`);
  token = (await r.json()).access_token;
}

async function get(path, params = {}) {
  if (!token) await login();
  const url = `${URL}${path}?${new URLSearchParams(params)}`;
  let r = await fetch(url, { headers: { Authorization: `Bearer ${token}` } });
  if (r.status === 401) {                    // token vencido
    await login();
    r = await fetch(url, { headers: { Authorization: `Bearer ${token}` } });
  }
  if (!r.ok) throw new Error(`${r.status} ${await r.text()}`);
  return r.json();
}

async function todos(path, filtros = {}) {   // recorre todas las páginas
  const filas = [];
  for (let page = 1; ; page++) {
    const { data, total } = await get(path, { ...filtros, page, limit: 100 });
    filas.push(...data);
    if (data.length === 0 || filas.length >= total) return filas;
  }
}

const distancias = await get("/v1/campos-plantas-distancias/100006");
```

## PowerShell

```powershell
$url = $env:THSA_API_URL
$login = Invoke-RestMethod -Method Post "$url/v1/auth/token" `
    -Body @{ username = $env:THSA_API_USER; password = $env:THSA_API_PASSWORD }
$h = @{ Authorization = "Bearer $($login.access_token)" }

$plantas = Invoke-RestMethod "$url/v1/plantas?pla_inactivo=No&limit=100" -Headers $h
$plantas.data | Select-Object pla_planta, pla_descripcion
```

`-Body` con un hashtable en un `POST` se envía como form-urlencoded, que es lo que espera
el login.

## curl

```bash
TOKEN=$(curl -s -X POST "$THSA_API_URL/v1/auth/token" \
  --data-urlencode "username=$THSA_API_USER" \
  --data-urlencode "password=$THSA_API_PASSWORD" | python -c "import sys,json;print(json.load(sys.stdin)['access_token'])")

curl -s -H "Authorization: Bearer $TOKEN" "$THSA_API_URL/v1/choferes?zona=1&activo=Si&limit=5"
```
