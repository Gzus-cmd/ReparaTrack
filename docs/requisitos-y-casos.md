# Requisitos, historias de usuario y casos de prueba — ReparaTrack

**Proyecto:** Sistema de Trazabilidad de Soporte Técnico (TerabyteRS)
**Repositorio:** https://github.com/Gzus-cmd/ReparaTrack
**Fuente de detalle:** `sdd/01-spec.md` · **Vista consolidada:** este documento

Este catálogo reúne los artefactos que se usan en el informe y en la presentación: 10 requisitos
funcionales, 8 no funcionales, 10 reglas de negocio, 5 historias de usuario consolidadas y 6 casos de
prueba, con su trazabilidad a las pruebas automatizadas.

## 1. Requisitos funcionales (RF)

| ID | Requisito funcional | Verificación | HU del spec |
|---|---|---|---|
| RF-01 | Administrar maestros: tipos de dispositivo, marcas, componentes y tipos de operación. | API + UI | HU-01 |
| RF-02 | Registrar clientes con datos de contacto. | API + UI | HU-02 |
| RF-03 | Registrar equipos con código interno correlativo y serial opcional. | API + pruebas | HU-03 |
| RF-04 | Recepcionar un equipo con falla, accesorios, condición física y solicitud de contraseña. | API + UI | HU-04 |
| RF-05 | Registrar las operaciones realizadas en el servicio. | API + pruebas | HU-05 |
| RF-06 | Cambiar el estado del servicio con transiciones controladas. | API + pruebas | HU-06 |
| RF-07 | Ver los equipos en taller y su estado en un tablero. | API + UI | HU-07 |
| RF-08 | Consultar el historial completo por equipo y por cliente. | API + pruebas | HU-08 |
| RF-09 | Gestionar reingresos en garantía dentro de los 90 días. | API + pruebas | HU-09 |
| RF-10 | Identificar equipos abandonados: 180 días listo o 30 días sin respuesta. | API + pruebas | HU-10 |

## 2. Requisitos no funcionales (RNF)

| ID | Categoría | Requisito | Verificación |
|---|---|---|---|
| RNF-01 | Usabilidad | Interfaz responsive, mensajes claros en español y estados visibles. | Revisión + prototipos |
| RNF-02 | Rendimiento | Respuestas de la API menores a 300 ms con hasta 200 registros. | Medición local |
| RNF-03 | Seguridad | No se almacenan contraseñas; se validan las entradas y no se versionan secretos. | Revisión + pruebas |
| RNF-04 | Integridad | Código interno único, historial inmutable y transiciones validadas. | Pruebas unitarias |
| RNF-05 | Mantenibilidad | Arquitectura por capas, dominio sin E/S y cobertura mínima del 80 %. | Cobertura 96.00 % |
| RNF-06 | Portabilidad | Python 3.11+, SQLite y ejecución en Windows y Linux. | CI en Ubuntu + local |
| RNF-07 | Disponibilidad | Endpoint de salud y ejecución local sin dependencias externas. | `/api/v1/health` |
| RNF-08 | Trazabilidad | Cada cambio de estado guarda fecha, hora y comentario. | Pruebas de historial |

## 3. Reglas de negocio (RN)

| ID | Regla |
|---|---|
| RN-01 | Un servicio corresponde a exactamente un equipo. |
| RN-02 | El equipo se identifica por un código interno correlativo único; el serial es opcional. |
| RN-03 | Se exige al menos una línea de detalle para pasar a LISTO ENTREGA; «Diagnóstico» es una operación válida. |
| RN-04 | La garantía es de 90 días desde la entrega; el sistema alerta y el técnico decide la vinculación. |
| RN-05 | Solo se permiten las transiciones de la matriz y cada cambio queda registrado. |
| RN-06 | Se registra si se solicitó la contraseña, nunca su valor. |
| RN-07 | Un servicio listo para entrega que supera 180 días se marca como abandonado. |
| RN-08 | La condición física se registra en recepción y es inmutable. |
| RN-09 | Los maestros son administrables; un valor en uso se desactiva, no se elimina. |
| RN-10 | Un servicio en espera de aprobación sin respuesta durante 30 días puede marcarse como abandonado. |

## 4. Historias de usuario consolidadas (HU)

| ID | Historia | Criterio de aceptación | RF | CP |
|---|---|---|---|---|
| HU-01 | Como técnico, quiero registrar clientes para asociarlos a los servicios. | Documento único; contacto completo. | RF-02 | CP-01 |
| HU-02 | Como técnico, quiero registrar equipos con código interno para identificarlos sin ambigüedad. | Código `EQ-XXXXXX` único. | RF-03 | CP-02 |
| HU-03 | Como técnico, quiero recepcionar un equipo con evidencia para dejar constancia de su estado. | Falla, accesorios y condición física obligatorios. | RF-04 | CP-03 |
| HU-04 | Como técnico, quiero registrar las operaciones realizadas para documentar el trabajo y poder cerrar. | Al menos una operación para cerrar. | RF-05 | CP-04 |
| HU-05 | Como técnico, quiero consultar el historial por equipo para resolver reclamos y garantías. | Servicios ordenados por fecha. | RF-08 | CP-05 |

> **Nota de consistencia:** `sdd/01-spec.md` conserva el desglose original de 10 HU, una por RF
> (HU-01 Maestros … HU-10 Abandono). Este catálogo usa las 5 HU consolidadas que aparecen en el
> informe y la presentación; ambas vistas describen el mismo alcance. El spec es la fuente de detalle.

## 5. Casos de prueba (CP)

| ID | Caso | Precondición / entrada | Resultado esperado | Prueba |
|---|---|---|---|---|
| CP-01 | Cliente con documento duplicado | Documento ya registrado | 409 y sin registro nuevo | `test_customers_api.py` |
| CP-02 | Alta de equipo y correlativo | Equipo válido | Código `EQ-000001` | `test_equipments_api.py` |
| CP-03 | Recepción sin accesorios | Formulario incompleto | 422 de validación | `test_reception_api.py` |
| CP-04 | Transición sin operaciones | Servicio en DIAGNÓSTICO sin detalles | 409 `details_required` y el estado no cambia | `test_transitions_api.py` |
| CP-05 | Historial de un equipo | Equipo con varios servicios | 200 y servicios ordenados | `test_equipments_api.py` |
| CP-06 | Garantía a los 91 días | Reingreso fuera de los 90 días | 409 y servicio nuevo | `test_warranty_api.py` |

## 6. Trazabilidad RF → HU → CP → prueba

| RF | HU | CP | Prueba de integración |
|---|---|---|---|
| RF-01 | — | — | `test_catalogs_api.py` |
| RF-02 | HU-01 | CP-01 | `test_customers_api.py` |
| RF-03 | HU-02 | CP-02 | `test_equipments_api.py` |
| RF-04 | HU-03 | CP-03 | `test_reception_api.py` |
| RF-05 | HU-04 | CP-04 | `test_transitions_api.py`, `test_details_api.py` |
| RF-06 | — | CP-04 | `test_transitions_api.py` |
| RF-07 | — | — | `test_dashboard_api.py` |
| RF-08 | HU-05 | CP-05 | `test_equipments_api.py` |
| RF-09 | — | CP-06 | `test_warranty_api.py` |
| RF-10 | — | — | `test_abandonment_api.py` |

Los guiones con «—» no tienen una HU o CP consolidado en la presentación, pero sí una prueba
automatizada que cubre el requisito.

## 7. Evidencia

```powershell
py -m pytest -q                     # 511 pruebas, 96.00 % de cobertura
py -m pytest tests/integration -q   # 247 pruebas de integración
py -m ruff check .                  # lint
py -m ruff format --check .         # formato
```

## 8. Documentación relacionada

- Especificación detallada: `sdd/01-spec.md`.
- Plan técnico y modelo de datos: `sdd/02-plan.md`.
- Tareas TDD: `sdd/03-tasks.md`.
- Plan de pruebas: `docs/plan-de-pruebas.md`.
- Diseño y diagramas: `docs/diseno.md`.
- Matriz de cobertura del curso: `docs/matriz-cobertura-curso.md`.
