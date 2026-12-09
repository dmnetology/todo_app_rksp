"""Add task indexes (фильтры и сортировка — работа №6)

Revision ID: f8a2c4e6b9d1
Revises: 54fcdf700bbd
Create Date: 2026-12-08 11:40:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f8a2c4e6b9d1'
down_revision: Union[str, None] = '54fcdf700bbd'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# Индексы добавляются ручной миграцией
def upgrade() -> None:
    op.create_index("idx_tasks_owner", "tasks", ["owner_id"])
    op.create_index("idx_tasks_category", "tasks", ["category_id"])
    op.create_index("idx_tasks_is_completed", "tasks", ["is_completed"])
    op.create_index("idx_tasks_priority", "tasks", ["priority"])
    op.create_index("idx_tasks_due_date", "tasks", ["due_date"])
    # опционально при большом объёме (PostgreSQL, pg_trgm):

    #   CREATE EXTENSION IF NOT EXISTS pg_trgm;
    #   op.create_index("idx_tasks_title_trgm", "tasks", ["title"],
    #                   postgresql_using="gin",
    #                   postgresql_ops={"title": "gin_trgm_ops"})


def downgrade() -> None:
    op.drop_index("idx_tasks_due_date", table_name="tasks")
    op.drop_index("idx_tasks_priority", table_name="tasks")
    op.drop_index("idx_tasks_is_completed", table_name="tasks")
    op.drop_index("idx_tasks_category", table_name="tasks")
    op.drop_index("idx_tasks_owner", table_name="tasks")
