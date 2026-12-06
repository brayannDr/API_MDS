# Design

## Context

La API de la semana 9 es una sola aplicación FastAPI en `main.py`, con las tareas guardadas en la lista global `tasks` (diccionarios con `id`, `title` y `completed`). La ruta `PUT /tasks/{task_id}/complete` recorre la lista, modifica el diccionario en sitio y lo devuelve; si no encuentra el id, lanza `HTTPException(404)`. Ver proposal.md para la motivación.

## Goals / Non-Goals

**Goals:**
- Añadir `PUT /tasks/{task_id}/reopen` siguiendo la misma forma que la ruta de completar, compartiendo con ella la búsqueda por id.
- Cumplir los tres escenarios de `specs/tareas/spec.md`.
- Conservar Python, FastAPI, el almacenamiento en memoria y las operaciones existentes.

**Non-Goals:**
- Persistencia, nuevos campos en la tarea, autenticación o cambios en `POST /tasks`, `GET /tasks` y `PUT /tasks/{task_id}/complete`.

## Decisions

1. **Ruta y archivo.** Nuevo helper `find_task` y nueva función de ruta `reopen_task(task_id: int)` en `main.py`, decorada con `@app.put("/tasks/{task_id}/reopen")`. Es el único archivo de código que cambia.
2. **Cómo se actualiza el estado.** Se busca la tarea en la lista `tasks` por `id`. Si `task["completed"]` es `True`, se asigna `task["completed"] = False` y se devuelve el diccionario tal cual, sin `message`. Si ya es `False`, no se escribe nada y se devuelve `{**task, "message": "La tarea ya está pendiente"}`, de modo que el diccionario guardado en memoria no se contamina con `message`.
3. **Respuesta del caso "ya pendiente".** Se conserva el diccionario de la tarea y se añade `message` solo en ese caso (decisión del equipo, ver entrega 01). Alternativa descartada: un envoltorio `{message, task}`, porque cambia la forma de la respuesta que ya conocen los clientes de `/complete`.
4. **ID inexistente.** Se lanza `HTTPException(status_code=404)` con el mismo `detail` que usa `/complete`, para que ambas rutas respondan igual ante el mismo error.
5. **Búsqueda por id (DRY).** Se extrae un helper `find_task(task_id)` que recorre `tasks` y lanza `HTTPException(404)` con el detalle ya usado si no encuentra el id. `complete_task` y `reopen_task` lo usan, de modo que la regla de búsqueda y el 404 viven en un solo lugar. Alternativa descartada: repetir el bucle en la ruta nueva (cambio mínimo, pero duplica la lógica y el 404). Decisión tomada por el equipo en la revisión humana del Paso 11.

## Risks / Trade-offs

- [Refactorizar `complete_task` para usar el helper puede alterar una operación existente] → Mitigación: el helper conserva exactamente el comportamiento actual (mismo bucle, mismo 404) y se comprueba con la tarea 2.4.
- [Los datos viven en memoria y se pierden al reiniciar Uvicorn] → Mitigación: limitación asumida del proyecto, fuera de alcance.
- [IDs basados en `len(tasks) + 1`] → Mitigación: no se borran tareas, por lo que no hay colisiones en el alcance actual.

## Verificación

- Escenario 1: `POST /tasks`, `PUT /complete`, `PUT /reopen` → HTTP 200, `completed: false`, sin `message`; `GET /tasks` lo confirma.
- Escenario 2: repetir `PUT /reopen` con el mismo id → HTTP 200, `completed: false` y `message: "La tarea ya está pendiente"`.
- Adicional: `PUT /reopen` con un id inexistente → HTTP 404.


## Arquitectura

Mensaje de actualización del diseño (taller 3.5): *Conserva Python, FastAPI, Uvicorn y Swagger UI sobre una sola aplicación con almacenamiento en memoria. Aplica el cambio en `main.py` (helper `find_task` y ruta `reopen_task`). Respeta la convención de HTTP 404 y las operaciones existentes, y propón cómo comprobar la mantenibilidad y la confiabilidad.*

```mermaid
flowchart LR
    U["Usuario<br/>(Swagger UI en /docs)"]
    S["Uvicorn + FastAPI<br/>(un solo proceso, main.py)"]
    R["reopen_task<br/>PUT /tasks/{task_id}/reopen"]
    H["find_task<br/>(helper compartido con complete_task)"]
    M[("tasks<br/>lista en memoria")]

    U -- "1. PUT /tasks/{task_id}/reopen (HTTP)" --> S
    S -- "2. enruta" --> R
    R -- "3. busca el id" --> H
    H -- "4. lee / modifica" --> M
    R -. "5. JSON: 200 con la tarea o 404" .-> U
```

| Pregunta | Respuesta |
| --- | --- |
| ¿Cómo se despliega? | Un solo proceso: la aplicación FastAPI servida por Uvicorn (`python -m uvicorn main:app`) en `127.0.0.1:8000`, sin base de datos ni servicios externos. |
| ¿Cómo se comunica? | Por HTTP con JSON. Swagger UI envía `PUT /tasks/{task_id}/reopen` sin cuerpo; la API responde HTTP 200 con la tarea (con `message` solo si ya estaba pendiente) o HTTP 404 con `detail`. |
| ¿Cómo se organiza? | Todo en `main.py`: el modelo `TaskCreate`, la lista `tasks` (almacenamiento), las rutas (interfaz HTTP), el helper `find_task` (búsqueda y 404) y `reopen_task` (regla de reapertura). Swagger UI la genera FastAPI. |

## Tecnologías

- **Python:** lenguaje en que está escrita la API.
- **FastAPI:** framework web que define las rutas y genera la documentación OpenAPI.
- **Uvicorn:** servidor ASGI que ejecuta la aplicación.
- **Swagger UI:** interfaz de prueba en `/docs`, generada por FastAPI.
- **Laravel y LAMP (en otro sistema):** Laravel es un framework de PHP que organiza el código; LAMP (Linux, Apache, MySQL, PHP) es una pila de ejecución que lo hospeda.

## Atributos de calidad

| Atributo | Método de verificación | Resultado esperado |
| --- | --- | --- |
| **Mantenibilidad** (elegido) | Revisar `main.py` y buscar el bucle de búsqueda por id y el texto del 404: cambiar el 404 o la regla de reapertura debe requerir editar un solo lugar (`find_task` o `reopen_task`). | La lógica de búsqueda y el 404 aparecen una sola vez; `complete_task` y `reopen_task` usan el mismo helper. |
| **Confiabilidad** (elegido) | Ejecutar los escenarios 2 y 3 en Swagger UI y confirmar con `GET /tasks` que el estado no se corrompe. | Reabrir una tarea ya pendiente no escribe nada (`completed: false`, `message` solo en la respuesta); un id inexistente devuelve HTTP 404 sin modificar ninguna tarea. |
| Rendimiento | No se mide. | La búsqueda es lineal sobre una lista pequeña en memoria; no es un riesgo en este alcance. |
| Escalabilidad | No aplica. | Un solo proceso con datos en memoria; escalar requeriría persistencia, fuera de alcance. |
| Seguridad | No aplica. | La API no tiene autenticación y el alcance la excluye. |


## Revisión de principios de diseño

| Principio | Decisión en este cambio |
| --- | --- |
| **SRP / alta cohesión** | La regla de reapertura vive solo en `reopen_task` (completada → pendiente; ya pendiente → aviso sin escribir). `find_task` tiene una única responsabilidad: localizar la tarea por id o lanzar el 404. Cada función tiene una sola razón para cambiar, y por eso la regla corresponde a `reopen_task` y no a la búsqueda ni a la ruta de completar. |
| **Bajo acoplamiento** | La regla se comprueba desde la API HTTP (`PUT /tasks/{task_id}/reopen`), de modo que cualquier cliente puede usarla (Swagger UI, `curl` u otro). La regla no lee ni depende de nada de Swagger, que es solo un cliente generado por FastAPI a partir de la definición de la ruta. `reopen_task` solo depende de `find_task` y de la lista `tasks`, no de otras rutas. |
| **DRY** | La búsqueda por id y el 404 quedan escritos una sola vez, en `find_task`, y los comparten `complete_task` y `reopen_task`. La regla de reapertura queda solo en `reopen_task`. Si otra operación necesitara una tarea por id (por ejemplo, eliminar), reutilizaría `find_task`. |
| **KISS** | Cambio mínimo: una ruta (`reopen_task`) y un helper (`find_task`) dentro de `main.py`, sin archivos nuevos, sin dependencias nuevas y sin campos nuevos en la tarea. Se descartaron el envoltorio `{message, task}` y la persistencia por exceder el alcance. Componentes necesarios: la ruta, el helper y la lista en memoria existente. |


## Aprobación del diseño

- **Fecha:** 2026-12-06
- **Revisaron:** Brayan Steven Narváez Aguirre y Dylan Anthony Cadena Cadena
- **Decisión:** Aprobado
- **Motivo:** Cumple con los criterios.
