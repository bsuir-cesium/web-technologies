from typing import Annotated

from fastapi import Depends, HTTPException, Request, Response, status

from src.core.config import COOKIE_NAME, REMEMBER_MAX_AGE
from src.core.dependencies import UsersRepoDep
from src.core.security import decode_token, encode_token
from src.infra.db import User


class AuthRequiredError(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code=status.HTTP_303_SEE_OTHER,
            headers={"Location": "/login"},
            detail="Authentication required",
        )


async def get_current_user(request: Request, users: UsersRepoDep) -> User:
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        raise AuthRequiredError
    payload = decode_token(token)
    if not payload:
        raise AuthRequiredError
    sub = payload.get("sub")
    if not sub:
        raise AuthRequiredError
    try:
        user_id = int(sub)
    except TypeError, ValueError:
        raise AuthRequiredError from None
    user = await users.get_by_id(user_id)
    if user is None:
        raise AuthRequiredError
    return user


async def get_optional_user(request: Request, users: UsersRepoDep) -> User | None:
    try:
        return await get_current_user(request, users)
    except AuthRequiredError:
        return None


CurrentUser = Annotated[User, Depends(get_current_user)]
OptionalUser = Annotated[User | None, Depends(get_optional_user)]


def set_session_cookie(response: Response, user_id: int, *, remember: bool) -> None:
    token = encode_token(user_id, remember=remember)
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        max_age=REMEMBER_MAX_AGE if remember else None,
        httponly=True,
        samesite="lax",
        secure=False,
        path="/",
    )


def clear_session_cookie(response: Response) -> None:
    response.delete_cookie(COOKIE_NAME, path="/")
