from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AttachmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    run_id: int | None = None
    nonconformity_id: int | None = None
    original_filename: str
    stored_path: str
    mime_type: str | None = None
    uploaded_by_id: int
    created_at: datetime
