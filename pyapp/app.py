from __future__ import annotations
from datetime import datetime, timedelta
from dataclasses import dataclass
import os
import sqlite3
from typing import Any, Dict, List, Optional, Tuple

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from pydantic import BaseModel, Field, ValidationError, ConfigDict

APP_ROOT = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(APP_ROOT)
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')
PUBLIC_DIR = os.path.join(PROJECT_ROOT, 'public')
DB_PATH = os.path.join(DATA_DIR, 'app.db')

os.makedirs(DATA_DIR, exist_ok=True)

# --- DB helpers ---

def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, detect_types=sqlite3.PARSE_DECLTYPES)
    conn.row_factory = sqlite3.Row
    return conn

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS teams (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS facilities (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS bookings (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  team_id INTEGER NOT NULL,
  facility_id INTEGER NOT NULL,
  start_time TEXT NOT NULL,
  end_time TEXT NOT NULL,
  notes TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT NOT NULL DEFAULT (datetime('now')),
  FOREIGN KEY(team_id) REFERENCES teams(id),
  FOREIGN KEY(facility_id) REFERENCES facilities(id)
);

CREATE INDEX IF NOT EXISTS idx_bookings_facility_time ON bookings (facility_id, start_time, end_time);
CREATE INDEX IF NOT EXISTS idx_bookings_team_time ON bookings (team_id, start_time, end_time);
"""


def migrate_and_seed() -> None:
    with get_conn() as conn:
        conn.executescript(SCHEMA_SQL)
        cur = conn.execute("SELECT COUNT(*) FROM teams")
        if cur.fetchone()[0] == 0:
            conn.execute("INSERT INTO teams(name) VALUES (?)", ("Varsity Basketball",))
            conn.execute("INSERT INTO teams(name) VALUES (?)", ("JV Soccer",))
        cur = conn.execute("SELECT COUNT(*) FROM facilities")
        if cur.fetchone()[0] == 0:
            conn.execute("INSERT INTO facilities(name) VALUES (?)", ("Main Gym",))
            conn.execute("INSERT INTO facilities(name) VALUES (?)", ("Soccer Field A",))


# --- Validation models ---

class TeamIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class FacilityIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class BookingIn(BaseModel):
    teamId: int = Field(gt=0)
    facilityId: int = Field(gt=0)
    startTime: datetime
    endTime: datetime
    notes: Optional[str] = Field(default="", max_length=500)

    model_config = ConfigDict(from_attributes=True)

    @classmethod
    def validate_payload(cls, data: Dict[str, Any]) -> "BookingIn":
        item = cls(**data)
        if item.endTime <= item.startTime:
            raise ValidationError([{
                'loc': ('endTime',),
                'msg': 'endTime must be after startTime',
                'type': 'value_error'
            }], cls)
        return item


# --- Repository functions ---

def list_teams(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
    cur = conn.execute("SELECT id, name FROM teams ORDER BY name")
    return [dict(row) for row in cur.fetchall()]


def create_team(conn: sqlite3.Connection, name: str) -> int:
    cur = conn.execute("INSERT INTO teams(name) VALUES (?)", (name,))
    return cur.lastrowid


def list_facilities(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
    cur = conn.execute("SELECT id, name FROM facilities ORDER BY name")
    return [dict(row) for row in cur.fetchall()]


def create_facility(conn: sqlite3.Connection, name: str) -> int:
    cur = conn.execute("INSERT INTO facilities(name) VALUES (?)", (name,))
    return cur.lastrowid


def list_bookings(conn: sqlite3.Connection, start: str, end: str) -> List[Dict[str, Any]]:
    cur = conn.execute(
        """
        SELECT b.id,
               b.team_id AS teamId,
               b.facility_id AS facilityId,
               b.start_time AS startTime,
               b.end_time AS endTime,
               b.notes,
               t.name AS teamName,
               f.name AS facilityName
        FROM bookings b
        JOIN teams t ON t.id = b.team_id
        JOIN facilities f ON f.id = b.facility_id
        WHERE b.start_time < ? AND b.end_time > ?
        ORDER BY b.start_time
        """,
        (end, start),
    )
    rows = [dict(row) for row in cur.fetchall()]
    return rows


def create_booking(conn: sqlite3.Connection, payload: BookingIn) -> int:
    # conflict check: overlapping intervals on same facility
    cur = conn.execute(
        """
        SELECT id FROM bookings
        WHERE facility_id = ?
          AND start_time < ? AND end_time > ?
        LIMIT 1
        """,
        (payload.facilityId, payload.endTime.isoformat(), payload.startTime.isoformat()),
    )
    conflict = cur.fetchone()
    if conflict:
        raise ValueError("Facility is already booked for the selected time")

    cur = conn.execute(
        """
        INSERT INTO bookings(team_id, facility_id, start_time, end_time, notes)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            payload.teamId,
            payload.facilityId,
            payload.startTime.isoformat(),
            payload.endTime.isoformat(),
            payload.notes or "",
        ),
    )
    return cur.lastrowid


# --- Flask app ---

app = Flask(__name__, static_folder=PUBLIC_DIR, static_url_path="/")
CORS(app)


@app.get("/api/health")
def health():
    return jsonify({"ok": True})


@app.get("/api/teams")
def api_list_teams():
    with get_conn() as conn:
        return jsonify(list_teams(conn))


@app.post("/api/teams")
def api_create_team():
    try:
        data = TeamIn(**request.get_json(force=True))
    except ValidationError as e:
        return jsonify({"error": e.errors()}), 400
    with get_conn() as conn:
        try:
            new_id = create_team(conn, data.name)
            conn.commit()
            return jsonify({"id": new_id}), 201
        except sqlite3.IntegrityError as e:
            return jsonify({"error": str(e)}), 400


@app.get("/api/facilities")
def api_list_facilities():
    with get_conn() as conn:
        return jsonify(list_facilities(conn))


@app.post("/api/facilities")
def api_create_facility():
    try:
        data = FacilityIn(**request.get_json(force=True))
    except ValidationError as e:
        return jsonify({"error": e.errors()}), 400
    with get_conn() as conn:
        try:
            new_id = create_facility(conn, data.name)
            conn.commit()
            return jsonify({"id": new_id}), 201
        except sqlite3.IntegrityError as e:
            return jsonify({"error": str(e)}), 400


@app.get("/api/bookings")
def api_list_bookings():
    start = request.args.get("from") or (datetime.utcnow() - timedelta(days=7)).isoformat()
    end = request.args.get("to") or (datetime.utcnow() + timedelta(days=30)).isoformat()
    with get_conn() as conn:
        return jsonify(list_bookings(conn, start, end))


@app.post("/api/bookings")
def api_create_booking():
    try:
        payload = BookingIn.validate_payload(request.get_json(force=True))
    except ValidationError as e:
        return jsonify({"error": e.errors()}), 400

    with get_conn() as conn:
        try:
            new_id = create_booking(conn, payload)
            conn.commit()
            return jsonify({"id": new_id}), 201
        except ValueError as e:
            return jsonify({"error": str(e)}), 409
        except sqlite3.IntegrityError as e:
            return jsonify({"error": str(e)}), 400


@app.route("/")
def index():
    return send_from_directory(PUBLIC_DIR, "index.html")


if __name__ == "__main__":
    migrate_and_seed()
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=True)
