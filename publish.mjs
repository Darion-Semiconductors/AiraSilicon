// Publish only sitemap pages and reviewed assets. Never serve the repository root.
import { copyFileSync, mkdirSync, rmSync, readFileSync, readdirSync } from 'node:fs';
import { dirname, join } from 'node:path';

const files = [
  '1c62d9ede4d2418799e9a415a5661c49.txt',
  'llms.txt', 'home.md', '.well-known/mcp.json', '.well-known/mcp/server-card.json',
  'favicon.ico', 'robots.txt', 'sitemap.xml', 'site.css', 'site.js', 'logo.svg',
  'space-grotesk.woff2', 'inter.woff2', 'jetbrains-mono.woff2',
  'inter-LICENSE.txt', 'jetbrains-mono-LICENSE.txt',
  'chip.avif', 'chip-480.avif', 'chip-760.avif', 'chip.webp',
  'chip-480.webp', 'chip-800.webp', 'careers-lab.webp', 'photos/accommodation.webp',
  'photos/shecare-priority-card.webp', 'photos/shecare-priority-card-768.webp',
  ...['careers','teams','workshop','capabilities'].flatMap(name => [`photos/${name}.webp`, `photos/${name}-600.webp`]),
  'brand/careers-desktop.png', 'brand/careers-mobile.png',
  'brand/desktop.png', 'brand/mobile.png', 'brand/logo.svg',
  ...[128,256,512,1024].map(n => `brand/mark-${n}.png`),
  ...readdirSync('brand/icons').filter(f => /\.(png|svg|ico|webmanifest)$/.test(f))
    .map(f => 'brand/icons/' + f),
];
const sitemap = readFileSync('sitemap.xml', 'utf8');
for (const [, url] of sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)) {
  const { pathname } = new URL(url);
  if (!/^\/[a-z0-9-]*$/.test(pathname)) throw Error('Unexpected site path ' + pathname);
  files.push((pathname.slice(1) || 'index') + '.html');
}
if (!files.includes('index.html')) throw Error('Missing homepage');
// Both homepage variants must go through the ordered Accept rewrites.
rmSync('dist/index.html', {force: true});
const approved = new Set();
for (const file of files) {
  const target = join('dist', file === 'index.html' ? 'home.html' : file);
  approved.add(target);
  mkdirSync(dirname(target), {recursive: true});
  copyFileSync(file, target);
}

// Refuse to publish leftover files from earlier builds.
for (const entry of readdirSync('dist', {recursive: true, withFileTypes: true})) {
  if (entry.isDirectory()) continue;
  const path = join(entry.parentPath, entry.name);
  if (!approved.has(path)) throw Error('Unexpected publish file: ' + path);
}
