import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    Uuid,
    func,
    true,
)
from sqlalchemy.dialects.postgresql import INET
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Role(Base):
    """Represents an application authorization role."""

    __tablename__ = "roles"

    __table_args__ = (
        CheckConstraint(
            "code ~ '^[A-Z][A-Z0-9_]*$'",
            name="code_format",
        ),
        CheckConstraint(
            "length(trim(name)) > 0",
            name="name_not_empty",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    code: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    
    users: Mapped[list["User"]] = relationship(
        back_populates="role",
        passive_deletes="all",
    )


class User(Base):
    """Represents an authenticated application user."""

    __tablename__ = "users"

    __table_args__ = (
        CheckConstraint(
            "username ~ '^[a-z0-9][a-z0-9_.-]{2,49}$'",
            name="username_format",
        ),
        CheckConstraint(
            "length(trim(full_name)) > 0",
            name="full_name_not_empty",
        ),
        CheckConstraint(
            "length(password_hash) > 0",
            name="password_hash_not_empty",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    role_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("roles.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
    )

    full_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    password_hash: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default=true(),
        nullable=False,
    )

    last_login_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    password_changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    role: Mapped["Role"] = relationship(
        back_populates="users",
    )

    sessions: Mapped[list["UserSession"]] = relationship(
        back_populates="user",
        passive_deletes="all",
    )


class UserSession(Base):
    """Represents a server-side authenticated user session."""

    __tablename__ = "user_sessions"

    __table_args__ = (
        CheckConstraint(
            "token_hash ~ '^[0-9a-f]{64}$'",
            name="token_hash_format",
        ),
        CheckConstraint(
            "csrf_token ~ '^[A-Za-z0-9_-]{43}$'",
            name="csrf_token_format",
        ),
        CheckConstraint(
            "expires_at > created_at",
            name="expiration_after_creation",
        ),
        CheckConstraint(
            "last_activity_at >= created_at",
            name="activity_after_creation",
        ),
        CheckConstraint(
            "last_activity_at <= expires_at",
            name="activity_before_expiration",
        ),
        CheckConstraint(
            "revoked_at IS NULL OR revoked_at >= created_at",
            name="revocation_after_creation",
        ),
        Index(
            "ix_user_sessions_user_id_revoked_at",
            "user_id",
            "revoked_at",
        ),
        Index(
            "ix_user_sessions_expires_at",
            "expires_at",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    token_hash: Mapped[str] = mapped_column(
        String(64),
        unique=True,
        nullable=False,
    )

    csrf_token: Mapped[str] = mapped_column(
        String(43),
        nullable=False,
    )

    ip_address: Mapped[str | None] = mapped_column(
        INET,
        nullable=True,
    )

    user_agent: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    last_activity_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    revoked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    user: Mapped["User"] = relationship(
        back_populates="sessions",
    )


class AuthRateLimit(Base):
    """Tracks authentication failures and temporary cooldowns."""

    __tablename__ = "auth_rate_limits"

    __table_args__ = (
        CheckConstraint(
            "scope IN ('ACCOUNT', 'IP')",
            name="scope_valid",
        ),
        CheckConstraint(
            "identifier_hash ~ '^[0-9a-f]{64}$'",
            name="identifier_hash_format",
        ),
        CheckConstraint(
            "failed_attempts >= 0",
            name="failed_attempts_non_negative",
        ),
        CheckConstraint(
            "blocked_until IS NULL OR "
            "blocked_until >= window_started_at",
            name="blocked_until_valid",
        ),
        UniqueConstraint(
            "scope",
            "identifier_hash",
            name="uq_auth_rate_limits_scope_identifier_hash",
        ),
        Index(
            "ix_auth_rate_limits_updated_at",
            "updated_at",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    scope: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    identifier_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
    )

    failed_attempts: Mapped[int] = mapped_column(
        Integer,
        default=0,
        server_default="0",
        nullable=False,
    )

    window_started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    blocked_until: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

