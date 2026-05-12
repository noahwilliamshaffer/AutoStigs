import uuid
from datetime import datetime, timezone
from sqlalchemy import String, DateTime, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from ...db.base import Base


class StigPackage(Base):
    __tablename__ = "stig_packages"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    version: Mapped[str] = mapped_column(String(50), nullable=False)
    release: Mapped[str] = mapped_column(String(50), nullable=False)
    benchmark_id: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    stig_type: Mapped[str] = mapped_column(String(100), nullable=False)
    raw_xml: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    findings: Mapped[list["Finding"]] = relationship("Finding", back_populates="stig_package")
