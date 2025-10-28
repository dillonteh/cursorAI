import { db, withTransaction } from './db.js';

export const repo = {
  listTeams: () => db.prepare('SELECT id, name FROM teams ORDER BY name').all(),
  createTeam: (name) => db.prepare('INSERT INTO teams (name) VALUES (?)').run(name).lastInsertRowid,

  listFacilities: () => db.prepare('SELECT id, name FROM facilities ORDER BY name').all(),
  createFacility: (name) => db.prepare('INSERT INTO facilities (name) VALUES (?)').run(name).lastInsertRowid,

  listBookings: ({ from, to }) => db.prepare(`
    SELECT b.id, b.team_id AS teamId, b.facility_id AS facilityId, b.start_time AS startTime, b.end_time AS endTime, b.notes,
           t.name AS teamName, f.name AS facilityName
    FROM bookings b
    JOIN teams t ON t.id = b.team_id
    JOIN facilities f ON f.id = b.facility_id
    WHERE b.start_time < @to AND b.end_time > @from
    ORDER BY b.start_time
  `).all({ from, to }),

  createBooking: ({ teamId, facilityId, startTime, endTime, notes }) => withTransaction(() => {
    // Check conflicts for the facility
    const conflict = db.prepare(`
      SELECT id FROM bookings
      WHERE facility_id = @facilityId
        AND start_time < @endTime AND end_time > @startTime
      LIMIT 1
    `).get({ facilityId, startTime, endTime });
    if (conflict) {
      const err = new Error('Facility is already booked for the selected time');
      err.code = 'CONFLICT';
      throw err;
    }
    // Insert booking
    const stmt = db.prepare(`
      INSERT INTO bookings (team_id, facility_id, start_time, end_time, notes)
      VALUES (@teamId, @facilityId, @startTime, @endTime, @notes)
    `);
    const id = stmt.run({ teamId, facilityId, startTime, endTime, notes: notes || '' }).lastInsertRowid;
    return id;
  })
};
