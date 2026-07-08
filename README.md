# Selfwork FastAPI

Semplice API REST per la gestione di una lista di task, realizzata con FastAPI, Pydantic ed Enum. Usa un database in memoria (nessuna persistenza: i dati si resettano ad ogni riavvio).

## Avvio

```
poetry install
poetry run uvicorn selfworkfastapi.main:app --reload
```

Il server parte su http://127.0.0.1:8000

## Documentazione interattiva

Una volta avviato il server:
- Swagger UI: http://127.0.0.1:8000/docs — permette di testare le rotte direttamente dal browser tramite "Try it out"
- ReDoc: http://127.0.0.1:8000/redoc — documentazione di sola lettura, più discorsiva e dettagliata

Titolo, descrizione e contatti dell'API (visibili in cima a entrambe le pagine) sono definiti passando `title`, `description` e `contact` al costruttore `FastAPI(...)` in [main.py](src/selfworkfastapi/main.py). Ogni rotta espone inoltre:
- un `summary` (titolo breve mostrato accanto al metodo/path);
- una `description` presa automaticamente dalla docstring della funzione;
- una `response_description` (cosa rappresenta la risposta di successo).

I campi del modello `Task` hanno `title`/`description` tramite `Field(...)`, così anche gli schemi delle richieste/risposte risultano documentati.

## Rotte disponibili

| Metodo | Path             | Descrizione                                   |
|--------|------------------|------------------------------------------------|
| GET    | `/`              | Messaggio di benvenuto                          |
| GET    | `/tasks/`        | Elenca i task, filtrabili per `status`/`priority` |
| GET    | `/tasks/{id}`    | Recupera un task per id                         |
| POST   | `/tasks/`        | Crea un nuovo task                              |
| PUT    | `/tasks/{id}`    | Aggiorna un task esistente                      |
| DELETE | `/tasks/{id}`    | Elimina un task                                 |

## Modello Task

- `name`: stringa obbligatoria (1-100 caratteri)
- `description`: stringa opzionale (max 300 caratteri)
- `priority`: `low` | `medium` | `high` (default `medium`)
- `status`: `todo` | `in_progress` | `done` (default `todo`)

## Esempio

```
curl -X POST http://127.0.0.1:8000/tasks/ \
  -H "Content-Type: application/json" \
  -d '{"name": "Studiare FastAPI", "priority": "high"}'
```
