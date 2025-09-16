from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI(
    title="Minha API de Tarefas (FastAPI)",
    version="1.0.0",
    description="API simples para gerenciar tarefas com FastAPI + OpenAPI/Swagger"
)

class Tarefa(BaseModel):
    id: int
    titulo: str
    concluida: bool = False

class NovaTarefa(BaseModel):
    titulo: str

class AtualizarTarefa(BaseModel):
    titulo: Optional[str] = None
    concluida: Optional[bool] = None

# "Banco" em memória
tarefas: List[Tarefa] = [
    Tarefa(id=1, titulo="Aprender FastAPI", concluida=False),
    Tarefa(id=2, titulo="Importar OpenAPI no Orchestrate", concluida=True),
]
current_id = max(t.id for t in tarefas) if tarefas else 0

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/tarefas", response_model=List[Tarefa])
def listar_tarefas():
    return tarefas

@app.post("/tarefas", response_model=Tarefa, status_code=201)
def criar_tarefa(body: NovaTarefa):
    global current_id
    current_id += 1
    tarefa = Tarefa(id=current_id, titulo=body.titulo, concluida=False)
    tarefas.append(tarefa)
    return tarefa

@app.get("/tarefas/{id}", response_model=Tarefa)
def obter_tarefa(id: int):
    for t in tarefas:
        if t.id == id:
            return t
    raise HTTPException(status_code=404, detail="Tarefa não encontrada")

@app.put("/tarefas/{id}", response_model=Tarefa)
def atualizar_tarefa(id: int, body: AtualizarTarefa):
    for idx, t in enumerate(tarefas):
        if t.id == id:
            if body.titulo is not None:
                t.titulo = body.titulo
            if body.concluida is not None:
                t.concluida = body.concluida
            tarefas[idx] = t
            return t
    raise HTTPException(status_code=404, detail="Tarefa não encontrada")

@app.delete("/tarefas/{id}", status_code=204)
def deletar_tarefa(id: int):
    global tarefas
    before = len(tarefas)
    tarefas = [t for t in tarefas if t.id != id]
    if len(tarefas) == before:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    return