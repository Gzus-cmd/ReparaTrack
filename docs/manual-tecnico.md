# Manual técnico — ReparaTrack

**Proyecto:** Sistema de Trazabilidad de Soporte Técnico (TerabyteRS)
**Repositorio:** https://github.com/Gzus-cmd/ReparaTrack
**Versión documentada:** 1.1.0
**Stack:** Python 3.11+ · FastAPI · SQLAlchemy 2 · SQLite · Astro SSR · pytest · Ruff · GitHub Actions

## 1. Arquitectura

El sistema aplica una arquitectura por capas con dependencias hacia adentro:

```text
Astro SSR (frontend)
        ↓ HTTP
API REST (FastAPI)
        ↓
Servicios / casos de uso
        ↓
Dominio puro (reglas, estados, códigos)
        ↑
Repositorios SQLAlchemy
        ↓
SQLite
```

- **Dominio puro:** no importa FastAPI, SQLAlchemy ni HTTP. Contiene la máquina de estados, las
  reglas de negocio, los errores y el formato de códigos. Es la capa que se prueba sin base de datos.
- **Servicios:** orquestan casos de uso, transacciones y reloj. Dependen de puertos, no de detalles.
- **Repositorios:** implementan la persistencia con SQLAlchemy sobre SQLite.
- **API:** traduce HTTP a servicios y errores de dominio a códigos 404, 409 y 422.
- **Web:** interfaz Jinja2 en `app/web/routes.py`, complementaria al frontend Astro.

La regla de dependencia se cumple: el dominio no conoce la base de datos. Esa decisión explica por
qué 264 pruebas unitarias corren en segundos y por qué la cobertura de ramas es medible.

## 2. Módulos principales

| Ruta | Responsabilidad |
|---|---|
| `app/domain/state_machine.py` | Matriz cerrada de 10 estados y 15 transiciones válidas. |
| `app/domain/rules.py` | Reglas RN-01 a RN-10. |
| `app/domain/codes.py` | Código interno `EQ-` + 6 dígitos. |
| `app/domain/errors.py` | Errores de dominio con códigos estables. |
| `app/services/` | Casos de uso: clientes, equipos, servicios, detalles, garantía, abandono, tablero. |
| `app/db/models.py` | Modelos SQLAlchemy. |
| `app/db/repositories/` | Persistencia y consultas. |
| `app/api/routers/` | Endpoints REST. |
| `app/api/schemas/` | Contratos Pydantic. |
| `app/web/routes.py` | Interfaz Jinja2. |
| `app/security/crypto.py` | Cifrado de expedientes AES-256-GCM + Argon2id. |
| `frontend/src/pages/` | 8 páginas Astro. |
| `tests/unit/` y `tests/integration/` | 264 y 247 pruebas. |

## 3. Modelo de datos

Diez tablas en SQLite:

1. `customers` — clientes.
2. `equipments` — equipos, con código interno único.
3. `service_orders` — servicios y estado actual.
4. `service_details` — operaciones realizadas.
5. `state_history` — bitácora inmutable de cambios de estado.
6. `device_types` — tipos de dispositivo.
7. `brands` — marcas.
8. `components` — componentes.
9. `operation_types` — tipos de operación.
10. `code_counters` — correlativo atómico por prefijo.

El esquema se crea al arrancar. La semilla de maestros es idempotente y el seeder de demostración
genera 18 servicios que cubren los 10 estados.

## 4. API REST

La API se documenta automáticamente en `/docs` (OpenAPI). Los recursos principales son:

| Recurso | Prefijo | Uso |
|---|---|---|
| Salud | `/api/v1/health` | Estado del servicio. |
| Clientes | `/api/v1/customers` | Alta, búsqueda, ficha y actualización de contacto. |
| Equipos | `/api/v1/equipments` | Alta, listado, ficha e historial. |
| Servicios | `/api/v1/service-orders` | Recepción, ficha, transiciones, detalles e historial. |
| Catálogos | `/api/v1/catalogs` | Maestros administrables. |
| Tablero | `/api/v1/dashboard` | Métricas y alertas de umbral. |
| Garantía | `/api/v1/warranty` | Reingresos dentro de los 90 días. |
| Abandono | `/api/v1/abandonment` | Detección de servicios fuera de umbral. |

Los errores de dominio se traducen a HTTP: `404` para recurso inexistente, `409` para conflicto de
negocio (duplicado, transición inválida, detalle faltante) y `422` para validación de entrada.

## 5. Máquina de estados

Diez estados y quince transiciones válidas:

```text
RECIBIDO → DIAGNÓSTICO
DIAGNÓSTICO → ESPERA APROBACIÓN | ESPERA REPUESTO | NO REPARABLE
ESPERA APROBACIÓN → EN REPARACIÓN | RECHAZADO | ABANDONADO
ESPERA REPUESTO → EN REPARACIÓN | NO REPARABLE
EN REPARACIÓN → LISTO ENTREGA
LISTO ENTREGA → ENTREGADO | EN REPARACIÓN (rework)
```

Cualquier otra transición se rechaza con `InvalidTransitionError`. El historial es append-only: cada
cambio agrega una fila con estado anterior, estado nuevo, fecha, hora y comentario.

## 6. Estrategia de pruebas

| Nivel | Cantidad | Qué verifica |
|---|---|---|
| Unitarias | 264 | Dominio puro: estados, reglas, códigos, errores y cifrado. |
| Integración | 247 | API, repositorios y SQLite en conjunto. |
| Sistema / aceptación | 18 servicios | Flujo completo sobre la demo y la interfaz. |
| Rendimiento | Laboratorio JMeter | p90 y tasa de error con 20 usuarios. |
| Seguridad | 8 pruebas | Cifrado, integridad y rechazo de manipulaciones. |

- **Cobertura:** 96.00 % de ramas (umbral 80 %).
- **Archivos de prueba:** 22.
- **Metodología:** TDD en 37 tareas verticales (RED → GREEN → REFACTOR).
- **Herramientas:** pytest, pytest-cov, Ruff, GitHub Actions.

## 7. Integración continua

`.github/workflows/ci.yml` ejecuta cinco puertas en cada `push` y `pull_request`:

1. `ruff check .`
2. `ruff format --check .`
3. `pytest tests/unit -q --no-cov`
4. `pytest tests/integration -q --no-cov`
5. `pytest --cov=app --cov-branch --cov-fail-under=80 -q`

El build falla si el lint, el formato, una prueba o la cobertura incumplen el umbral.

## 8. Seguridad

- **Contraseñas:** no se almacenan. El sistema no gestiona autenticación de usuarios finales.
- **Cifrado de expedientes:** AES-256-GCM con derivación de clave Argon2id (64 MiB, 3 pasadas,
  4 hilos). La cabecera se autentica como *associated data*; si se altera un parámetro, el descifrado
  falla.
- **Integridad:** cualquier manipulación del ciphertext o de la cabecera se detecta.
- **Validación:** los esquemas Pydantic validan la entrada y los errores se devuelven sin filtrar
  detalles internos.
- **Secretos:** no se versionan claves ni frases; `RT_PASSPHRASE` se lee del entorno.

El módulo `app/security/crypto.py` tiene 84 % de cobertura propia y 8 pruebas dedicadas.

## 9. Configuración

| Variable | Defecto | Uso |
|---|---|---|
| `DATABASE_URL` | `sqlite+pysqlite:///./reparatrack.db` | Conexión |
| `WARRANTY_DAYS` | `90` | Garantía |
| `ABANDONMENT_DAYS` | `180` | Abandono estando listo |
| `APPROVAL_DAYS` | `30` | Abandono sin respuesta |
| `RT_PASSPHRASE` | — | Cifrado de expedientes |

## 10. GitFlow y versiones

- `main`: versiones estables.
- `develop`: integración.
- `feature/*`: una tarea TDD por rama.
- `release/*`: estabilización.
- `hotfix/*`: corrección urgente.
- Tags: `v1.0.0` a `v1.1.0`.

Cada commit de corrección referencia el identificador del defecto y cada release se etiqueta.

## 11. Operación y mantenimiento

- **Respaldo:** copiar `reparatrack.db` con el servidor detenido.
- **Restauración:** reemplazar el archivo y reiniciar.
- **Datos de demo:** `py -m app.db.seed_demo`.
- **Pruebas:** `py -m pytest -q`.
- **Lint y formato:** `py -m ruff check .` y `py -m ruff format --check .`.
- **Actualización de dependencias:** revisar el pipeline y ejecutar la suite completa.

## 12. Documentación relacionada

- Manual de instalación: `docs/manual-instalacion.md`.
- Manual de usuario: `docs/manual-usuario.md`.
- Matriz de cobertura del curso: `docs/matriz-cobertura-curso.md`.
- Diseño y decisiones: `sdd/`.
- Repositorio: https://github.com/Gzus-cmd/ReparaTrack
