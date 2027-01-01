// Production URL and descriptions shared by HTML metadata and the sitemap.
export const SITE = 'https://wellerchurch.com/';
export const SITE_NAME = 'Weller United Methodist Church';
export const pages = Object.freeze({
  '/': 'Find your church family at Weller United Methodist Church in Thurmont, Maryland. Join us for Sunday worship, fellowship and community outreach.',
  '/about/': 'Get to know Weller United Methodist Church in Thurmont, Maryland, and discover our welcoming community, worship and ministries.',
  '/about/history/': 'Explore the history of Weller United Methodist Church, its congregation and heritage in Thurmont, Maryland.',
  '/worship/': 'Join Weller in Thurmont for traditional Sunday worship at 8:30 AM or contemporary praise worship at 10:30 AM. Watch online or visit in person.',
  '/fellowship/': 'Find friendship and fellowship at Weller through church gatherings, shared meals, book club and community activities in Thurmont.',
  '/outreach/': 'Discover how Weller United Methodist Church serves our neighbors through local outreach, mission projects and opportunities to volunteer.',
  '/events/': 'See upcoming worship services, church events and special gatherings on the Weller United Methodist Church calendar.',
  '/resources/': 'Read Tidings of Weller newsletters, explore faith resources and find ways to connect with Weller United Methodist Church.',
  '/cemetery/': 'Learn about historic Weller Cemetery in Thurmont, Maryland, and explore its history, burial resources and historical cemetery map.',
  '/contact/': 'Contact Weller United Methodist Church at 101 N. Altamont Avenue in Thurmont, Maryland. Find directions, office hours and prayer request information.',
  '/give/': 'Support Weller United Methodist Church through Tithe.ly online giving or Sunday offerings. Find ways to support our ministries and outreach.',
});
export function normalizePath(path) {
  return '/' + path.split('/').filter(Boolean).join('/') + (path.split('/').filter(Boolean).length ? '/' : '');
}
export function descriptionFor(path) {
  return pages[normalizePath(path)] || pages['/'];
}
export function isIndexable(enabled, dev = false) {
  return !dev && enabled === 'true';
}
export function canonicalFor(path) {
  return new URL(normalizePath(path), SITE).href;
}
export function sitemapXml(enabled) {
  const entries = enabled ? Object.keys(pages).map(path => '  <url><loc>' + canonicalFor(path) + '</loc></url>').join('\n') : '';
  return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + entries + '\n</urlset>\n';
}
export function robotsText(enabled) {
  // Keep HTML crawlable so search engines can read noindex on staging.
  return 'User-agent: *\nAllow: /\n' + (enabled ? 'Sitemap: ' + new URL('sitemap.xml', SITE).href + '\n' : '');
}
