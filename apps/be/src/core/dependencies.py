"""Shared FastAPI dependencies."""
from typing import Annotated

from fastapi import Depends

from src.core import settings


def get_settings():
    """Dependency to inject settings into route handlers."""
    return settings


SettingsDep = Annotated[type[settings], Depends(get_settings)]