import test from 'node:test';
import assert from 'node:assert/strict';
import { makeIcs, googleCalendarUrl, eventId } from '../src/services/calendar.mjs';
const timed = { title: 'Book Club, Weller; UMC', start: '2027-01-05T19:00:00-05:00', end: '2027-01-05T20:00:00-05:00', allDay: false };
test('timed events preserve the Eastern time instant', () => {
  const params = new URL(googleCalendarUrl(timed)).searchParams;
  assert.equal(params.get('dates'), '20270106T000000Z/20270106T010000Z');
  assert.equal(params.get('text'), timed.title);
  const ics = makeIcs(timed, '2026-12-31T02:00:00Z');
  assert.match(ics, /DTSTART:20270106T000000Z\r\nDTEND:20270106T010000Z/);
  assert.ok(ics.includes('SUMMARY:Book Club\\, Weller\\; UMC\r\n'));
  assert.ok(ics.endsWith('END:VCALENDAR\r\n'));
});
test('all-day events use exclusive end dates', () => {
  const event = { title: 'Church retreat', start: '2027-03-14', end: '2027-03-16', allDay: true };
  assert.equal(new URL(googleCalendarUrl(event)).searchParams.get('dates'), '20270314/20270316');
  assert.match(makeIcs(event), /DTSTART;VALUE=DATE:20270314\r\nDTEND;VALUE=DATE:20270316/);
});
test('long UTF-8 lines fold without data loss', () => {
  const title = 'É'.repeat(80) + ' Church';
  const ics = makeIcs({ ...timed, title });
  assert.ok(ics.split('\r\n').every(line => Buffer.byteLength(line) <= 75));
  assert.ok(ics.replace(/\r\n /g, '').includes('SUMMARY:' + title));
});
test('event identifiers are deterministic and differ between dates', () => {
  assert.equal(eventId(timed), eventId({...timed}));
  assert.notEqual(eventId(timed), eventId({...timed, start: '2027-01-12T19:00:00-05:00'}));
});
