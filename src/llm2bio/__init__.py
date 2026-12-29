"""Evaluate reader responses and verify published score summaries."""

from .registry import Recipe, Registry, tasks
from .results import catalog, verify

__version__ = "0.1.0"
__all__ = ["Recipe", "Registry", "catalog", "tasks", "verify"]
