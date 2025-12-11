import enum
from sqlmodel import Field, Relationship
from typing import Optional, TYPE_CHECKING
from app.models.base import BaseTable

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.jobs import Job


class ApplicationStatus(str, enum.Enum):
    PENDING = "pending"
    REJECTED = "rejected"
    APPROVED = "approved"


class Application(BaseTable, table=True):

    cover_letter: Optional[str] = None
    resume_url: Optional[str] = None
    is_reviewed: Optional[bool] = Field(default=False)

    status: ApplicationStatus = Field(default=ApplicationStatus.PENDING)

    # Relationships : User -> Application : One to Many
    user_id: int = Field(foreign_key="user.id", ondelete="CASCADE")
    user: Optional["User"] = Relationship(
        back_populates="applications",
        sa_relationship_kwargs={"foreign_keys": "[Application.user_id]"},
    )

    # Relationships : Job -> Application : One to Many
    job_id: int = Field(foreign_key="job.id", ondelete="CASCADE")
    job: Optional["Job"] = Relationship(
        back_populates="applications",
        sa_relationship_kwargs={"foreign_keys": "[Application.job_id]"},
    )
