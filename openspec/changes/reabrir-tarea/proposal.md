# Proposal

## Why

Hoy una tarea marcada como completada no puede volver a pendiente. Cuando surge trabajo adicional sobre una tarea que se dio por terminada, el equipo no tiene forma de darle seguimiento en la API. Se necesita una operación explícita para reabrirla.

## What Changes

- Se añade la operación `PUT /tasks/{task_id}/reopen`, que pasa una tarea completada a pendiente (`completed: false`) y responde HTTP 200.
- Si la tarea ya está pendiente, la operación no cambia nada: responde HTTP 200, conserva `completed: false` e incluye el campo `message` con el texto `La tarea ya está pendiente`. En la reapertura normal la respuesta no incluye `message`.
- Si el id no existe, responde HTTP 404, con la misma convención que `PUT /tasks/{task_id}/complete`.
- Fuera de alcance: persistencia (se mantiene el almacenamiento en memoria), nuevos campos en la tarea (fecha de cierre, historial, motivo de reapertura), autenticación y cambios en las operaciones existentes.

## Capabilities

### New Capabilities
- `tareas`: ciclo de vida de una tarea en la API (crear, listar, completar y reabrir). En este cambio se especifica la reapertura.

### Modified Capabilities

## Impact

- Código: `main.py` (una ruta nueva y un helper de búsqueda por id compartido con la ruta de completar).
- API: nueva ruta `PUT /tasks/{task_id}/reopen`; las rutas existentes no cambian de contrato.
- Dependencias: ninguna nueva. Almacenamiento: la lista en memoria actual.
- Prerrequisito ya resuelto en la rama: el commit `fix(api): assign completed flag when completing a task` corrigió que `/complete` no asignaba el estado.
