# Manual de usuario — ReparaTrack

**Sistema:** ReparaTrack — Trazabilidad de Soporte Técnico
**Negocio:** Taller TerabyteRS
**Repositorio:** https://github.com/Gzus-cmd/ReparaTrack

## 1. Qué hace el sistema

ReparaTrack registra cada servicio de reparación desde que el equipo ingresa hasta que se entrega.
Conserva el historial por equipo y por cliente, controla los cambios de estado y deja evidencia de
lo que se hizo, cuándo y con qué comentario.

Reemplaza el cuaderno y los mensajes sueltos por un registro único. El cliente no accede al sistema:
el técnico consulta la información y responde con datos verificables.

## 2. Acceso

1. Abra la interfaz en <http://127.0.0.1:8000/>.
2. El sistema abre en el **tablero** con los indicadores del taller.
3. Para cargar datos de demostración, ejecute una vez `py -m app.db.seed_demo`.

## 3. Roles

| Rol | Qué puede hacer |
|---|---|
| Técnico / administrador | Registrar clientes y equipos, recepcionar, registrar operaciones, cambiar estados, gestionar garantía y abandono, consultar historial y administrar maestros. |
| Cliente | Entrega y retira el equipo. No accede al sistema. |

## 4. Navegación

| Sección | Ruta | Para qué sirve |
|---|---|---|
| Inicio / tablero | `/` | Ver servicios por estado, alertas de umbral y métricas. |
| Recepción | `/reception` | Registrar el ingreso de un equipo. |
| Servicios | `/services` | Bandeja de servicios con filtros y paginación. |
| Ficha del servicio | `/service/{id}` | Ver el detalle, las operaciones y cambiar de estado. |
| Equipos | `/equipments` | Consultar equipos, filtrar por tipo y marca. |
| Clientes | `/customers` | Consultar clientes y su contacto. |
| Tipos de servicio | `/service-types` | Consultar el catálogo de tipos. |
| Maestros | `/catalogs` | Administrar tipos de dispositivo, marcas, componentes y operaciones. |

## 5. Flujo principal de un servicio

1. **Recepción.** Registre al cliente (o selecciónelo si ya existe) y el equipo. Complete falla
   reportada, accesorios y condición física. El sistema asigna un código interno `EQ-XXXXXX` y el
   servicio queda en **RECIBIDO**.
2. **Diagnóstico.** Cambie a **DIAGNÓSTICO**, registre las operaciones realizadas y el diagnóstico.
3. **Espera de aprobación.** Si el cliente debe aprobar el costo, pase a **ESPERA APROBACIÓN**.
   Si faltan repuestos, pase a **ESPERA REPUESTO**.
4. **Reparación.** Con la aprobación, pase a **EN REPARACIÓN** y registre cada operación.
5. **Listo para entrega.** Al terminar, pase a **LISTO ENTREGA**.
6. **Entrega.** Al entregar el equipo, pase a **ENTREGADO**. La garantía de 90 días queda asociada.
7. **Caminos alternativos.** Desde el diagnóstico se puede pasar a **NO REPARABLE**; desde la espera
   de aprobación, a **RECHAZADO** o **ABANDONADO** si el cliente no responde en 30 días.

## 6. Registrar un cliente

1. Abra **Recepción** o **Clientes**.
2. Ingrese nombre, documento y teléfono.
3. Guarde. Si el documento ya existe, el sistema responde con un error de duplicado y no crea otro
   registro.

## 7. Registrar un equipo

1. En **Recepción**, seleccione el cliente.
2. Elija tipo de dispositivo y marca; escriba el modelo.
3. Guarde. El sistema genera el código interno correlativo y lo muestra en la ficha.

## 8. Registrar operaciones

1. Abra la ficha del servicio.
2. En **Operaciones**, agregue tipo, componente opcional y descripción.
3. Para cerrar el servicio debe existir **al menos una operación**; de lo contrario, el cambio de
   estado se rechaza con `409 details_required`.

## 9. Cambiar de estado

1. Abra la ficha del servicio.
2. El sistema muestra solo las transiciones permitidas para el estado actual.
3. Seleccione la transición, escriba un comentario y confirme.
4. Cada cambio guarda fecha, hora y comentario en el historial inmutable.

Si intenta una transición no permitida, el sistema responde con un error y no modifica el estado.

## 10. Garantía y reingreso

- La garantía es de **90 días** y la decide el técnico.
- Un reingreso dentro de la garantía se vincula al servicio original.
- Si el reingreso ocurre después de los 90 días, el sistema rechaza la garantía y debe registrarse
  como un servicio nuevo.

## 11. Abandono

El sistema evalúa dos umbrales:

- **180 días** desde que el servicio está listo para entrega.
- **30 días** sin respuesta del cliente en espera de aprobación.

El tablero muestra los servicios fuera de umbral. Marcar abandono cambia el estado y deja registro
en el historial.

## 12. Consultas y filtros

- **Servicios:** filtros por estado y búsqueda; paginación de 8 por página.
- **Equipos:** filtros por tipo y marca; paginación de 6 por página.
- **Clientes:** filtro por contacto; paginación de 6 por página.
- **Historial:** en la ficha del servicio, con fecha, estado anterior, estado nuevo y comentario.

## 13. Estados del servicio

| Estado | Significado |
|---|---|
| RECIBIDO | El equipo ingresó y está pendiente de diagnóstico. |
| DIAGNÓSTICO | Se está evaluando la falla. |
| ESPERA APROBACIÓN | El cliente debe aprobar el costo. |
| ESPERA REPUESTO | Falta un repuesto para continuar. |
| EN REPARACIÓN | Se está interviniendo el equipo. |
| NO REPARABLE | El daño no permite la reparación. |
| RECHAZADO | El cliente no acepta la reparación. |
| LISTO ENTREGA | La reparación terminó y espera al cliente. |
| ENTREGADO | El equipo fue devuelto al cliente. |
| ABANDONADO | El cliente no retiró el equipo dentro del umbral. |

## 14. Reglas que el sistema hace cumplir

- Un servicio corresponde a un equipo.
- La identidad del equipo es el código interno, no el modelo.
- Para cerrar se exige al menos una operación.
- Las transiciones son estrictas y el historial no se edita.
- No se almacenan contraseñas.
- La condición física registrada al ingresar no se modifica después.
- Los maestros son administrables.

## 15. Errores frecuentes y qué significan

| Mensaje / código | Causa | Qué hacer |
|---|---|---|
| `409 details_required` | Se intentó cerrar sin operaciones | Registrar al menos una operación |
| `409` de transición inválida | El estado de destino no está permitido | Revisar las transiciones disponibles en la ficha |
| `409` de documento duplicado | El cliente ya existe | Buscarlo y seleccionarlo |
| `422` de validación | Falta un campo obligatorio o el formato es inválido | Corregir el dato y volver a guardar |
| `409` de garantía vencida | Pasaron más de 90 días | Registrar un servicio nuevo |

## 16. Preguntas frecuentes

**¿Puedo editar el historial?** No. Es inmutable por diseño; cada cambio agrega una entrada.

**¿Puedo cambiar la condición física después de recepcionar?** No. Se registra una vez y queda como
evidencia.

**¿Qué pasa si el cliente no responde?** El servicio pasa a abandono según el umbral de 30 días.

**¿El cliente puede consultar el estado?** No directamente; el técnico consulta la ficha y responde.

**¿Dónde veo todos los servicios?** En **Servicios**, con filtros por estado y paginación.

## 17. Documentación relacionada

- Manual de instalación: `docs/manual-instalacion.md`.
- Manual técnico: `docs/manual-tecnico.md`.
- Matriz de cobertura del curso: `docs/matriz-cobertura-curso.md`.
