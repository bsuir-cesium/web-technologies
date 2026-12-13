import mimetypes
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request, UploadFile, status
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse, Response

from src.core.auth import CurrentUser
from src.core.config import STORAGE_DIR
from src.core.dependencies import FilesRepoDep
from src.core.templates import templates
from src.infra.db import FileMeta

router = APIRouter()

TEXT_PREVIEW_BYTES = 2048


@dataclass(slots=True)
class FileView:
    meta: FileMeta
    is_image: bool
    is_text: bool
    preview_text: str | None


@router.get("/", response_class=HTMLResponse)
async def list_files(
    request: Request,
    user: CurrentUser,
    files: FilesRepoDep,
) -> HTMLResponse:
    metas = await files.list_by_owner(user.id)
    views = [_build_view(meta) for meta in metas]
    return templates.TemplateResponse(
        request,
        "index.html",
        {"current_user": user, "files": views},
    )


@router.post("/files")
async def upload_file(
    user: CurrentUser,
    files: FilesRepoDep,
    file: UploadFile,
) -> Response:
    original_name = file.filename or "unnamed"
    extension = Path(original_name).suffix
    stored_name = f"{uuid4().hex}{extension}"
    target_path = STORAGE_DIR / stored_name

    size = 0
    with target_path.open("wb") as out:
        while chunk := await file.read(1024 * 1024):
            out.write(chunk)
            size += len(chunk)

    content_type = file.content_type or _guess_content_type(original_name)

    await files.create(
        owner_id=user.id,
        original_name=original_name,
        stored_name=stored_name,
        content_type=content_type,
        size=size,
    )
    return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/files/{file_id}/download")
async def download_file(
    file_id: int,
    user: CurrentUser,
    files: FilesRepoDep,
) -> FileResponse:
    meta = await _require_own(file_id, user.id, files)
    return FileResponse(
        path=STORAGE_DIR / meta.stored_name,
        filename=meta.original_name,
        media_type=meta.content_type,
    )


@router.get("/files/{file_id}/preview")
async def preview_file(
    file_id: int,
    user: CurrentUser,
    files: FilesRepoDep,
) -> FileResponse:
    meta = await _require_own(file_id, user.id, files)
    return FileResponse(
        path=STORAGE_DIR / meta.stored_name,
        media_type=meta.content_type,
    )


@router.post("/files/{file_id}/delete")
async def delete_file(
    file_id: int,
    user: CurrentUser,
    files: FilesRepoDep,
) -> Response:
    meta = await files.get_by_id(file_id)
    if meta is not None and meta.owner_id == user.id:
        deleted = await files.delete(file_id, user.id)
        if deleted:
            try:
                (STORAGE_DIR / meta.stored_name).unlink()
            except FileNotFoundError:
                pass
    return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)


async def _require_own(file_id: int, owner_id: int, files: FilesRepoDep) -> FileMeta:
    meta = await files.get_by_id(file_id)
    if meta is None or meta.owner_id != owner_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")
    return meta


def _build_view(meta: FileMeta) -> FileView:
    is_image = meta.content_type.startswith("image/")
    is_text = meta.content_type.startswith("text/")
    preview_text: str | None = None
    if is_text:
        path = STORAGE_DIR / meta.stored_name
        try:
            with path.open("rb") as fp:
                raw = fp.read(TEXT_PREVIEW_BYTES)
            preview_text = raw.decode("utf-8", errors="replace")
        except OSError:
            preview_text = None
    return FileView(meta=meta, is_image=is_image, is_text=is_text, preview_text=preview_text)


def _guess_content_type(name: str) -> str:
    guess, _ = mimetypes.guess_type(name)
    return guess or "application/octet-stream"
