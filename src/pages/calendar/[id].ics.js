import { loadCalendar, eventId, makeIcs } from '../../services/calendar.mjs';

export const prerender = true;

export function getStaticPaths() {
  const { events, updatedAt } = loadCalendar();
  return [...new Map(events.map(event => [eventId(event), event])).entries()]
    .map(([id, event]) => ({ params: { id }, props: { event, updatedAt } }));
}

export function GET({ props }) {
  return new Response(makeIcs(props.event, props.updatedAt), {
    headers: { 'Content-Type': 'text/calendar; charset=utf-8' },
  });
}
