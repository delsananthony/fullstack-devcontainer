import os

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.exceptions import TodoNotFoundError
from app.logging_config import setup_logging
from app.middleware.error_handling import ErrorHandlingMiddleware
from app.middleware.request_logging import RequestLoggingMiddleware
from app.routes import health, todo

setup_logging()

CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if origin.strip()
]

app = FastAPI()

# The last middleware added is the outermost. CORS goes last so that error
# responses also get CORS headers.
app.add_middleware(ErrorHandlingMiddleware)
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Content-Type"],
)


@app.exception_handler(TodoNotFoundError)
def todo_not_found(request: Request, exc: TodoNotFoundError) -> JSONResponse:
    return JSONResponse({"detail": "Todo not found"}, status.HTTP_404_NOT_FOUND)


app.include_router(health.router)
app.include_router(todo.router)
