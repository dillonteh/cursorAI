# High School Sports Information & Booking

A simple full-stack app for high school sports logistics and hotel booking. It provides a form for coaches/ADs to submit booking details and a backend that stores the data in MySQL. Built with Flask, SQLAlchemy, MySQL, and vanilla HTML/CSS/JS.

## Features
- Sports, schools, and events pre-seeded
- Booking form with contacts and logistics
- REST API to list sports, schools, events, and bookings
- Dockerized MySQL and backend

## Architecture
- `backend/`: Flask app, SQLAlchemy models, DB seed
- `frontend/`: Static HTML, CSS, and JS served by Flask
- `docker-compose.yml`: MySQL + backend services

## Quick start (Docker)
1. Prerequisites: Docker and Docker Compose
2. Start services:
   ```bash
   docker compose up --build
   ```
3. Open the app:
   - Backend/API and static frontend: `http://localhost:5000`

MySQL is exposed on `localhost:3306` (user `sportsuser`, password `sportspass`).

## Local development (without Docker)
1. Start a local MySQL 8.0 instance and create the database and user:
   ```sql
   CREATE DATABASE IF NOT EXISTS sportsdb CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   CREATE USER IF NOT EXISTS 'sportsuser'@'%' IDENTIFIED BY 'sportspass';
   GRANT ALL PRIVILEGES ON sportsdb.* TO 'sportsuser'@'%';
   FLUSH PRIVILEGES;
   ```
2. Create and activate a Python 3.12 virtualenv, then install deps:
   ```bash
   cd backend
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. Set environment variables (optional if using `.env` at repo root):
   ```bash
   export DATABASE_URL="mysql+pymysql://sportsuser:sportspass@localhost:3306/sportsdb"
   export FRONTEND_DIR="$(cd ../frontend && pwd)"
   ```
4. Run the server:
   ```bash
   python app.py
   ```
5. Open `http://localhost:5000`.

The app auto-creates tables and seeds example data on first run.

## API Endpoints
- `GET /api/health` – simple health check
- `GET /api/sports` – list sports
- `GET /api/schools` – list schools
- `GET /api/events` – list events
- `GET /api/bookings` – list recent bookings
- `POST /api/bookings` – create a booking
  - Body JSON fields (required): `school_id`, `sport_id`, `event_id`, `num_students`, `num_coaches`, `arrival_date`, `departure_date`, `contact_name`, `contact_email`
  - Optional: `hotel_preference`, `rooms_needed`, `bus_needed`, `notes`, `contact_phone`

## Customization
- Add more default items in `backend/seed.py`
- Extend DB models in `backend/models.py`
- Adjust UI in `frontend/index.html` and `frontend/assets/*`

## Notes
- For production, add auth, validation, CSRF protection, logging, and error handling.
- Replace CORS policy as needed.
