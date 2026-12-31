import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { createHash } from 'node:crypto';

export function loadCalendar(now = new Date()) {
  const path = join(process.cwd(), '.cache', 'weller-calendar', 'events.json');
  const today = new Intl.DateTimeFormat('en-CA', {
    timeZone: 'America/New_York', year: 'numeric', month: '2-digit', day: '2-digit',
  }).format(now);
  const unavailable = { ready: false, events: [] };
  if (!existsSync(path)) return unavailable;
  try {
    const cache = JSON.parse(readFileSync(path, 'utf8'));
    const age = now.getTime() - Date.parse(cache.updatedAt);
    if (cache.version !== 1 || !Array.isArray(cache.events) ||
        !Number.isFinite(age) || age > 48 * 3600000) return unavailable;
    const events = cache.events.filter(e =>
      e && typeof e.title === 'string' && typeof e.start === 'string' &&
      typeof e.end === 'string' && typeof e.allDay === 'boolean' &&
      Number.isFinite(Date.parse(e.start)) && Number.isFinite(Date.parse(e.end)) &&
      (e.allDay ? e.end > today : Date.parse(e.end) > now.getTime()));
    return { ready: true, events, updatedAt: cache.updatedAt };
  } catch {
    return unavailable;
  }
}

export function eventId(event) {
  return createHash('sha256').update(JSON.stringify([
    event.title, event.start, event.end, event.allDay,
  ])).digest('hex').slice(0, 32);
}

const utc = value => new Date(value).toISOString().replace(/[-:]/g, '').replace(/\.\d{3}Z$/, 'Z');
const dateOnly = value => value.replace(/-/g, '');
const dates = event => event.allDay
  ? [dateOnly(event.start), dateOnly(event.end)]
  : [utc(event.start), utc(event.end)];

export function googleCalendarUrl(event) {
  const [start, end] = dates(event);
  const params = new URLSearchParams({
    action: 'TEMPLATE', text: event.title, dates: start + '/' + end,
  });
  if (!event.allDay) params.set('ctz', 'America/New_York');
  return 'https://calendar.google.com/calendar/render?' + params.toString();
}

function escapeText(value) {
  return value.replace(/\\/g, '\\\\').replace(/\r\n|\r|\n/g, '\\n')
    .replace(/;/g, '\\;').replace(/,/g, '\\,');
}

// RFC 5545: fold at 75 UTF-8 octets without splitting a character.
function fold(line) {
  let output = '', part = '', size = 0;
  for (const char of line) {
    const length = Buffer.byteLength(char, 'utf8');
    if (size + length > 75) {
      output += part + '\r\n';
      part = ' ';
      size = 1;
    }
    part += char;
    size += length;
  }
  return output + part;
}

export function makeIcs(event, stamp = new Date()) {
  const [start, end] = dates(event);
  const type = event.allDay ? ';VALUE=DATE' : '';
  return [
    'BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Weller UMC//Church Events//EN',
    'CALSCALE:GREGORIAN', 'BEGIN:VEVENT', 'UID:' + eventId(event) + '@wellerchurch.com',
    'DTSTAMP:' + utc(stamp), 'DTSTART' + type + ':' + start,
    'DTEND' + type + ':' + end, 'SUMMARY:' + escapeText(event.title),
    'END:VEVENT', 'END:VCALENDAR',
  ].map(fold).join('\r\n') + '\r\n';
}
