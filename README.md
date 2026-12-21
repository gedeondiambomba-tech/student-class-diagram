# Student System

Simple Python project combining a domain model (`Course`, `Student`), unit tests with `pytest`, a `FastAPI` REST API, and a lightweight HTML/JS web UI.

## Run tests
python -m pytest -v

## Run the server
python -m uvicorn api:app --reload
- Web UI: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
- Swagger docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
