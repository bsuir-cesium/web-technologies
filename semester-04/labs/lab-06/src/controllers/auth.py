from typing import Annotated

from fastapi import APIRouter, Form, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from mysql.connector.errors import IntegrityError

from src.core.auth import clear_session_cookie, set_session_cookie
from src.core.dependencies import UsersRepoDep
from src.core.security import hash_password, verify_password
from src.core.templates import templates

router = APIRouter()


@router.get("/register", response_class=HTMLResponse)
async def register_form(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request, "auth/register.html", {"error": None})


@router.post("/register")
async def register_submit(
    request: Request,
    users: UsersRepoDep,
    username: Annotated[str, Form()],
    password: Annotated[str, Form()],
    password_confirm: Annotated[str, Form()],
) -> Response:
    username = username.strip()
    error: str | None = None
    if not username or not password:
        error = "Логин и пароль обязательны."
    elif len(username) > 64:
        error = "Логин не должен превышать 64 символа."
    elif password != password_confirm:
        error = "Пароли не совпадают."
    elif len(password) < 6:
        error = "Пароль должен быть не короче 6 символов."

    if error is None:
        try:
            user = await users.create(username, hash_password(password))
        except IntegrityError:
            error = "Пользователь с таким логином уже существует."
        else:
            response = RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
            set_session_cookie(response, user.id, remember=False)
            return response

    return templates.TemplateResponse(
        request,
        "auth/register.html",
        {"error": error, "username": username},
        status_code=status.HTTP_400_BAD_REQUEST,
    )


@router.get("/login", response_class=HTMLResponse)
async def login_form(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request, "auth/login.html", {"error": None})


@router.post("/login")
async def login_submit(
    request: Request,
    users: UsersRepoDep,
    username: Annotated[str, Form()],
    password: Annotated[str, Form()],
    remember: Annotated[bool, Form()] = False,
) -> Response:
    username = username.strip()
    user = await users.get_by_username(username)
    if user is None or not verify_password(password, user.password_hash):
        return templates.TemplateResponse(
            request,
            "auth/login.html",
            {"error": "Неверный логин или пароль.", "username": username},
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    response = RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
    set_session_cookie(response, user.id, remember=remember)
    return response


@router.post("/logout")
async def logout() -> Response:
    response = RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    clear_session_cookie(response)
    return response
