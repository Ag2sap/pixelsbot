"""SQLite persistence for observer detections."""
from __future__ import annotations
import sqlite3
from pathlib import Path
from typing import Iterable
from pixelsbot.vision import Detection

class DetectionStore:
    def __init__(self, database: str | Path) -> None:
        self.database = Path(database)
        self.database.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS detections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                captured_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                template TEXT NOT NULL, confidence REAL NOT NULL,
                x INTEGER NOT NULL, y INTEGER NOT NULL,
                width INTEGER NOT NULL, height INTEGER NOT NULL)""")

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.database)
        db.row_factory = sqlite3.Row
        return db

    def add_many(self, detections: Iterable[Detection]) -> int:
        rows = [(d.template,d.confidence,d.x,d.y,d.width,d.height) for d in detections]
        if not rows:
            return 0
        with self._connect() as db:
            db.executemany("INSERT INTO detections (template,confidence,x,y,width,height) VALUES (?,?,?,?,?,?)", rows)
        return len(rows)

    def recent(self, limit: int = 50) -> list[dict[str, object]]:
        limit = max(1, min(int(limit), 500))
        with self._connect() as db:
            rows = db.execute("SELECT id,captured_at,template,confidence,x,y,width,height FROM detections ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(row) for row in rows]

    def count(self) -> int:
        with self._connect() as db:
            return int(db.execute("SELECT COUNT(*) FROM detections").fetchone()[0])
