# Spec Delta

## Purpose

Define el ciclo de vida de una tarea en la API de gestión de tareas, incluyendo la posibilidad de reabrir una tarea completada para dar seguimiento a trabajo adicional.

## ADDED Requirements

### Requirement: Reabrir una tarea completada
El sistema SHALL permitir reabrir una tarea completada mediante `PUT /tasks/{task_id}/reopen`, dejándola pendiente (`completed: false`) y respondiendo HTTP 200 sin el campo `message`.

#### Scenario: Reabrir una tarea completada
- **WHEN** el usuario envía `PUT /tasks/{task_id}/reopen` para una tarea con `completed: true`
- **THEN** la API responde HTTP 200
- **AND** la tarea devuelta tiene `completed: false`
- **AND** la respuesta no incluye el campo `message`
- **AND** `GET /tasks` muestra esa tarea con `completed: false`

### Requirement: Reabrir una tarea ya pendiente no cambia su estado
El sistema SHALL responder HTTP 200 cuando se reabre una tarea que ya está pendiente, conservar `completed: false` e incluir el campo `message` con el texto `La tarea ya está pendiente`.

#### Scenario: Reabrir una tarea que ya está pendiente
- **WHEN** el usuario envía `PUT /tasks/{task_id}/reopen` para una tarea con `completed: false`
- **THEN** la API responde HTTP 200
- **AND** la tarea devuelta conserva `completed: false`
- **AND** la respuesta incluye `message` con el valor `La tarea ya está pendiente`

### Requirement: Reabrir una tarea inexistente devuelve 404
El sistema SHALL responder HTTP 404 cuando el identificador no corresponde a ninguna tarea, igual que la operación de completar.

#### Scenario: Reabrir con un id inexistente
- **WHEN** el usuario envía `PUT /tasks/{task_id}/reopen` con un id que no existe
- **THEN** la API responde HTTP 404
- **AND** no se modifica ninguna tarea
