"""Data layer — a deterministic realistic universe + repository.

The generator is one implementation of the engine's ``MatchDataSource``
protocol. Swapping in a real provider (API-Football, StatsBomb, Understat) means
writing another adapter with the same shape — nothing in the ML layer changes.
"""

from app.data.store import DataStore, get_store

__all__ = ["DataStore", "get_store"]
