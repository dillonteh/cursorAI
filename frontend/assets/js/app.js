const api = {
  sports: "/api/sports",
  schools: "/api/schools",
  events: "/api/events",
  bookings: "/api/bookings",
};

function $(selector) { return document.querySelector(selector); }
function createOption(value, label) {
  const opt = document.createElement("option");
  opt.value = value;
  opt.textContent = label;
  return opt;
}

async function fetchJson(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`Failed: ${url}`);
  return res.json();
}

async function initSelects() {
  const [schools, sports, events] = await Promise.all([
    fetchJson(api.schools),
    fetchJson(api.sports),
    fetchJson(api.events),
  ]);

  const schoolSel = $("#school_id");
  const sportSel = $("#sport_id");
  const eventSel = $("#event_id");

  schoolSel.append(createOption("", "Select a school"));
  sportSel.append(createOption("", "Select a sport"));
  eventSel.append(createOption("", "Select an event"));

  schools.forEach((s) => schoolSel.append(createOption(s.id, `${s.name}${s.city ? ` (${s.city}, ${s.state ?? ''})` : ''}`)));
  sports.forEach((s) => sportSel.append(createOption(s.id, s.name)));
  events.forEach((e) => {
    const dateStr = [e.start_date, e.end_date].filter(Boolean).join(" → ");
    eventSel.append(createOption(e.id, `${e.name}${dateStr ? ` — ${dateStr}` : ''}`));
  });
}

function serializeForm(form) {
  const data = new FormData(form);
  const obj = Object.fromEntries(data.entries());
  obj.bus_needed = form.querySelector("#bus_needed").checked;
  // Convert numbers where appropriate
  ["school_id","sport_id","event_id","num_students","num_coaches","rooms_needed"].forEach((k) => {
    if (obj[k] === "") return;
    obj[k] = Number(obj[k]);
  });
  return obj;
}

async function submitForm(evt) {
  evt.preventDefault();
  const form = evt.currentTarget;
  const msg = $("#message");
  msg.textContent = "Submitting...";
  msg.className = "message";

  try {
    const payload = serializeForm(form);
    const res = await fetch(api.bookings, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Failed to submit");
    msg.textContent = `Booking submitted. ID: ${data.id}`;
    msg.classList.add("success");
    form.reset();
    await loadBookings();
  } catch (err) {
    msg.textContent = err.message || String(err);
    msg.classList.add("error");
  }
}

function renderBookings(items) {
  const wrap = $("#bookings");
  wrap.innerHTML = "";
  items.forEach((b) => {
    const el = document.createElement("div");
    el.className = "booking-item";
    el.innerHTML = `
      <h3>Booking #${b.id}</h3>
      <div class="meta">Students: ${b.num_students}, Coaches: ${b.num_coaches} | Rooms: ${b.rooms_needed ?? '-'} | Bus: ${b.bus_needed ? 'Yes' : 'No'}</div>
      <div class="meta">Arrival: ${b.arrival_date ?? '-'} → Departure: ${b.departure_date ?? '-'}</div>
      <div class="meta">Contact: ${b.contact_name} — ${b.contact_email}${b.contact_phone ? ' — ' + b.contact_phone : ''}</div>
      ${b.notes ? `<div>${b.notes}</div>` : ''}
    `;
    wrap.append(el);
  });
}

async function loadBookings() {
  const items = await fetchJson(api.bookings);
  renderBookings(items);
}

async function init() {
  $("#year").textContent = new Date().getFullYear().toString();
  await initSelects();
  await loadBookings();
  $("#booking-form").addEventListener("submit", submitForm);
}

document.addEventListener("DOMContentLoaded", init);
