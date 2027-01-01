import { isIndexable, robotsText } from '../services/seo.mjs';
export const prerender = true;
export function GET() {
  return new Response(robotsText(isIndexable(import.meta.env.PUBLIC_SITE_INDEXABLE, import.meta.env.DEV)), { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
}
