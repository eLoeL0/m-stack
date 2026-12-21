// Markers for /ticket screenshots: boxes plus short text labels, so the user sees at a glance
// what to look at and why. Three kinds:
//   issue (red, solid)    : what is wrong, or the proof spot      (default)
//   fix   (green, dashed) : a PROPOSED change drawn on the real screen, not built yet
//   info  (blue, solid)   : context, "this is where you click"
//
// Live page (Playwright):
//   import { markedShot } from '<main checkout>/.claude/skills/ticket/mark-shot.mjs';
//   await markedShot(page, [
//     page.getByText('30 dní'),                                            // box only
//     { locator: page.getByRole('button', { name: 'Uložiť' }), label: 'Click here', kind: 'info' },
//     { locator: page.getByText('14 dní'), label: 'Wrong: should be 30 days' },
//   ], '<abs path>.png', { banner: 'Today on production' });
//
// Proposal shot (show a fix before "go"): change the live DOM first, then mark it with kind 'fix':
//   await page.evaluate(() => { document.querySelector('…').insertAdjacentHTML('beforeend', '<span>PRO</span>'); });
//   await markedShot(page, [{ locator, label: 'PROPOSED: PRO lock here', kind: 'fix' }], '<abs>.png',
//     { banner: 'PROPOSAL, not built yet' });
//   await page.reload();
//
// Existing PNG (client's screenshot, simulator, PDF render), boxes in % of the image:
//   node <main checkout>/.claude/skills/ticket/mark-shot.mjs <in.png> <out.png> [--banner "text"] <spec> [...]
//   spec = x%,y%,w%,h%[@kind[/above|/below]][=label]   e.g.  '62,48,30,6@fix/below=PROPOSED: PRO lock here'
//   A label goes above its box when there is room. Force a side with /above or /below (live: place: 'below')
//   when the label would cover another marked element.

import { realpathSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const KINDS = {
  issue: { color: '#ff2d55', dash: false },
  fix: { color: '#16a34a', dash: true },
  info: { color: '#2563eb', dash: false },
};
const PAD = 6;

function normalize(target) {
  if (target && typeof target === 'object' && 'locator' in target) {
    const kind = target.kind ?? 'issue';
    if (!KINDS[kind]) throw new Error(`markedShot: unknown kind "${kind}" (issue | fix | info)`);
    return { locator: target.locator, label: target.label ?? '', kind, place: target.place ?? 'auto' };
  }
  return { locator: target, label: '', kind: 'issue', place: 'auto' };
}

export async function markedShot(page, targets, path, options = {}) {
  const { banner, ...screenshotOptions } = options;
  const items = (Array.isArray(targets) ? targets : [targets]).map(normalize);
  await items[0].locator.scrollIntoViewIfNeeded();
  const viewport = page.viewportSize();
  const viewportOnly = viewport && !screenshotOptions.fullPage && !screenshotOptions.clip;
  const marks = [];
  for (const item of items) {
    const box = await item.locator.boundingBox();
    if (!box) throw new Error(`markedShot: target is not visible — ${item.locator}`);
    const outside =
      viewportOnly &&
      (box.x < 0 || box.y < 0 || box.x + box.width > viewport.width || box.y + box.height > viewport.height);
    if (outside) {
      throw new Error(`markedShot: target falls outside the screenshot — ${item.locator} (pick a smaller target or pass { fullPage: true })`);
    }
    marks.push({ box, label: item.label, place: item.place, ...KINDS[item.kind] });
  }
  await page.evaluate(
    ({ marks, pad, banner }) => {
      const add = (css, text) => {
        const el = document.createElement('div');
        el.dataset.ticketMark = '';
        el.style.cssText = css.join(';');
        if (text) el.textContent = text;
        document.documentElement.appendChild(el);
        return el;
      };
      const labelCss = (color) => [
        'position:absolute', 'pointer-events:none', 'z-index:2147483647',
        `background:${color}`, 'color:#fff', 'font:600 13px/1.3 -apple-system,system-ui,sans-serif',
        'padding:4px 8px', 'border-radius:6px', 'max-width:360px', 'white-space:normal',
        'box-shadow:0 0 0 2px #fff, 0 2px 8px rgba(0,0,0,.25)',
      ];
      for (const m of marks) {
        const b = m.box;
        const left = Math.max(0, b.x + window.scrollX - pad);
        const top = Math.max(0, b.y + window.scrollY - pad);
        const width = b.x + window.scrollX + b.width + pad - left;
        const height = b.y + window.scrollY + b.height + pad - top;
        add([
          'position:absolute', 'pointer-events:none', 'z-index:2147483647', 'box-sizing:border-box',
          'border-radius:6px', `border:3px ${m.dash ? 'dashed' : 'solid'} ${m.color}`,
          'box-shadow:0 0 0 2px #fff, inset 0 0 0 2px #fff',
          `left:${left}px`, `top:${top}px`, `width:${width}px`, `height:${height}px`,
        ]);
        if (m.label) {
          const tag = add([...labelCss(m.color), `left:${left}px`, `top:${top}px`], m.label);
          const h = tag.offsetHeight;
          const pageRight = document.documentElement.scrollWidth;
          const fits = top - h - 6 >= window.scrollY;
          const above = m.place === 'above' || (m.place !== 'below' && fits);
          tag.style.top = `${above ? top - h - 6 : top + height + 6}px`;
          tag.style.left = `${Math.max(0, Math.min(left, pageRight - tag.offsetWidth - 4))}px`;
        }
      }
      if (banner) {
        add([
          ...labelCss('#111827'), `left:${window.scrollX + 12}px`, `top:${window.scrollY + 12}px`,
          'font-size:15px', 'padding:6px 12px',
        ], banner);
      }
    },
    { marks, pad: PAD, banner },
  );
  try {
    await page.screenshot({ path, ...screenshotOptions });
  } finally {
    await page.evaluate(() => {
      for (const mark of document.querySelectorAll('[data-ticket-mark]')) mark.remove();
    });
  }
}

const escapeXml = (s) =>
  s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

function parseSpec(spec) {
  const eq = spec.indexOf('=');
  const head = eq === -1 ? spec : spec.slice(0, eq);
  const label = eq === -1 ? '' : spec.slice(eq + 1);
  const [coords, kindPart = 'issue'] = head.split('@');
  const [kind, place = 'auto'] = kindPart.split('/');
  const [x, y, w, h] = coords.split(',').map(Number);
  if ([x, y, w, h].some((n) => !Number.isFinite(n) || n < 0 || n > 100)) {
    throw new Error(`mark-shot: "${spec}" is not x%,y%,w%,h%[@kind][=label] (each 0–100)`);
  }
  if (!KINDS[kind]) throw new Error(`mark-shot: unknown kind "${kind}" in "${spec}" (issue | fix | info)`);
  if (!['auto', 'above', 'below'].includes(place)) throw new Error(`mark-shot: unknown place "${place}" in "${spec}" (above | below)`);
  return { x, y, w, h, kind, label, place };
}

function svgLabel(text, color, x, y, fontSize, imageWidth) {
  const padX = fontSize * 0.6;
  const boxH = fontSize * 1.7;
  const boxW = Math.min(imageWidth - 4, text.length * fontSize * 0.58 + padX * 2);
  const left = Math.max(2, Math.min(x, imageWidth - boxW - 2));
  return `<rect x="${left}" y="${y}" width="${boxW}" height="${boxH}" rx="${fontSize * 0.4}" fill="${color}" stroke="#fff" stroke-width="2"/>` +
    `<text x="${left + padX}" y="${y + boxH * 0.68}" font-family="Helvetica, Arial, sans-serif" font-size="${fontSize}" font-weight="600" fill="#fff">${escapeXml(text)}</text>`;
}

async function markPng(input, output, specs, banner) {
  const { default: sharp } = await import('sharp');
  const { width, height } = await sharp(input).metadata();
  const stroke = Math.max(3, Math.round(width / 400));
  const fontSize = Math.max(13, Math.round(width / 90));
  const labelH = fontSize * 1.7;
  const parts = specs.map(parseSpec).map(({ x, y, w, h, kind, label, place }) => {
    const { color, dash } = KINDS[kind];
    const rx = (x * width) / 100;
    const ry = (y * height) / 100;
    const rw = (w * width) / 100;
    const rh = (h * height) / 100;
    const attrs = `x="${rx}" y="${ry}" width="${rw}" height="${rh}" rx="${stroke * 2}" fill="none"`;
    const dashAttr = dash ? ` stroke-dasharray="${stroke * 4},${stroke * 2}"` : '';
    let svg = `<rect ${attrs} stroke="#fff" stroke-width="${stroke + 4}"/><rect ${attrs} stroke="${color}" stroke-width="${stroke}"${dashAttr}/>`;
    if (label) {
      const above = place === 'above' || (place !== 'below' && ry - labelH - 6 >= 0);
      svg += svgLabel(label, color, rx, above ? ry - labelH - 6 : ry + rh + 6, fontSize, width);
    }
    return svg;
  });
  if (banner) parts.push(svgLabel(banner, '#111827', 12, 12, Math.round(fontSize * 1.15), width));
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}">${parts.join('')}</svg>`;
  await sharp(input).composite([{ input: Buffer.from(svg) }]).toFile(output);
}

// Compare real paths: the skill is reached through ~/.claude/skills (a symlink), so the
// argv path and import.meta.url differ and the CLI used to exit 0 without writing (28.10.2026).
if (process.argv[1] && realpathSync(process.argv[1]) === realpathSync(fileURLToPath(import.meta.url))) {
  const args = process.argv.slice(2);
  let banner = '';
  const bannerAt = args.indexOf('--banner');
  if (bannerAt !== -1) {
    banner = args[bannerAt + 1] ?? '';
    args.splice(bannerAt, 2);
  }
  const [input, output, ...specs] = args;
  if (!input || !output || specs.length === 0) {
    console.error('usage: node mark-shot.mjs <in.png> <out.png> [--banner "text"] <x%,y%,w%,h%[@issue|@fix|@info][/above|/below][=label]> [...]');
    process.exit(1);
  }
  await markPng(input, output, specs, banner);
}
