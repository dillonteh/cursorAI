import { db } from './db.js';

// Create tables
const schema = `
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
`;

db.exec(schema);

// Seed sample data if empty
const teamCount = db.prepare('SELECT COUNT(*) as c FROM teams').get().c;
if (teamCount === 0) {
  db.prepare('INSERT INTO teams (name) VALUES (?)').run('Varsity Basketball');
  db.prepare('INSERT INTO teams (name) VALUES (?)').run('JV Soccer');
}
const facilityCount = db.prepare('SELECT COUNT(*) as c FROM facilities').get().c;
if (facilityCount === 0) {
  db.prepare('INSERT INTO facilities (name) VALUES (?)').run('Main Gym');
  db.prepare('INSERT INTO facilities (name) VALUES (?)').run('Soccer Field A');
}

console.log('Migration complete.');
