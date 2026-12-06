# Tasks

## 1. Implementación

- [ ] 1.1 Extraer en `main.py` el helper `find_task` (mismo bucle y mismo 404 que usa hoy `complete_task`) y hacer que `complete_task` lo use; verificar que `PUT /complete` sigue devolviendo `completed: true` y 404 para un id inexistente
- [ ] 1.2 Añadir la ruta `PUT /tasks/{task_id}/reopen` con la función `reopen_task` usando `find_task`, e implementar el caso de tarea completada (pasa a `completed: false`, sin `message`); verificar que aparece en `http://127.0.0.1:8000/docs` y responde HTTP 200
- [ ] 1.3 Implementar el caso de tarea ya pendiente (sin escribir el estado, con `message: "La tarea ya está pendiente"` solo en la respuesta) y verificar que `GET /tasks` no muestra `message` en la tarea guardada
- [ ] 1.4 Verificar que `PUT /reopen` con un id inexistente responde HTTP 404 gracias al helper

## 2. Verificación de los escenarios en Swagger UI

- [ ] 2.1 Escenario 1: `POST /tasks`, `PUT /complete` y `PUT /reopen`; comprobar HTTP 200, `completed: false`, sin `message`, y confirmar con `GET /tasks`
- [ ] 2.2 Escenario 2: repetir `PUT /reopen` con el mismo id; comprobar HTTP 200, `completed: false` y `message: "La tarea ya está pendiente"`
- [ ] 2.3 Escenario 3: `PUT /reopen` con un id inexistente; comprobar HTTP 404
- [ ] 2.4 Comprobar que `POST /tasks`, `GET /tasks` y `PUT /complete` siguen funcionando igual tras el refactor
