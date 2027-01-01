import { isIndexable, sitemapXml } from '../services/seo.mjs';
export const prerender = true;
export function GET() {
  return new Response(sitemapXml(isIndexable(import.meta.env.PUBLIC_SITE_INDEXABLE, import.meta.env.DEV)), { headers: { 'Content-Type': 'application/xml; charset=utf-8' } });
}
