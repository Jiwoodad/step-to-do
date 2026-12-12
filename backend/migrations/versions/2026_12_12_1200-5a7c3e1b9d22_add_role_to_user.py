"""add role to User

Revision ID: 5a7c3e1b9d22
Revises: 8d2e4b6a9f15
Create Date: 2026-12-12 12:00:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5a7c3e1b9d22'
down_revision: Union[str, Sequence[str], None] = '8d2e4b6a9f15'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # 기존 사용자는 모두 USER가 된다
    op.add_column(
        'User',
        sa.Column(
            'role',
            sa.Enum('ADMIN', 'USER', name='role'),
            server_default='USER',
            nullable=False,
        ),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('User', 'role')
