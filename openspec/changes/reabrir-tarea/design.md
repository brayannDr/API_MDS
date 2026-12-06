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
