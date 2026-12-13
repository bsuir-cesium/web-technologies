from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse, Response
from fastapi.staticfiles import StaticFiles

from src.controllers import router
from src.core.auth import AuthRequiredError
from src.core.config import STATIC_DIR
from src.infra.db import close_connection, create_connection, create_tables


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    conn = await create_connection()
    await create_tables(conn)
    app.state.conn = conn
    try:
        yield
    finally:
        await close_connection(conn)


app = FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.include_router(router)


@app.exception_handler(AuthRequiredError)
async def auth_required_handler(request: Request, exc: AuthRequiredError) -> Response:
    return RedirectResponse(url="/login", status_code=303)
