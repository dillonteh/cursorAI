async function fetchJSON(url, opts) {
  const res = await fetch(url, opts);
  if (!res.ok) throw new Error((await res.json()).error || res.statusText);
  return res.json();
}

async function loadLists() {
  const [teams, facilities] = await Promise.all([
    fetchJSON('/api/teams'),
    fetchJSON('/api/facilities')
  ]);
  const teamSel = document.getElementById('booking-team');
  const facSel = document.getElementById('booking-facility');
  teamSel.innerHTML = teams.map(t => `<option value="${t.id}">${t.name}</option>`).join('');
  facSel.innerHTML = facilities.map(f => `<option value="${f.id}">${f.name}</option>`).join('');

  // Lists
  document.getElementById('team-list').innerHTML = teams.map(t => `<li>${t.name}</li>`).join('');
  document.getElementById('facility-list').innerHTML = facilities.map(f => `<li>${f.name}</li>`).join('');
}

async function loadBookings() {
  const bookings = await fetchJSON('/api/bookings');
  const list = document.getElementById('booking-list');
  list.innerHTML = bookings.map(b => `
    <div class="item">
      <div>
        <div><strong>${b.facilityName}</strong> — ${b.teamName}</div>
        <div class="muted">${new Date(b.startTime).toLocaleString()} → ${new Date(b.endTime).toLocaleString()}</div>
        ${b.notes ? `<div>${b.notes}</div>` : ''}
      </div>
    </div>
  `).join('');
}

function toISOLocal(dtLocalValue) {
  // dtLocalValue like '2025-10-28T15:30'
  const d = new Date(dtLocalValue);
  return new Date(d.getTime() - d.getTimezoneOffset()*60000).toISOString();
}

async function main() {
  await loadLists();
  await loadBookings();

  document.getElementById('team-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const name = document.getElementById('team-name').value.trim();
    if (!name) return;
    try {
      await fetchJSON('/api/teams', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name }) });
      document.getElementById('team-name').value = '';
      await loadLists();
    } catch (err) {
      alert(err.message);
    }
  });

  document.getElementById('facility-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const name = document.getElementById('facility-name').value.trim();
    if (!name) return;
    try {
      await fetchJSON('/api/facilities', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name }) });
      document.getElementById('facility-name').value = '';
      await loadLists();
    } catch (err) {
      alert(err.message);
    }
  });

  document.getElementById('booking-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const teamId = Number(document.getElementById('booking-team').value);
    const facilityId = Number(document.getElementById('booking-facility').value);
    const startTime = toISOLocal(document.getElementById('booking-start').value);
    const endTime = toISOLocal(document.getElementById('booking-end').value);
    const notes = document.getElementById('booking-notes').value;
    try {
      await fetchJSON('/api/bookings', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ teamId, facilityId, startTime, endTime, notes }) });
      document.getElementById('booking-form').reset();
      await loadBookings();
    } catch (err) {
      alert(err.message);
    }
  });
}

main();
