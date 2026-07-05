"""Export a static JSON snapshot of the whole API for the frontend fallback.

Writes real engine output (overview, fixtures, per-league standings, per-fixture
match pages) into ``frontend/public/data`` so the UI renders identically whether
or not the Python backend is running. Single source of truth: the engine.

    python -m scripts.export_snapshot
"""

from __future__ import annotations

import json
from pathlib import Path

from app.services.analytics import get_service

OUT = Path(__file__).resolve().parents[2] / "frontend" / "public" / "data"


def _dump(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if hasattr(payload, "model_dump"):
        data = payload.model_dump()
    elif isinstance(payload, list):
        data = [p.model_dump() if hasattr(p, "model_dump") else p for p in payload]
    else:
        data = payload
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def main() -> None:
    svc = get_service()
    OUT.mkdir(parents=True, exist_ok=True)

    _dump(OUT / "overview.json", svc.overview())
    _dump(OUT / "leagues.json", svc.leagues())
    _dump(OUT / "fixtures.json", svc.fixtures())

    for lg in svc.store.leagues():
        _dump(OUT / "standings" / f"{lg.id}.json", svc.standings(lg.id))

    count = 0
    for f in svc.store.all_fixtures():
        _dump(OUT / "matches" / f"{f.id}.json", svc.match_page(f.id))
        count += 1

    for team in svc.store.all_teams():
        _dump(OUT / "teams" / f"{team.id}.json", svc.team_detail(team.id))

    print(f"Snapshot written to {OUT}")
    print(f"  overview.json, leagues.json, fixtures.json")
    print(f"  {len(svc.store.leagues())} standings, {count} match pages, {len(svc.store.all_teams())} teams")


if __name__ == "__main__":
    main()
