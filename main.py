from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI(title="Meu TODO API (FastAPI)", version="1.0.0",
              description="API simples de tarefas com FastAPI + OpenAPI/Swagger")

class Todo(BaseModel):
    id: int
    title: str
    done: bool = False

class NewTodo(BaseModel):
    title: str

class UpdateTodo(BaseModel):
    title: Optional[str] = None
    done: Optional[bool] = None

# "Banco" em memória
todos: List[Todo] = [
    Todo(id=1, title="Aprender FastAPI", done=False),
    Todo(id=2, title="Importar OpenAPI no Orchestrate", done=True),
]
current_id = max(t.id for t in todos) if todos else 0

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/todos", response_model=List[Todo])
def list_todos():
    return todos

@app.post("/todos", response_model=Todo, status_code=201)
def create_todo(body: NewTodo):
    global current_id
    current_id += 1
    todo = Todo(id=current_id, title=body.title, done=False)
    todos.append(todo)
    return todo

@app.get("/todos/{id}", response_model=Todo)
def get_todo(id: int):
    for t in todos:
        if t.id == id:
            return t
    raise HTTPException(status_code=404, detail="não encontrado")

@app.put("/todos/{id}", response_model=Todo)
def update_todo(id: int, body: UpdateTodo):
    for idx, t in enumerate(todos):
        if t.id == id:
            if body.title is not None:
                t.title = body.title
            if body.done is not None:
                t.done = body.done
            todos[idx] = t
            return t
    raise HTTPException(status_code=404, detail="não encontrado")

@app.delete("/todos/{id}", status_code=204)
def delete_todo(id: int):
    global todos
    before = len(todos)
    todos = [t for t in todos if t.id != id]
    if len(todos) == before:
        raise HTTPException(status_code=404, detail="não encontrado")
    return