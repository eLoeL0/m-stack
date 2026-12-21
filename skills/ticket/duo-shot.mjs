// Before → after proof for /ticket: real screenshots, cropped and stitched side by side.
//
//   node <main checkout>/.claude/skills/ticket/duo-shot.mjs <abs out.png> '<json>'
//
// json = { "title": "...", "before": SIDE, "after": SIDE }
// SIDE = { "file": "A1-before-x.png", "crop": [[x, y, w, h], ...], "say": "...", "app": false }
//   file  relative to the folder of out.png, or absolute
//   crop  pixels of that file. Several crops sit next to each other.
//   say   one plain sentence under that side
//   app   false skips the app logo crop. Default: the logo at the top left of the shot is added.
//
// Pixels are cropped and enlarged, never redrawn. Only the title, tags, arrow and sentences are added.

import { createRequire } from 'node:module';
import { dirname, isAbsolute, join, resolve } from 'node:path';

// This file lives in m-stack, but sharp is installed in the eFaktura checkout.
const sharp = createRequire('/Users/martinhatlas/Projects/eFaktura/package.json')('sharp');

const SCALE = 2;
const APP_CROP = [5, 8, 255, 40];
const PAD = 64;
const TITLE_FONT = 56;
const TITLE_LINE = 72;
const TAG_H = 56;
const TAG_FONT = 32;
const CARD_PAD = 24;
const ROW_GAP = 16;
const CROP_GAP = 12;
const SAY_FONT = 36;
const SAY_LINE = 50;
const ARROW_W = 120;
const FONT = 'Helvetica Neue, Helvetica, Arial, sans-serif';

function fail(message) {
  console.error(`duo-shot: ${message}`);
  process.exit(1);
}

const escapeXml = (s) =>
  s.replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

function wrap(text, maxChars) {
  const lines = [];
  let line = '';
  for (const word of text.split(/\s+/)) {
    if (line && `${line} ${word}`.length > maxChars) {
      lines.push(line);
      line = word;
    } else {
      line = line ? `${line} ${word}` : word;
    }
  }
  if (line) lines.push(line);
  return lines;
}

function assertSide(name, side) {
  if (!side || typeof side.file !== 'string' || typeof side.say !== 'string') {
    fail(`"${name}" needs "file" and "say"`);
  }
  const isCrop = (c) => Array.isArray(c) && c.length === 4 && c.every(Number.isInteger);
  if (!Array.isArray(side.crop) || side.crop.length === 0 || !side.crop.every(isCrop)) {
    fail(`"${name}.crop" must be a list of [x, y, w, h] in whole pixels`);
  }
}

async function cut(path, [left, top, width, height]) {
  const { width: maxW, height: maxH } = await sharp(path).metadata();
  if (left < 0 || top < 0 || width < 1 || height < 1 || left + width > maxW || top + height > maxH) {
    fail(`crop ${[left, top, width, height]} falls outside ${path} (${maxW}x${maxH})`);
  }
  const input = await sharp(path)
    .extract({ left, top, width, height })
    .resize({ width: width * SCALE, kernel: 'lanczos3' })
    .png()
    .toBuffer();
  return { input, width: width * SCALE, height: height * SCALE };
}

async function loadSide(folder, side) {
  const path = isAbsolute(side.file) ? side.file : join(folder, side.file);
  const crops = await Promise.all(side.crop.map((crop) => cut(path, crop)));
  const app = side.app === false ? null : await cut(path, APP_CROP);
  const rowW = crops.reduce((sum, c) => sum + c.width, 0) + CROP_GAP * (crops.length - 1);
  const rowH = Math.max(...crops.map((c) => c.height));
  return {
    app,
    crops,
    say: side.say,
    width: Math.max(rowW, app?.width ?? 0),
    height: rowH + (app ? app.height + ROW_GAP : 0),
  };
}

function placeSide(side, left, top) {
  const layers = [];
  let y = top;
  if (side.app) {
    layers.push({ input: side.app.input, left, top: y });
    y += side.app.height + ROW_GAP;
  }
  let x = left;
  for (const crop of side.crops) {
    layers.push({ input: crop.input, left: x, top: y });
    x += crop.width + CROP_GAP;
  }
  return layers;
}

function sideSvg({ label, color, sayColor, left, tagTop, cardW, cardH, sayLines }) {
  const cardTop = tagTop + TAG_H + 20;
  const tagW = Math.round(label.length * TAG_FONT * 0.68 + 48);
  const say = sayLines
    .map(
      (text, i) =>
        `<text x="${left + 4}" y="${cardTop + cardH + 20 + SAY_LINE * (i + 1) - 12}" font-size="${SAY_FONT}" ` +
        `font-weight="700" fill="${sayColor}">${escapeXml(text)}</text>`,
    )
    .join('');
  return (
    `<rect x="${left}" y="${tagTop}" width="${tagW}" height="${TAG_H}" rx="12" fill="${color}"/>` +
    `<text x="${left + 24}" y="${tagTop + 39}" font-size="${TAG_FONT}" font-weight="700" fill="#fff">${label}</text>` +
    `<rect x="${left}" y="${cardTop}" width="${cardW}" height="${cardH}" rx="24" fill="#fff" stroke="#dcdce2"/>` +
    say
  );
}

const [out, raw] = process.argv.slice(2);
if (!out || !raw || !isAbsolute(out)) fail("usage: node duo-shot.mjs <abs out.png> '<json>'");

let spec;
try {
  spec = JSON.parse(raw);
} catch (err) {
  fail(`bad json: ${err.message}`);
}
if (typeof spec.title !== 'string' || !spec.title) fail('"title" is required');
assertSide('before', spec.before);
assertSide('after', spec.after);

try {
  const folder = dirname(resolve(out));
  const before = await loadSide(folder, spec.before);
  const after = await loadSide(folder, spec.after);

  const cardW = Math.max(before.width, after.width) + CARD_PAD * 2;
  const cardH = Math.max(before.height, after.height) + CARD_PAD * 2;
  const width = PAD * 2 + cardW * 2 + ARROW_W;
  const leftA = PAD;
  const leftB = PAD + cardW + ARROW_W;

  const titleLines = wrap(spec.title, Math.floor((width - PAD * 2) / (TITLE_FONT * 0.52)));
  const beforeSay = wrap(before.say, Math.floor(cardW / (SAY_FONT * 0.52)));
  const afterSay = wrap(after.say, Math.floor(cardW / (SAY_FONT * 0.52)));
  const tagTop = PAD + titleLines.length * TITLE_LINE + 44;
  const cardTop = tagTop + TAG_H + 20;
  const height =
    cardTop + cardH + 20 + Math.max(beforeSay.length, afterSay.length) * SAY_LINE + PAD;
  const arrowY = cardTop + Math.round(cardH / 2);
  const arrowX = leftA + cardW + 24;

  const svg =
    `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" font-family="${FONT}">` +
    `<rect width="100%" height="100%" fill="#f4f4f6"/>` +
    titleLines
      .map(
        (text, i) =>
          `<text x="${PAD}" y="${PAD + TITLE_LINE * (i + 1) - 14}" font-size="${TITLE_FONT}" font-weight="700" fill="#17171c">${escapeXml(text)}</text>`,
      )
      .join('') +
    sideSvg({ label: 'BEFORE THE FIX', color: '#d92d3a', sayColor: '#b3202c', left: leftA, tagTop, cardW, cardH, sayLines: beforeSay }) +
    sideSvg({ label: 'AFTER THE FIX', color: '#12874f', sayColor: '#0c6d3f', left: leftB, tagTop, cardW, cardH, sayLines: afterSay }) +
    `<path d="M${arrowX} ${arrowY}H${arrowX + 68}M${arrowX + 48} ${arrowY - 18}L${arrowX + 70} ${arrowY}L${arrowX + 48} ${arrowY + 18}" ` +
    `stroke="#7a7a85" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>` +
    `</svg>`;

  await sharp(Buffer.from(svg))
    .composite([
      ...placeSide(before, leftA + CARD_PAD, cardTop + CARD_PAD),
      ...placeSide(after, leftB + CARD_PAD, cardTop + CARD_PAD),
    ])
    .png()
    .toFile(out);
  console.log(out);
} catch (err) {
  fail(err instanceof Error ? err.message : String(err));
}
