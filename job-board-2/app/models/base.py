from sqlmodel import SQLModel,Field
from datetime import datetime
from typing import Optional

class BaseTable(SQLModel):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

