# Централизованная загрузка моделей SQLAlchemy

from app.db.database import Base

from app.models.user import User
from app.models.category import Category
from app.models.task import Task

from app.models.role import Role
from app.models.task_group import TaskGroup
from app.models.group_member import GroupMember
from app.models.assignment import Assignment
