import shutil
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.db.session import get_db
from app.models import Attachment, User
from app.schemas.attachments import AttachmentRead

router = APIRouter()


@router.post("/upload", response_model=AttachmentRead, status_code=status.HTTP_201_CREATED)
def upload_attachment(
    file: UploadFile = File(...),
    run_id: int | None = Form(default=None),
    nonconformity_id: int | None = Form(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> AttachmentRead:
    settings = get_settings()
    upload_dir = Path(settings.upload_path)
    upload_dir.mkdir(parents=True, exist_ok=True)

    suffix = Path(file.filename or "").suffix
    stored_name = f"{uuid4().hex}{suffix}"
    stored_path = upload_dir / stored_name

    try:
        with stored_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Falha ao salvar arquivo") from exc
    finally:
        file.file.close()

    attachment = Attachment(
        run_id=run_id,
        nonconformity_id=nonconformity_id,
        original_filename=file.filename or stored_name,
        stored_path=str(stored_path.as_posix()),
        mime_type=file.content_type,
        uploaded_by_id=current_user.id,
    )
    db.add(attachment)
    db.commit()
    db.refresh(attachment)

    return AttachmentRead.model_validate(attachment)
