"""Greedy interval/meeting scheduling algorithms built from scratch."""

from .scheduler import Interval, min_resources_required, select_max_activities

__version__ = "0.1.0"

__all__ = ["Interval", "min_resources_required", "select_max_activities"]
