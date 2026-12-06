from fastapi import FastAPI, HTTPException
from pydantic import BaseModel 

app = FastAPI(title="Task Manager API")
tasks = []

@app.get("/tasks")
def list_tasks():
    return tasks

class TaskCreate(BaseModel):
    title: str

@app.post("/tasks")
def create_task(data: TaskCreate):
    task = {
        "id": len(tasks) + 1,
        "title" : data.title,
        "completed" : False,
    }
    tasks.append(task)
    return task

def find_task(task_id: int):
    # Busca la tarea por id; si no existe, responde 404 (única regla de búsqueda)
    for task in tasks:
        if task["id"] == task_id:
            return task
    raise HTTPException(status_code=404, detail="Tarea no econtrada")

@app.put("/tasks/{task_id}/complete")
def complete_task(task_id:int):
    task = find_task(task_id)
    task["completed"] = True
    return task

@app.put("/tasks/{task_id}/reopen")
def reopen_task(task_id: int):
    task = find_task(task_id)
    if not task["completed"]:
        # Ya está pendiente: no se escribe nada; el aviso va solo en la respuesta
        return {**task, "message": "La tarea ya está pendiente"}
    task["completed"] = False
    return task

