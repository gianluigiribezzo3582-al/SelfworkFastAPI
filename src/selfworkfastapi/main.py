from enum import Enum
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="Selfwork FastAPI",
    description=(
        "API di esempio per la gestione di una semplice lista di task. "
        "Realizzata per esercitarsi con FastAPI, Pydantic ed Enum: "
        "i dati sono conservati in memoria e vengono persi ad ogni riavvio."
    ),
    version="0.1.0",
    contact={"name": "Gianluigi Ribezzo", "email": "gianluigiribezzo3582@gmail.com"},
)


class Priority(str, Enum):
    """Livello di priorità assegnabile a un task."""

    low = "low"
    medium = "medium"
    high = "high"


class Status(str, Enum):
    """Stato di avanzamento di un task."""

    todo = "todo"
    in_progress = "in_progress"
    done = "done"


class Task(BaseModel):
    """Dati di un task inviati dal client (creazione/aggiornamento)."""

    name: str = Field(
        ..., min_length=1, max_length=100, title="Nome", description="Titolo breve del task."
    )
    description: str | None = Field(
        None, max_length=300, title="Descrizione", description="Dettagli opzionali sul task."
    )
    priority: Priority = Field(
        Priority.medium, description="Priorità del task: low, medium o high."
    )
    status: Status = Field(
        Status.todo, description="Stato di avanzamento: todo, in_progress o done."
    )


class TaskOut(Task):
    """Task così come restituito dall'API, comprensivo di id univoco."""

    id: int = Field(..., description="Identificativo univoco del task.")


tasks_db: dict[int, Task] = {
    1: Task(name="Studiare FastAPI", priority=Priority.high, status=Status.in_progress),
    2: Task(name="Fare la spesa", priority=Priority.low, status=Status.todo),
}
next_id = 3


@app.get("/", summary="Messaggio di benvenuto", response_description="Messaggio testuale di stato")
async def root():
    """Endpoint di base, utile per verificare che il server sia attivo."""
    return {"message": "Selfwork FastAPI is running"}


@app.get(
    "/tasks/",
    response_model=list[TaskOut],
    summary="Elenca i task",
    response_description="Lista dei task che rispettano i filtri indicati",
)
async def read_tasks(status: Status | None = None, priority: Priority | None = None):
    """Restituisce tutti i task, con la possibilità di filtrare per `status` e/o `priority`."""
    results = list(tasks_db.items())
    if status is not None:
        results = [(tid, t) for tid, t in results if t.status == status]
    if priority is not None:
        results = [(tid, t) for tid, t in results if t.priority == priority]
    return [TaskOut(id=tid, **t.model_dump()) for tid, t in results]


@app.get(
    "/tasks/{task_id}",
    response_model=TaskOut,
    summary="Recupera un task",
    response_description="Il task richiesto",
)
async def read_task(task_id: int):
    """Restituisce il task con l'id indicato, o 404 se non esiste."""
    task = tasks_db.get(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task non trovato")
    return TaskOut(id=task_id, **task.model_dump())


@app.post(
    "/tasks/",
    response_model=TaskOut,
    status_code=201,
    summary="Crea un nuovo task",
    response_description="Il task appena creato, con il suo id",
)
async def create_task(task: Task):
    """Crea un nuovo task e lo aggiunge alla lista, assegnandogli un id univoco."""
    global next_id
    tasks_db[next_id] = task
    created = TaskOut(id=next_id, **task.model_dump())
    next_id += 1
    return created


@app.put(
    "/tasks/{task_id}",
    response_model=TaskOut,
    summary="Aggiorna un task esistente",
    response_description="Il task aggiornato",
)
async def update_task(task_id: int, task: Task):
    """Sostituisce interamente i dati del task con l'id indicato, o 404 se non esiste."""
    if task_id not in tasks_db:
        raise HTTPException(status_code=404, detail="Task non trovato")
    tasks_db[task_id] = task
    return TaskOut(id=task_id, **task.model_dump())


@app.delete(
    "/tasks/{task_id}",
    status_code=204,
    summary="Elimina un task",
    response_description="Nessun contenuto: il task è stato eliminato",
)
async def delete_task(task_id: int):
    """Elimina il task con l'id indicato, o restituisce 404 se non esiste."""
    if task_id not in tasks_db:
        raise HTTPException(status_code=404, detail="Task non trovato")
    del tasks_db[task_id]
