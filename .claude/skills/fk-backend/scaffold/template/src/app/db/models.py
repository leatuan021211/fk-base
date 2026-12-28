"""Imports every feature's models so ``Base.metadata`` is complete for Alembic.

fk-backend/feature adds one import line per feature below the marker.
"""

from app.db.base import Base

# [fk-py-feature] feature models

__all__ = ["Base"]
