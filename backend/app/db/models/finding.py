import uuid
import enum
from datetime import datetime, timezone
from sqlalchemy import String, DateTime, Text, Float, ForeignKey, Enum as PgEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from ...db.base import Base


class Severity(str, enum.Enum):
    high = "high"
    medium = "medium"
    low = "low"
    na = "na"


class FindingStatus(str, enum.Enum):
    open = "open"
    not_a_finding = "not_a_finding"
    not_applicable = "not_applicable"
    not_reviewed = "not_reviewed"


class Finding(Base):
    __tablename__ = "findings"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    stig_package_id: Mapped[str] = mapped_column(ForeignKey("stig_packages.id"), nullable=False, index=True)
    rule_id: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    vuln_id: Mapped[str] = mapped_column(String(100), nullable=False)
    group_id: Mapped[str] = mapped_column(String(100), nullable=False)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    check_text: Mapped[str] = mapped_column(Text, nullable=True)
    fix_text: Mapped[str] = mapped_column(Text, nullable=True)
    severity: Mapped[Severity] = mapped_column(PgEnum(Severity, name="severity"), nullable=False)
    status: Mapped[FindingStatus] = mapped_column(
        PgEnum(FindingStatus, name="findingstatus"), default=FindingStatus.not_reviewed
    )
    ai_draft: Mapped[str] = mapped_column(Text, nullable=True)
    ai_confidence: Mapped[float] = mapped_column(Float, nullable=True)
    reviewer_notes: Mapped[str] = mapped_column(Text, nullable=True)
    approved_by: Mapped[str] = mapped_column(String, ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    stig_package: Mapped["StigPackage"] = relationship("StigPackage", back_populates="findings")
