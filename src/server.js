import express from 'express';
import cors from 'cors';
import morgan from 'morgan';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { repo } from './repo.js';
import { createBookingSchema, createFacilitySchema, createTeamSchema } from './validators.js';
import './migrate.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const app = express();
app.use(cors());
app.use(express.json());
app.use(morgan('dev'));

// Static UI
app.use(express.static(path.join(__dirname, '..', 'public')));

// Health
app.get('/api/health', (_, res) => res.json({ ok: true }));

// Teams
app.get('/api/teams', (req, res) => {
  res.json(repo.listTeams());
});
app.post('/api/teams', (req, res) => {
  const parse = createTeamSchema.safeParse(req.body);
  if (!parse.success) return res.status(400).json({ error: parse.error.flatten() });
  try {
    const id = repo.createTeam(parse.data.name);
    res.status(201).json({ id });
  } catch (e) {
    res.status(400).json({ error: e.message });
  }
});

// Facilities
app.get('/api/facilities', (req, res) => {
  res.json(repo.listFacilities());
});
app.post('/api/facilities', (req, res) => {
  const parse = createFacilitySchema.safeParse(req.body);
  if (!parse.success) return res.status(400).json({ error: parse.error.flatten() });
  try {
    const id = repo.createFacility(parse.data.name);
    res.status(201).json({ id });
  } catch (e) {
    res.status(400).json({ error: e.message });
  }
});

// Bookings
app.get('/api/bookings', (req, res) => {
  const from = req.query.from ?? new Date(Date.now() - 7*24*60*60*1000).toISOString();
  const to = req.query.to ?? new Date(Date.now() + 30*24*60*60*1000).toISOString();
  res.json(repo.listBookings({ from, to }));
});
app.post('/api/bookings', (req, res) => {
  const parse = createBookingSchema.safeParse(req.body);
  if (!parse.success) return res.status(400).json({ error: parse.error.flatten() });
  try {
    const id = repo.createBooking(parse.data);
    res.status(201).json({ id });
  } catch (e) {
    if (e.code === 'CONFLICT') return res.status(409).json({ error: e.message });
    res.status(400).json({ error: e.message });
  }
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => console.log(`Server listening on http://localhost:${PORT}`));
