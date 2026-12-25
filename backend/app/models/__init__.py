"""Import every table model here.

Alembic looks at SQLModel.metadata to see which tables should exist. A model
is only registered there once its module has been imported, so alembic/env.py
imports this package. Add one line per new model (Pet in Week 8, and so on).
"""
from app.models.user import User

__all__ = ["User"]