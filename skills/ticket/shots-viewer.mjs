// One click opens every /ticket screenshot: builds <folder>/index.html (side panel + big view)
// and <folder>/00-overview.png (2-column contact sheet of our shots).
//
//   node <main checkout>/.claude/skills/ticket/shots-viewer.mjs <absolute folder>
//
// Our shots = images at the top level of the folder; client shots = images in <folder>/client/.
// Every other subfolder (sceptic/ …) and file type is ignored.

import { existsSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { basename, extname, join, resolve } from 'node:path';

const IMAGE_EXT = new Set(['.png', '.jpg', '.jpeg', '.webp']);
const OVERVIEW = '00-overview.png';

const TILE_W = 900;
const TILE_H = 1400;
const GAP = 24;
const LABEL_H = 50;
const LABEL_FONT = 28;
const BG = '#1e1e2e';

function fail(message) {
  console.error(`shots-viewer: ${message}`);
  process.exit(1);
}

function listImages(dir) {
  return readdirSync(dir, { withFileTypes: true })
    .filter((d) => d.isFile() && !d.name.startsWith('.') && IMAGE_EXT.has(extname(d.name).toLowerCase()))
    .map((d) => d.name)
    .filter((name) => name !== OVERVIEW)
    .sort((a, b) => a.localeCompare(b, 'en', { numeric: true }));
}

function ourCaption(name) {
  const tokens = basename(name, extname(name)).split('-').filter(Boolean);
  const parts = [tokens.shift() ?? name];
  if (tokens[0] === 'before' || tokens[0] === 'after') parts.push(tokens.shift());
  if (tokens.length > 0) parts.push(tokens.join(' '));
  return parts.join(' · ');
}

const escapeXml = (s) =>
  s.replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

function fitLabel(text) {
  const maxChars = Math.floor((TILE_W - 32) / (LABEL_FONT * 0.58));
  const chars = Array.from(text);
  return chars.length <= maxChars ? text : `${chars.slice(0, maxChars - 1).join('')}…`;
}

async function buildOverview(folder, shots) {
  const { default: sharp } = await import('sharp');
  const tiles = [];
  for (const shot of shots) {
    const { data, info } = await sharp(join(folder, shot.id))
      .rotate()
      .resize({ width: TILE_W, height: TILE_H, fit: 'inside', withoutEnlargement: true })
      .png()
      .toBuffer({ resolveWithObject: true })
      .catch((err) => {
        throw new Error(`cannot read ${shot.id} — ${err.message}`);
      });
    tiles.push({ data, width: info.width, height: info.height, caption: shot.caption });
  }

  const rows = [];
  for (let i = 0; i < tiles.length; i += 2) rows.push(tiles.slice(i, i + 2));
  const rowHeights = rows.map((row) => LABEL_H + Math.max(...row.map((t) => t.height)));
  const width = GAP + 2 * (TILE_W + GAP);
  const height = GAP + rowHeights.reduce((sum, h) => sum + h + GAP, 0);

  const layers = [];
  let top = GAP;
  rows.forEach((row, r) => {
    row.forEach((tile, c) => {
      const left = GAP + c * (TILE_W + GAP);
      const label =
        `<svg xmlns="http://www.w3.org/2000/svg" width="${TILE_W}" height="${LABEL_H}">` +
        `<rect width="100%" height="100%" rx="6" fill="#313244"/>` +
        `<text x="16" y="${Math.round(LABEL_H / 2 + LABEL_FONT * 0.36)}" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" ` +
        `font-size="${LABEL_FONT}" font-weight="600" fill="#cdd6f4">${escapeXml(fitLabel(tile.caption))}</text></svg>`;
      layers.push({ input: Buffer.from(label), left, top });
      layers.push({ input: tile.data, left: left + Math.floor((TILE_W - tile.width) / 2), top: top + LABEL_H });
    });
    top += rowHeights[r] + GAP;
  });

  await sharp({ create: { width, height, channels: 4, background: BG } })
    .composite(layers)
    .png()
    .toFile(join(folder, OVERVIEW));
}

const escapeHtml = escapeXml;
const srcOf = (id) => id.split('/').map(encodeURIComponent).join('/');

function buildHtml(folder, groups) {
  const all = groups.flatMap((g) => g.items);
  const nav = groups
    .filter((g) => g.items.length > 0)
    .map(
      (g) =>
        `<h2>${escapeHtml(g.title)}</h2>\n` +
        g.items
          .map(
            (it) =>
              `<button class="thumb" type="button" data-id="${escapeHtml(it.id)}" data-src="${escapeHtml(srcOf(it.id))}" ` +
              `data-caption="${escapeHtml(it.caption)}" data-path="${escapeHtml(join(folder, it.id))}">` +
              `<img src="${escapeHtml(srcOf(it.id))}" alt="" loading="lazy"><span>${escapeHtml(it.caption)}</span></button>`,
          )
          .join('\n'),
    )
    .join('\n');
  const first = all[0];

  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Shots · ${escapeHtml(basename(folder))}</title>
<style>
:root { color-scheme: light dark; --bg:#f5f5f7; --panel:#fff; --text:#1d1d1f; --muted:#6e6e73; --line:#d2d2d7; --sel:#0a66ff; --selbg:rgba(10,102,255,.1); --stage:#e8e8ed; }
@media (prefers-color-scheme: dark) { :root { --bg:#1e1e2e; --panel:#181825; --text:#cdd6f4; --muted:#a6adc8; --line:#313244; --sel:#89b4fa; --selbg:rgba(137,180,250,.15); --stage:#11111b; } }
* { box-sizing: border-box; }
html, body { margin: 0; height: 100%; }
body { display: flex; overflow: hidden; background: var(--bg); color: var(--text); font: 14px/1.4 -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }
nav { flex: none; width: 260px; height: 100%; overflow-y: auto; padding: 8px 10px 24px; background: var(--panel); border-right: 1px solid var(--line); }
nav h2 { margin: 18px 6px 8px; font-size: 11px; letter-spacing: .06em; text-transform: uppercase; color: var(--muted); }
nav h2:first-child { margin-top: 6px; }
.thumb { display: block; width: 100%; margin: 0 0 6px; padding: 6px; border: 2px solid transparent; border-radius: 8px; background: none; color: inherit; font: inherit; text-align: left; cursor: pointer; }
.thumb:hover { background: var(--selbg); }
.thumb[aria-current="true"] { border-color: var(--sel); background: var(--selbg); }
.thumb img { display: block; width: 100%; height: 120px; object-fit: cover; object-position: top; border-radius: 4px; background: var(--stage); }
.thumb span { display: block; margin-top: 6px; font-size: 12px; overflow-wrap: anywhere; }
main { flex: 1; min-width: 0; height: 100%; display: flex; flex-direction: column; }
header { padding: 10px 16px; border-bottom: 1px solid var(--line); }
#caption { font-size: 15px; font-weight: 600; }
#path { font: 12px ui-monospace, SFMono-Regular, Menlo, monospace; color: var(--muted); overflow-wrap: anywhere; user-select: all; }
#stage { flex: 1; min-height: 0; display: flex; align-items: center; justify-content: center; padding: 12px; overflow: hidden; background: var(--stage); }
#stage img { max-width: 100%; max-height: 100%; object-fit: contain; cursor: zoom-in; box-shadow: 0 1px 6px rgba(0,0,0,.25); }
#stage.zoom { display: block; padding: 0; overflow: auto; }
#stage.zoom img { display: block; margin: 0 auto; max-width: none; max-height: none; cursor: zoom-out; }
</style>
</head>
<body>
<nav>
${nav}
</nav>
<main>
<header><div id="caption">${escapeHtml(first.caption)}</div><div id="path">${escapeHtml(join(folder, first.id))}</div></header>
<div id="stage"><img id="img" src="${escapeHtml(srcOf(first.id))}" alt="${escapeHtml(first.caption)}"></div>
</main>
<script>
const thumbs = [...document.querySelectorAll('.thumb')];
const stage = document.getElementById('stage');
const img = document.getElementById('img');
const caption = document.getElementById('caption');
const pathEl = document.getElementById('path');
let cur = -1;

function select(i, writeHash) {
  i = Math.max(0, Math.min(thumbs.length - 1, i));
  if (i === cur) return;
  if (cur >= 0) thumbs[cur].removeAttribute('aria-current');
  cur = i;
  const t = thumbs[i];
  t.setAttribute('aria-current', 'true');
  t.scrollIntoView({ block: 'nearest' });
  stage.classList.remove('zoom');
  img.src = t.dataset.src;
  img.alt = t.dataset.caption;
  caption.textContent = t.dataset.caption;
  pathEl.textContent = t.dataset.path;
  if (writeHash) location.replace('#' + encodeURIComponent(t.dataset.id));
}

function indexFromHash() {
  if (location.hash.length < 2) return -1;
  try {
    const id = decodeURIComponent(location.hash.slice(1));
    return thumbs.findIndex((t) => t.dataset.id === id);
  } catch (err) {
    console.warn('shots-viewer: bad hash', location.hash, err);
    return -1;
  }
}

thumbs.forEach((t, i) => t.addEventListener('click', () => select(i, true)));
img.addEventListener('click', () => stage.classList.toggle('zoom'));
document.addEventListener('keydown', (e) => {
  if (e.metaKey || e.ctrlKey || e.altKey) return;
  const step = { ArrowDown: 1, ArrowRight: 1, j: 1, ArrowUp: -1, ArrowLeft: -1, k: -1 }[e.key];
  if (!step) return;
  e.preventDefault();
  select(cur + step, true);
});
window.addEventListener('hashchange', () => {
  const i = indexFromHash();
  if (i >= 0) select(i, false);
});
select(Math.max(0, indexFromHash()), false);
</script>
</body>
</html>
`;
}

const args = process.argv.slice(2);
if (args.length !== 1 || !args[0]) fail('usage: node shots-viewer.mjs <absolute folder>');
const folder = resolve(args[0]);
if (!existsSync(folder) || !statSync(folder).isDirectory()) fail(`folder not found: ${folder}`);

try {
  const ours = listImages(folder).map((id) => ({ id, caption: ourCaption(id) }));
  const clientDir = join(folder, 'client');
  const client =
    existsSync(clientDir) && statSync(clientDir).isDirectory()
      ? listImages(clientDir).map((name) => ({ id: `client/${name}`, caption: basename(name, extname(name)) }))
      : [];
  if (ours.length === 0 && client.length === 0) fail(`no .png/.jpg/.jpeg/.webp images in ${folder} or its client/ folder`);

  let overviewLine = 'overview: skipped (fewer than 2 shots)';
  const overview = [];
  if (ours.length >= 2) {
    await buildOverview(folder, ours);
    overview.push({ id: OVERVIEW, caption: 'Overview — all our screenshots' });
    overviewLine = `overview: ${join(folder, OVERVIEW)}`;
  }

  const html = buildHtml(folder, [
    { title: 'Overview', items: overview },
    { title: 'Our screenshots', items: ours },
    { title: "Client's screenshots", items: client },
  ]);
  writeFileSync(join(folder, 'index.html'), html);

  console.log(`viewer: ${join(folder, 'index.html')}`);
  console.log(overviewLine);
} catch (err) {
  fail(err instanceof Error ? err.message : String(err));
}
