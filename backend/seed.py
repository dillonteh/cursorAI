from datetime import date, timedelta
from sqlalchemy import select

from models import Event, School, Sport


DEFAULT_SPORTS = [
    "Basketball",
    "Football",
    "Soccer",
    "Volleyball",
    "Track & Field",
    "Baseball",
    "Softball",
    "Swimming",
    "Wrestling",
]

DEFAULT_SCHOOLS = [
    {"name": "Lincoln High School", "city": "Lincoln", "state": "NE"},
    {"name": "Roosevelt High School", "city": "Sioux Falls", "state": "SD"},
    {"name": "Washington High School", "city": "Phoenix", "state": "AZ"},
    {"name": "Jefferson High School", "city": "Portland", "state": "OR"},
]


def seed_if_empty(session) -> None:
    # Sports
    existing_sports = session.execute(select(Sport).limit(1)).scalars().first()
    if not existing_sports:
        session.add_all([Sport(name=name) for name in DEFAULT_SPORTS])
        session.commit()

    # Schools
    existing_schools = session.execute(select(School).limit(1)).scalars().first()
    if not existing_schools:
        session.add_all([School(**s) for s in DEFAULT_SCHOOLS])
        session.commit()

    # Events
    existing_events = session.execute(select(Event).limit(1)).scalars().first()
    if not existing_events:
        today = date.today()
        next_week = today + timedelta(days=7)
        two_weeks = today + timedelta(days=14)
        session.add_all(
            [
                Event(
                    name="Regional Tournament",
                    location="City Arena",
                    start_date=next_week,
                    end_date=next_week + timedelta(days=2),
                ),
                Event(
                    name="State Championship",
                    location="State Stadium",
                    start_date=two_weeks,
                    end_date=two_weeks + timedelta(days=3),
                ),
                Event(
                    name="Invitational Meet",
                    location="High School Field",
                    start_date=next_week + timedelta(days=10),
                    end_date=next_week + timedelta(days=11),
                ),
            ]
        )
        session.commit()
