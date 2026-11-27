# Plan de pruebas — ReparaTrack

**Proyecto:** Sistema de Trazabilidad de Soporte Técnico (TerabyteRS)
**Curso:** Testing y Aseguramiento de la Calidad en Desarrollo de Software (ISES240804)
**Equipo:** Caycho Sánchez, Jesús Antonio · Sánchez Ramos, Leonardo Miguel
**Repositorio:** https://github.com/Gzus-cmd/ReparaTrack
**Referencias:** ISO/IEC/IEEE 29119-1, ISTQB Foundation Level

## 1. Objetivo

Verificar que ReparaTrack cumple los requisitos funcionales y no funcionales del alcance, con
evidencia reproducible y criterios de aceptación medibles. El plan cubre los niveles unitario, de
integración, de sistema y de aceptación, y las pruebas no funcionales de rendimiento, seguridad y
usabilidad.

## 2. Alcance

**Incluye:** dominio (estados, reglas, códigos), servicios, repositorios, API REST, interfaz web,
seguridad del cifrado y prueba de carga del endpoint principal.

**No incluye:** facturación, inventario de repuestos, múltiples sedes, aplicación móvil nativa ni
pruebas de carga contra infraestructura de producción.

## 3. Estrategia

| Nivel | Técnica | Herramienta | Evidencia |
|---|---|---|---|
| Unitario | Caja blanca, clases de equivalencia, valores límite | pytest | Reporte de pruebas |
| Integración | Caja negra sobre contratos HTTP y persistencia | pytest + TestClient + SQLite | Reporte de pruebas |
| Sistema | Flujo completo sobre la interfaz | Navegador (CDP) + API | Capturas y resultados |
| Aceptación | Casos CP-01 a CP-06 | pytest + revisión del docente | Tabla de trazabilidad |
| Rendimiento | Carga con 20 usuarios, p90 y error | Apache JMeter 5.6.3 | `.jtl` + dashboard HTML |
| Seguridad | Cifrado, integridad y manipulación | pytest + AES-256-GCM + Argon2id | Reporte de pruebas |
| Usabilidad | Revisión de prototipos y responsive | Inspección visual | Prototipos y capturas |

## 4. Casos de prueba

| ID | Caso | Entrada | Resultado esperado |
|---|---|---|---|
| CP-01 | Cliente con documento duplicado | Alta con documento existente | 409 y sin registro nuevo |
| CP-02 | Alta de equipo y correlativo | Equipo válido | Código `EQ-000001` |
| CP-03 | Recepción sin accesorios | Formulario incompleto | 422 de validación |
| CP-04 | Transición sin operaciones | Servicio en diagnóstico sin detalles | 409 `details_required` |
| CP-05 | Historial de un equipo | Equipo con varios servicios | Servicios ordenados por fecha |
| CP-06 | Garantía a los 91 días | Reingreso fuera de garantía | 409 |

## 5. Entorno y datos

- **Backend:** Python 3.11+ (CI 3.14), FastAPI, SQLAlchemy, SQLite.
- **Pruebas:** SQLite en memoria para unitarias e integración; base `reparatrack.db` para sistema.
- **Datos:** 18 servicios de demostración que cubren los 10 estados; `usuarios.csv` para JMeter.
- **Carga:** httpbin en Docker (`localhost:8000`) para el laboratorio de rendimiento.
- **CI:** GitHub Actions con Python 3.14 en Ubuntu.

## 6. Criterios de entrada y salida

**Entrada:** requisitos aprobados, plan y casos revisados, entorno instalado, datos de prueba
disponibles.

**Salida:** 100 % de pruebas aprobadas, cobertura de ramas ≥ 80 %, cero defectos críticos abiertos,
cero reaperturas y evidencia archivada. Al cierre: 511 pruebas, 96.00 % de cobertura, 0 defectos.

## 7. Roles y responsabilidades

| Rol | Responsable | Función |
|---|---|---|
| QA / tester | Ambos integrantes | Diseñar casos, ejecutar, reportar defectos y verificar correcciones. |
| Desarrollo | Ambos integrantes | Implementar, corregir y agregar pruebas de regresión. |
| Aceptación | Docente del curso | Validar el cumplimiento de los criterios. |

## 8. Gestión de defectos

- **Gravedad:** S1 bloqueante, S2 mayor, S3 menor, S4 cosmético.
- **Prioridad:** P1 inmediata, P2 alta, P3 media, P4 baja.
- **Ciclo:** nuevo → asignado → abierto → resuelto → verificado → cerrado; reapertura si la
  corrección no resuelve el problema.
- **Regla de reapertura:** el tester aporta build, entorno, pasos, evidencia y tasa de reproducción;
  el desarrollador responde en 4 horas hábiles y agrega una prueba de regresión.
- **Métrica:** densidad por módulo, tasa de reapertura y tiempo medio de resolución.

## 9. Riesgos

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Pruebas frágiles por fechas | Falso negativo | Reloj inyectable y datos controlados |
| Dependencia de SQLite | Diferencias con producción | Pruebas de integración sobre el mismo motor |
| Carga medida en laboratorio | No representa producción | Declarar el alcance y repetir con monitoreo real |
| Regresiones por cambios tardíos | Defectos escapados | CI obligatorio y cobertura de ramas |

## 10. Calendario

| Fase | Semanas | Entregable |
|---|---|---|
| Planificación y diseño | 1–3 | Este plan y los casos CP |
| Implementación TDD | 4–6 | 37 tareas con prueba previa |
| Pruebas e integración | 6–7 | 511 pruebas y cobertura |
| CI/CD | 7 | Pipeline de cinco puertas |
| Documentación y cierre | 8 | Informes y manuales |

## 11. Evidencia

- Reporte de `py -m pytest -q` (511 pruebas, 96.00 % de cobertura).
- Reporte de `py -m ruff check .` y `py -m ruff format --check .`.
- Resultados `.jtl` y dashboard HTML del laboratorio JMeter.
- Capturas de la interfaz y de la ficha del servicio.
- Historial de estados y registro de defectos.

## 12. Documentación relacionada

- Manual de instalación: `docs/manual-instalacion.md`.
- Manual de usuario: `docs/manual-usuario.md`.
- Manual técnico: `docs/manual-tecnico.md`.
- Matriz de cobertura: `docs/matriz-cobertura-curso.md`.
