"""initial schema — all entities declared in plan.md §3-2.

실제 마이그레이션은 Base.metadata.create_all로 수행한다.
개발 간편화를 위한 단순 초기 리비전.

Revision ID: 0001_initial
Revises:
Create Date: 2025-12-31 00:00:00

"""
from __future__ import annotations

from typing import Sequence, Union

from alembic import op

from wuxia_engine.db.base import Base
from wuxia_engine.db import models  # noqa: F401

revision: str = "0001_initial"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind)


def downgrade() -> None:
    bind = op.get_bind()
    Base.metadata.drop_all(bind=bind)
