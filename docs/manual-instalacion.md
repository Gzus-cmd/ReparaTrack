# Manual de instalación — ReparaTrack

**Proyecto:** Sistema de Trazabilidad de Soporte Técnico (TerabyteRS)
**Repositorio:** https://github.com/Gzus-cmd/ReparaTrack
**Stack:** Python 3.11+ · FastAPI · SQLAlchemy 2 · SQLite · Astro · pytest

## 1. Requisitos

| Componente | Versión mínima | Uso |
|---|---|---|
| Python | 3.11 (la CI usa 3.14) | Backend, pruebas y scripts |
| pip | Incluido con Python | Dependencias |
| Node.js | 18 | Frontend Astro |
| Git | 2.30 | Clonar el repositorio |
| Docker | Opcional | API httpbin para el laboratorio de JMeter |

## 2. Clonar el repositorio

```bash
git clone https://github.com/Gzus-cmd/ReparaTrack.git
cd ReparaTrack
```

También se puede clonar por SSH:

```bash
git clone git@github.com:Gzus-cmd/ReparaTrack.git
```

## 3. Instalar el backend

```powershell
# Crear y activar el entorno virtual
py -m venv .venv
.\.venv\Scripts\Activate.ps1        # Windows PowerShell
# source .venv/bin/activate          # Linux / macOS

# Dependencias
py -m pip install --upgrade pip
py -m pip install fastapi sqlalchemy jinja2 uvicorn pytest pytest-cov httpx ruff argon2-cffi cryptography
```

`argon2-cffi` y `cryptography` son necesarios para el módulo de cifrado de expedientes
(`app/security/crypto.py`). Sin ellos, la suite de pruebas falla al importar.

## 4. Inicializar la base de datos

La aplicación crea el esquema al arrancar y siembra los maestros base de forma idempotente.
Para cargar los datos de demostración (18 servicios que cubren los 10 estados):

```powershell
py -m app.db.seed_demo
```

La base queda en `reparatrack.db` (SQLite). Para empezar de cero, detenga el servidor y elimine
ese archivo; el siguiente arranque lo recrea.

## 5. Ejecutar el sistema

```powershell
py -m uvicorn app.main:app --reload
```

- Interfaz web: <http://127.0.0.1:8000/>
- Documentación interactiva de la API: <http://127.0.0.1:8000/docs>
- Salud del servicio: <http://127.0.0.1:8000/api/v1/health>

## 6. Ejecutar el frontend Astro (opcional)

La interfaz institucional se sirve desde `frontend/`:

```powershell
cd frontend
npm install
npm run dev
```

Para generar la versión de producción: `npm run build`.

## 7. Verificar la instalación

```powershell
py -m pytest -q                     # 511 pruebas + cobertura
py -m ruff check .                  # lint
py -m ruff format --check .         # formato
```

Resultado esperado al cierre: **511 pruebas aprobadas** y **96.00 % de cobertura de ramas**
(umbral 80 %).

## 8. Variables de entorno

| Variable | Valor por defecto | Efecto |
|---|---|---|
| `DATABASE_URL` | `sqlite+pysqlite:///./reparatrack.db` | Cadena de conexión |
| `WARRANTY_DAYS` | `90` | Días de garantía |
| `ABANDONMENT_DAYS` | `180` | Días para marcar abandono estando listo |
| `APPROVAL_DAYS` | `30` | Días sin respuesta del cliente |
| `RT_PASSPHRASE` | — | Frase para cifrar/descifrar expedientes |

## 9. Integración continua

El flujo `.github/workflows/ci.yml` se ejecuta en cada `push` y `pull_request`:

1. `ruff check .`
2. `ruff format --check .`
3. `pytest tests/unit -q --no-cov`
4. `pytest tests/integration -q --no-cov`
5. `pytest --cov=app --cov-branch --cov-fail-under=80 -q`

## 10. Problemas frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| `ModuleNotFoundError: argon2` | Falta la dependencia de cifrado | `py -m pip install argon2-cffi cryptography` |
| `ModuleNotFoundError: cryptography` | Ídem | Ídem |
| El puerto 8000 está ocupado | Otro proceso lo usa | `--port 8001` |
| La base no refleja cambios | Se está usando otra ruta | Revisar `DATABASE_URL` |
| `npm` no reconocido | Node.js no instalado | Instalar Node 18+ |
| Las pruebas fallan por cobertura | Se ejecutó un subconjunto | Ejecutar `py -m pytest -q` completo |

## 11. Documentación relacionada

- Diseño y decisiones: `sdd/00-constitucion.md`, `01-spec.md`, `02-plan.md`, `03-tasks.md`.
- Matriz de cobertura del curso: `docs/matriz-cobertura-curso.md`.
- Manual de usuario: `docs/manual-usuario.md`.
- Manual técnico: `docs/manual-tecnico.md`.
