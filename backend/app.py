import os
import time
from datetime import date, datetime
from typing import Any, Dict

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from sqlalchemy import select

from database import get_session, init_db
from models import Booking, Event, School, Sport
from seed import seed_if_empty


def _to_date(value: Any) -> date | None:
    if value is None:
        return None
    if isinstance(value, date):
        return value
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, str):
        try:
            if len(value) <= 10:
                return date.fromisoformat(value)
            return datetime.fromisoformat(value).date()
        except Exception:
            return None
    return None


def bootstrap_database() -> None:
    attempts = 30
    last_error: Exception | None = None
    for i in range(attempts):
        try:
            init_db()
            with get_session() as session:
                seed_if_empty(session)
            return
        except Exception as exc:  # pragma: no cover - startup retry loop
            last_error = exc
            print(f"Waiting for database ({i+1}/{attempts}): {exc}")
            time.sleep(2)
    if last_error:
        raise last_error


app = Flask(__name__, static_folder=None)
CORS(app, resources={r"/*": {"origins": "*"}})

FRONTEND_DIR = os.getenv(
    "FRONTEND_DIR",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend")),
)

# Initialize database and seed data on startup
bootstrap_database()


@app.get("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.get("/assets/<path:filename>")
def static_assets(filename: str):
    assets_dir = os.path.join(FRONTEND_DIR, "assets")
    return send_from_directory(assets_dir, filename)


@app.get("/api/health")
def health():
    return jsonify({"status": "ok"})


@app.get("/api/sports")
def get_sports():
    with get_session() as session:
        sports = session.execute(select(Sport).order_by(Sport.name)).scalars().all()
        return jsonify([
            {"id": s.id, "name": s.name}
            for s in sports
        ])


@app.get("/api/schools")
def get_schools():
    with get_session() as session:
        schools = session.execute(select(School).order_by(School.name)).scalars().all()
        return jsonify([
            {"id": s.id, "name": s.name, "city": s.city, "state": s.state}
            for s in schools
        ])


@app.get("/api/events")
def get_events():
    with get_session() as session:
        events = session.execute(select(Event).order_by(Event.start_date)).scalars().all()
        return jsonify([
            {
                "id": e.id,
                "name": e.name,
                "location": e.location,
                "start_date": e.start_date.isoformat() if e.start_date else None,
                "end_date": e.end_date.isoformat() if e.end_date else None,
            }
            for e in events
        ])


@app.get("/api/bookings")
def list_bookings():
    with get_session() as session:
        bookings = session.execute(
            select(Booking).order_by(Booking.created_at.desc()).limit(50)
        ).scalars().all()
        return jsonify([
            {
                "id": b.id,
                "school_id": b.school_id,
                "sport_id": b.sport_id,
                "event_id": b.event_id,
                "num_students": b.num_students,
                "num_coaches": b.num_coaches,
                "hotel_preference": b.hotel_preference,
                "rooms_needed": b.rooms_needed,
                "arrival_date": b.arrival_date.isoformat() if b.arrival_date else None,
                "departure_date": b.departure_date.isoformat() if b.departure_date else None,
                "bus_needed": b.bus_needed,
                "notes": b.notes,
                "contact_name": b.contact_name,
                "contact_email": b.contact_email,
                "contact_phone": b.contact_phone,
                "created_at": b.created_at.isoformat(),
            }
            for b in bookings
        ])


@app.post("/api/bookings")
def create_booking():
    data: Dict[str, Any] = request.get_json(silent=True) or {}

    required_fields = [
        "school_id",
        "sport_id",
        "event_id",
        "num_students",
        "num_coaches",
        "arrival_date",
        "departure_date",
        "contact_name",
        "contact_email",
    ]
    missing = [f for f in required_fields if data.get(f) in (None, "")]
    if missing:
        return (
            jsonify({"error": f"Missing required fields: {', '.join(missing)}"}),
            400,
        )

    try:
        booking = Booking(
            school_id=int(data["school_id"]),
            sport_id=int(data["sport_id"]),
            event_id=int(data["event_id"]),
            num_students=int(data["num_students"]),
            num_coaches=int(data["num_coaches"]),
            hotel_preference=(data.get("hotel_preference") or None),
            rooms_needed=(int(data["rooms_needed"]) if data.get("rooms_needed") else None),
            arrival_date=_to_date(data.get("arrival_date")),
            departure_date=_to_date(data.get("departure_date")),
            bus_needed=bool(data.get("bus_needed", False)),
            notes=(data.get("notes") or None),
            contact_name=str(data["contact_name"]).strip(),
            contact_email=str(data["contact_email"]).strip(),
            contact_phone=(str(data.get("contact_phone")).strip() if data.get("contact_phone") else None),
        )
    except Exception as exc:
        return jsonify({"error": f"Invalid input: {exc}"}), 400

    with get_session() as session:
        session.add(booking)
        session.commit()
        session.refresh(booking)
        return jsonify({"id": booking.id}), 201


if __name__ == "__main__":
    # Local development server
    app.run(host="0.0.0.0", port=5000, debug=True)
