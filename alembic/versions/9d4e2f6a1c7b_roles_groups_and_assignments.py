"""roles, groups and assignments

Revision ID: 9d4e2f6a1c7b
Revises: f8a2c4e6b9d1
Create Date: 2026-12-09 12:00:00.000000

Совместное планирование: справочник roles, группы, участники и поручения
(листинги приложения А работы №3). Колонки users (role_id, created_at)
заполняются значениями по умолчанию для существующих записей
(role_id = 1 — стартовая роль user из справочника).

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '9d4e2f6a1c7b'
down_revision: Union[str, None] = 'f8a2c4e6b9d1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Справочник ролей (листинг А.1 работы №3).
    op.create_table('roles',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('kind', sa.Enum('user', 'organizer', 'admin', name='rolekind'), nullable=False),
    sa.Column('description', sa.String(length=200), nullable=True),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('kind')
    )
    op.create_index(op.f('ix_roles_id'), 'roles', ['id'], unique=False)

    # Seed справочника — три записи (данные из тестовой схемы ПР2).
    roles_table = sa.table(
        'roles',
        sa.column('id', sa.Integer),
        sa.column('kind', sa.String),
        sa.column('description', sa.String),
    )
    op.bulk_insert(roles_table, [
        {"id": 1, "kind": "user", "description": "Обычный пользователь: ведёт личные задачи и категории"},
        {"id": 2, "kind": "organizer", "description": "Роль совместных списков дел в группах"},
        {"id": 3, "kind": "admin", "description": "Администратор системы: управление учётными записями и восстановление данных"},
    ])

    # Расширение users до состава ER работы №2 (листинг Б.3):
    # для существующих записей — стартовая роль user и время сейчас.
    op.add_column('users', sa.Column('role_id', sa.Integer(), server_default='1', nullable=False))
    op.add_column('users', sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False))
    op.create_foreign_key('fk_users_role_id', 'users', 'roles', ['role_id'], ['id'])

    # Пара (таблица, индекс) по логину приводится к именам схемы ПР2:
    # уникальность остаётся, индекс получает каноническое имя idx_users_login.
    op.drop_index(op.f('ix_users_login'), table_name='users')
    op.create_unique_constraint('uq_users_login', 'users', ['login'])
    op.create_index('idx_users_login', 'users', ['login'], unique=False)

    # CHECK длительностей — схема работы №2 (листинг Б.2).
    op.create_check_constraint('ck_tasks_estimated_minutes', 'tasks', 'estimated_minutes IS NULL OR estimated_minutes > 0')
    op.create_check_constraint('ck_tasks_actual_minutes', 'tasks', 'actual_minutes IS NULL OR actual_minutes > 0')

    # Группы (листинг А.2).
    op.create_table('task_groups',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('name', sa.String(length=100), nullable=False),
    sa.Column('kind', sa.Enum('family', 'study', 'work', name='groupkind'), nullable=False),
    sa.Column('creator_id', sa.Integer(), nullable=False),
    sa.Column('created_at', sa.DateTime(), nullable=False),
    sa.ForeignKeyConstraint(['creator_id'], ['users.id'] ),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_task_groups_id'), 'task_groups', ['id'], unique=False)

    # Участники групп (листинг А.3, составной первичный ключ).
    op.create_table('group_members',
    sa.Column('group_id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('kind', sa.Enum('organizer', 'member', name='memberkind'), nullable=False),
    sa.Column('joined_at', sa.DateTime(), nullable=False),
    sa.ForeignKeyConstraint(['group_id'], ['task_groups.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('group_id', 'user_id')
    )
    op.create_index('idx_members_user', 'group_members', ['user_id'], unique=False)

    # Поручения (листинг А.4; уникальность uq_task_executor).
    op.create_table('assignments',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('task_id', sa.Integer(), nullable=False),
    sa.Column('executor_id', sa.Integer(), nullable=False),
    sa.Column('group_id', sa.Integer(), nullable=False),
    sa.Column('status', sa.Enum('assigned', 'in_progress', 'done', 'rejected', name='assignmentstatus'), nullable=False),
    sa.Column('assigned_at', sa.DateTime(), nullable=False),
    sa.Column('due_date', sa.DateTime(), nullable=True),
    sa.ForeignKeyConstraint(['executor_id'], ['users.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['group_id'], ['task_groups.id'] ),
    sa.ForeignKeyConstraint(['task_id'], ['tasks.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('task_id', 'executor_id', name='uq_task_executor')
    )
    op.create_index(op.f('ix_assignments_id'), 'assignments', ['id'], unique=False)
    op.create_index('idx_assignments_task', 'assignments', ['task_id'], unique=False)
    op.create_index('idx_assignments_executor', 'assignments', ['executor_id'], unique=False)


def downgrade() -> None:
    op.drop_index('idx_assignments_executor', table_name='assignments')
    op.drop_index('idx_assignments_task', table_name='assignments')
    op.drop_index(op.f('ix_assignments_id'), table_name='assignments')
    op.drop_table('assignments')
    op.drop_table('group_members')
    op.drop_table('task_groups')

    op.drop_constraint('ck_tasks_actual_minutes', 'tasks', type_='check')
    op.drop_constraint('ck_tasks_estimated_minutes', 'tasks', type_='check')

    op.drop_index('idx_users_login', table_name='users')
    op.drop_constraint('uq_users_login', 'users', type_='unique')
    op.create_index(op.f('ix_users_login'), 'users', ['login'], unique=True)

    op.drop_constraint('fk_users_role_id', 'users', type_='foreignkey')
    op.drop_column('users', 'created_at')
    op.drop_column('users', 'role_id')
    op.drop_table('roles')
