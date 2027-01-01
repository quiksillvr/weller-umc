import test from 'node:test';
import assert from 'node:assert/strict';
import { pages, normalizePath, descriptionFor, isIndexable, canonicalFor, sitemapXml, robotsText } from '../src/services/seo.mjs';

test('indexing is opt-in and never enabled in dev', () => {
  for (const v of [undefined, '', 'false', '1', 'TRUE']) assert.equal(isIndexable(v), false);
  assert.equal(isIndexable('true', true), false);
  assert.equal(isIndexable('true', false), true);
});
test('canonical URLs and descriptions are unique for all main pages', () => {
  assert.equal(normalizePath('/'), '/');
  assert.equal(canonicalFor('/about/history'), 'https://wellerchurch.com/about/history/');
  assert.equal(new Set(Object.values(pages)).size, Object.keys(pages).length);
  assert.equal(descriptionFor('/contact'), pages['/contact/']);
});
test('staging sitemap contains no page URLs; production lists every page', () => {
  assert.equal(sitemapXml(false).includes('<loc>'), false);
  for (const route of Object.keys(pages)) assert.ok(sitemapXml(true).includes('<loc>' + canonicalFor(route) + '</loc>'));
  assert.equal(sitemapXml(true).match(/<loc>/g).length, Object.keys(pages).length);
  assert.equal(robotsText(false).includes('Sitemap:'), false);
  assert.ok(robotsText(true).includes('Sitemap: https://wellerchurch.com/sitemap.xml'));
});
