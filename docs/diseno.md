# Diseño del sistema — ReparaTrack

**Proyecto:** Sistema de Trazabilidad de Soporte Técnico (TerabyteRS)
**Repositorio:** https://github.com/Gzus-cmd/ReparaTrack
**Documentos base:** `sdd/01-spec.md` · `sdd/02-plan.md`

Este documento reúne la arquitectura, los casos de uso, el modelo de datos, la máquina de estados y
los prototipos que sustentan el diseño de ReparaTrack.

## 1. Arquitectura por capas

![Arquitectura por capas](diagramas/arquitectura.png)

El sistema aplica una arquitectura por capas con dependencias hacia adentro:

```text
Astro SSR (interfaz)
      ↓ HTTP
API REST (FastAPI)
      ↓
Servicios / casos de uso
      ↓
Dominio puro (estados, reglas, códigos)
      ↑
Repositorios SQLAlchemy
      ↓
SQLite
```

- **Dominio puro:** no importa FastAPI, SQLAlchemy ni HTTP. Contiene la máquina de estados, las
  reglas RN-01 a RN-10, los errores de dominio y el formato de códigos. Es la capa que se prueba sin
  base de datos y explica por qué 264 pruebas unitarias corren en segundos.
- **Servicios:** orquestan los casos de uso, las transacciones y el reloj.
- **Repositorios:** implementan la persistencia con SQLAlchemy sobre SQLite.
- **API:** traduce HTTP a servicios y errores de dominio a códigos 404, 409 y 422.
- **Interfaz:** Astro SSR para las páginas del sistema y Jinja2 como interfaz complementaria.

## 2. Casos de uso

![Casos de uso](diagramas/casos-de-uso.png)

Nueve casos de uso, con el técnico como único actor operativo:

1. Recepcionar equipo.
2. Identificar equipo.
3. Registrar operación.
4. Cambiar de estado.
5. Gestionar garantía.
6. Marcar abandono.
7. Consultar historial.
8. Ver tablero.
9. Gestionar maestros.

## 3. Modelo de datos

![Modelo entidad-relación](diagramas/base-de-datos.png)

Diez tablas:

| Tabla | Propósito |
|---|---|
| `customers` | Clientes y datos de contacto. |
| `equipments` | Equipos, código interno único y serial opcional. |
| `service_orders` | Servicio, estado actual y fechas. |
| `service_details` | Operaciones realizadas sobre el servicio. |
| `state_history` | Bitácora inmutable de cambios de estado. |
| `device_types` | Tipos de dispositivo. |
| `brands` | Marcas. |
| `components` | Componentes. |
| `operation_types` | Tipos de operación. |
| `code_counters` | Correlativo atómico por prefijo. |

`state_history` es append-only y `code_counters` garantiza que dos recepciones simultáneas no
generen el mismo código.

## 4. Máquina de estados

Diez estados y quince transiciones válidas:

| Estado | Transiciones permitidas |
|---|---|
| RECIBIDO | DIAGNÓSTICO |
| DIAGNÓSTICO | ESPERA APROBACIÓN, ESPERA REPUESTO, NO REPARABLE |
| ESPERA APROBACIÓN | EN REPARACIÓN, RECHAZADO, ABANDONADO |
| ESPERA REPUESTO | EN REPARACIÓN, NO REPARABLE |
| EN REPARACIÓN | LISTO ENTREGA |
| LISTO ENTREGA | ENTREGADO, EN REPARACIÓN |
| ENTREGADO | — |
| NO REPARABLE | — |
| RECHAZADO | — |
| ABANDONADO | — |

Cualquier transición fuera de la matriz se rechaza con `InvalidTransitionError` y no modifica el
estado. Cada cambio se registra con fecha, hora y comentario.

## 5. Módulos y páginas

| Módulo | Ruta | Responsabilidad |
|---|---|---|
| Dominio | `app/domain/` | Estados, reglas, códigos y errores. |
| Servicios | `app/services/` | Casos de uso y transacciones. |
| Persistencia | `app/db/` | Modelos, repositorios y semilla. |
| API | `app/api/` | Endpoints, esquemas y dependencias. |
| Seguridad | `app/security/` | Cifrado AES-256-GCM + Argon2id. |
| Interfaz | `frontend/src/pages/` | Ocho páginas Astro. |
| Interfaz Jinja | `app/web/` | Rutas y plantillas complementarias. |

Páginas de la interfaz: inicio, recepción, servicios, ficha del servicio, equipos, clientes, tipos de
servicio y maestros.

## 6. Prototipos

![Tablero operativo](capturas/prototipo-dashboard.png)

![Recepción de equipo](capturas/prototipo-recepcion.png)

![Ficha del servicio](capturas/prototipo-ficha.png)

## 7. Documentación relacionada

- Requisitos, HU y CP: `docs/requisitos-y-casos.md`.
- Plan de pruebas: `docs/plan-de-pruebas.md`.
- Especificación: `sdd/01-spec.md`.
- Plan técnico: `sdd/02-plan.md`.
- Tareas TDD: `sdd/03-tasks.md`.
