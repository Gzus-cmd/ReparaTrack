# Matriz de cobertura del curso — ReparaTrack

**Curso:** Testing y Aseguramiento de la Calidad en Desarrollo de Software (ISES240804)
**Ciclo:** VIII — 2026-II
**Equipo:** Caycho Sánchez, Jesús Antonio · Sánchez Ramos, Leonardo Miguel
**Proyecto:** ReparaTrack — Sistema de Trazabilidad de Soporte Técnico (TerabyteRS)
**Repositorio:** https://github.com/Gzus-cmd/ReparaTrack
**Sílabo:** 17 semanas, 4 unidades

## 1. Matriz semanal

| Semana | Unidad | Tema del sílabo | Artefacto de ReparaTrack | Evidencia | Estado |
|---|---|---|---|---|---|
| 1 | U1 · Fundamentos | Introducción al testing y calidad | Informe final, capítulo «Calidad y testing»; deck de presentación | `Informe_Final_ReparaTrack.pdf`; `Presentacion_ReparaTrack_Testing.pdf` | Cubierto |
| 2 | U1 | Principios del testing y ciclo de vida | Fases 1–3 del SDLC y flujo SDD | `sdd/00-constitucion.md`, `sdd/02-plan.md`; informe, secciones 2–4 | Cubierto |
| 3 | U1 | Niveles: unitarias, integración, sistema y aceptación | 264 unitarias + 247 de integración; verificación de sistema y aceptación sobre la demo | `tests/unit`, `tests/integration`; 18 servicios de demostración | Cubierto |
| 4 | U1 | Estrategias estáticas y dinámicas | Ruff (estático), pytest (dinámico), cobertura de ramas | CI en verde; 96.00 % de cobertura | Cubierto |
| 5 | U2 · Estrategias | Caja blanca y caja negra | Matriz cerrada de 15 transiciones; clases de equivalencia en reglas y códigos | `tests/unit/domain/test_state_machine.py`, `test_codes.py` | Cubierto |
| 6 | U2 | Pruebas de rendimiento, seguridad y usabilidad | Laboratorio JMeter; cifrado AES-256-GCM + Argon2id; UI responsive | `Actividad12/Presentacion_Apache_JMeter.pdf`; `tests/unit/test_crypto.py`; prototipos | Cubierto |
| 7 | U2 | Planificación de pruebas y diseño de casos | Plan de pruebas, CP-01 a CP-06 y trazabilidad RF → prueba | `docs/plan-de-pruebas.md`; informe, sección 3.4 | Cubierto |
| 8 | U2 | Examen parcial | — | Evaluación del curso | No aplica |
| 9 | U3 · Defectos | Concepto y ciclo de vida del defecto | Actividad 09: D-452, D-453, D-454 y diagrama de ciclo de vida | `Actividad09/Informe_Actividades_Semana09.pdf` | Cubierto |
| 10 | U3 | Clasificación y priorización | Actividad 10: F-01 a F-04 con gravedad S1–S4 y prioridad P1–P4 | `Actividad10/Informe_Actividad_Semana10.pdf` | Cubierto |
| 11 | U3 | Estrategias para la gestión de defectos | Actividad 11: triage, política de reapertura y trazabilidad | `Actividad11/Informe_Actividad_Semana11.pdf` | Cubierto |
| 12 | U3 | Métricas de defectos y calidad | Cobertura, densidad, reapertura y defectos abiertos al cierre | Informe, capítulo de resultados; 0 defectos abiertos | Cubierto |
| 13 | U4 · Herramientas | Herramientas de pruebas: JUnit, Selenium, JMeter | pytest (equivalente a JUnit), JMeter 5.6.3 y verificación de navegador vía CDP | `Actividad12/`; `tests/`; sesiones de chrome-devtools | Cubierto con equivalencias |
| 14 | U4 | Gestión de pruebas en entornos ágiles y CI/CD | GitHub Actions con cinco puertas; GitFlow y tags; trazabilidad commit → defecto | `.github/workflows/ci.yml`; tags v1.0.0–v1.1.0 | Cubierto con equivalencias |
| 15 | U4 | Revisión de productos para la feria | Presentación de 26 diapositivas e informe final | `Diapositiva/Presentacion_ReparaTrack_Testing.pdf` | Cubierto |
| 16 | U4 | Feria académica y consolidado 4 | Demo con 18 servicios y 10 estados; tablero con umbrales | `app/db/seed_demo.py`; capturas de la UI | Cubierto |
| 17 | — | Examen final / sustitutorio | — | Evaluación del curso | No aplica |

## 2. Entregables por unidad

| Unidad | Producto que pide el sílabo | Entregable de ReparaTrack |
|---|---|---|
| U1 | Informe grupal sobre estrategias aplicadas en un caso | Informe final y este informe APA7 |
| U2 | Trabajo grupal con plan de pruebas | Plan de pruebas, CP-01…CP-05 y 511 pruebas automatizadas |
| U3 | Trabajo individual con análisis de métricas | Actividades 09, 10 y 11, más el capítulo de métricas |
| U4 | Trabajo final grupal: diseño arquitectónico de un sistema complejo | Informe APA7 con arquitectura, resultados y anexos; presentación de 26 diapositivas |

## 3. Brechas y equivalencias declaradas

- **Selenium:** el proyecto no lo usa. La verificación de sistema y aceptación se hizo con
  chrome-devtools (protocolo CDP) sobre la interfaz Astro, y la prueba de carga con JMeter. La
  equivalencia funcional queda documentada; no se presenta como si se hubiera usado Selenium.
- **Jira / TestRail:** no se usan. La gestión de defectos y la trazabilidad se cubren con GitHub
  Issues, GitFlow y GitHub Actions. La función es equivalente, la herramienta no.
- **Semana 8 y 17:** son evaluaciones del curso, no entregables de proyecto.

## 4. Estado final verificable

- 511 pruebas en verde (264 unitarias + 247 de integración).
- 96.00 % de cobertura de ramas (umbral 80 %).
- 0 defectos abiertos y 0 % de reapertura al cierre.
- Ruff limpio (lint y formato).
- 37 tareas TDD, 7 fases y 2 iteraciones.
- 10 estados, 15 transiciones válidas y 10 tablas.
- 18 servicios de demostración que cubren los 10 estados.
