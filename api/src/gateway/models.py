import uuid
from datetime import datetime, timezone
from enum import Enum

from sqlalchemy import JSON, UUID, Boolean, DateTime, ForeignKey, Index, Integer, MetaData, String, TypeDecorator, text
from sqlalchemy.ext.asyncio import AsyncAttrs
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

convention = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s",
    "pk": "pk_%(table_name)s",
}


class GatewayBase(AsyncAttrs, DeclarativeBase):
    metadata = MetaData(naming_convention=convention)


class EntityMixin:
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    public_id: Mapped[uuid.UUID] = mapped_column(UUID, unique=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.now(timezone.utc), onupdate=None
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.now(timezone.utc), onupdate=datetime.now(timezone.utc)
    )


class Provider(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GEMINI = "gemini"


class ProviderSet(TypeDecorator):
    impl = JSON
    cache_ok = True

    def process_bind_param(self, value: set[Provider] | None, dialect):
        return None if value is None else [p.value for p in value]

    def process_result_value(self, value: list[str] | None, dialect) -> set[Provider] | None:
        return None if value is None else {Provider(v) for v in value}


class KeySettings(EntityMixin, GatewayBase):
    __tablename__ = "key_settings"
    __table_args__ = (
        Index("ix_key_settings_single_default", "is_default", unique=True, sqlite_where=text("is_default = 1")),
    )

    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    allowed_providers: Mapped[set[Provider]] = mapped_column(ProviderSet)
    allowed_endpoints: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)
    rate_limit_rpm: Mapped[int | None] = mapped_column(Integer, nullable=True)
    rate_limit_tpm: Mapped[int | None] = mapped_column(Integer, nullable=True)
    cost_limit_monthly: Mapped[int | None] = mapped_column(Integer, nullable=True)


class Key(EntityMixin, GatewayBase):
    __tablename__ = "keys"

    key_settings_id: Mapped[int] = mapped_column(ForeignKey("key_settings.id"), nullable=False)

    key_hash: Mapped[str] = mapped_column(String, unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    settings: Mapped["KeySettings"] = relationship()
