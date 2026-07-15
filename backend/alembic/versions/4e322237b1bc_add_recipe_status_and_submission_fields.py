"""add recipe status and submission fields

Revision ID: 4e322237b1bc
Revises: 31728e4ba6d5
Create Date: 2026-06-24 09:25:44.543032

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '4e322237b1bc'
down_revision: Union[str, None] = '31728e4ba6d5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    recipe_status = postgresql.ENUM('pending', 'approved', 'rejected', name='recipe_status')
    recipe_status.create(op.get_bind(), checkfirst=True)
    op.add_column('recipe', sa.Column('status', recipe_status, server_default='approved', nullable=False))
    op.add_column('recipe', sa.Column('submitted_by_id', sa.UUID(), nullable=True))
    op.add_column('recipe', sa.Column('submission_ingredients', postgresql.JSONB(astext_type=sa.Text()), nullable=True))
    op.create_foreign_key(None, 'recipe', 'user', ['submitted_by_id'], ['user_id'], ondelete='SET NULL')


def downgrade() -> None:
    op.drop_constraint(None, 'recipe', type_='foreignkey')
    op.drop_column('recipe', 'submission_ingredients')
    op.drop_column('recipe', 'submitted_by_id')
    op.drop_column('recipe', 'status')
    postgresql.ENUM(name='recipe_status').drop(op.get_bind(), checkfirst=True)
