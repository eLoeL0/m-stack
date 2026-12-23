// node polish-look.mjs <url or file://…> <out folder> [states.mjs] [--quick]
// Takes the pictures of what a person sees, and finds the faults that a test does not see.
//
// states.mjs (yours, one per page):
//   export default { 'list open': async (page) => { …clicks…; return '.list [role=option]'; }, … }
//     A state returns the selector of the layer that it opened, or nothing. Name every state that a user can reach.
//   export const before = async (page, colorScheme) => { … }   optional: a login or theme cookie, before the page loads
//   export const themes = ['light'];   optional: for a project without a dark mode
//
// --quick: Chromium, laptop and phone only. For a part of a page.
// Exit code 1 = a covered layer, sideways scroll, cut text or a console error. Holes, small text and hues are for you to judge.
// Use localhost or a file. Live hosts can limit requests.
import { mkdirSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { resolve } from 'node:path';

const { chromium, webkit } = await import(`${homedir()}/Projects/ares/node_modules/playwright/index.mjs`);

const quick = process.argv.includes('--quick');
const [url, out, file] = process.argv.slice(2).filter((arg) => arg !== '--quick');
if (!url || !out) {
    console.error('usage: node polish-look.mjs <url> <out folder> [states.mjs] [--quick]');
    process.exit(2);
}
const { default: reachable = {}, before, themes = ['light', 'dark'] } = file ? await import(resolve(file)) : {};
const states = { start: async () => null, ...reachable };
mkdirSync(out, { recursive: true });
const SIZES = quick ? [[1440, 800], [390, 844]] : [[1440, 800], [1024, 768], [390, 844]]; // 800 high = a laptop. A higher window hides sticky faults.

/** Parts of `selector` that lie under another element. */
const covered = (page, selector) => page.evaluate((s) => [...document.querySelectorAll(s)].filter((el) => {
    const r = el.getBoundingClientRect();
    return [.1, .5, .9].some((x) => [.15, .5, .85].some((y) => {
        const top = document.elementFromPoint(r.left + r.width * x, r.top + r.height * y);
        return !top || !(el.contains(top) || top.contains(el));
    }));
}).map((el) => el.innerText.split('\n')[0]), selector);

const faults = () => {
    const seen = (el) => { const r = el.getBoundingClientRect(); return r.width > 1 && r.height > 1 && el.checkVisibility({ opacityProperty: true, visibilityProperty: true }); };
    const name = (el) => `${el.tagName.toLowerCase()}.${String(el.className?.baseVal ?? el.className).split(' ')[0]} "${(el.value || el.innerText || '').trim().replace(/\s+/g, ' ').slice(0, 28)}"`;
    const all = [...document.body.querySelectorAll('*')].filter(seen);
    const texts = all.filter((el) => el.matches('input,textarea') || [...el.childNodes].some((n) => n.nodeType === 3 && n.data.trim()));
    // A canvas turns every colour format (oklch, lab, color-mix) into r, g, b. A pattern for "rgb(" is blind to Tailwind 4.
    const pen = Object.assign(document.createElement('canvas'), { width: 1, height: 1 }).getContext('2d', { willReadFrequently: true });
    const known = new Map();
    const rgba = (colour) => {
        if (!known.has(colour)) {
            pen.clearRect(0, 0, 1, 1);
            pen.fillStyle = colour;
            pen.fillRect(0, 0, 1, 1);
            known.set(colour, [...pen.getImageData(0, 0, 1, 1).data]);
        }
        return known.get(colour);
    };
    const hues = {};
    for (const el of all) {
        const css = getComputedStyle(el);
        for (const colour of [css.color, css.backgroundColor, css.borderTopColor]) {
            const [r, g, b, a] = rgba(colour);
            const max = Math.max(r, g, b); const d = max - Math.min(r, g, b);
            if (d <= 60 || a < 77) continue; // greys and near-greys carry no hue
            const h = 60 * (max === r ? ((g - b) / d + 6) % 6 : max === g ? (b - r) / d + 2 : (r - g) / d + 4);
            (hues[Math.round(h / 30) * 30 % 360] ??= new Set()).add(name(el));
        }
    }
    const holes = all.filter((el) => el.offsetHeight > 160 && parseFloat(getComputedStyle(el).borderRadius) >= 12).flatMap((card) => {
        const box = card.getBoundingClientRect();
        const parts = [...card.querySelectorAll('*')].filter((el) => seen(el) && (texts.includes(el) || el.matches('svg,img,canvas,button'))).map((el) => el.getBoundingClientRect()).sort((a, b) => a.top - b.top);
        let end = box.top; let hole = 0;
        for (const p of parts) { hole = Math.max(hole, p.top - end); end = Math.max(end, p.bottom); }
        hole = Math.max(hole, box.bottom - end);
        return hole > 72 ? [`${name(card)} ${Math.round(hole)} px empty`] : [];
    });
    const sideways = document.documentElement.scrollWidth - innerWidth;
    return {
        sideways: sideways > 0 ? [`${sideways} px`] : [],
        cut: texts.filter((el) => el.scrollWidth > el.clientWidth + 1 && getComputedStyle(el).overflowX !== 'visible').map(name),
        holes,
        small: texts.filter((el) => parseFloat(getComputedStyle(el).fontSize) < 14).map(name),
        hues: Object.entries(hues).map(([h, who]) => `${h}° ${[...who][0]}`),
    };
};

const found = {}; // kind → fault → the places where it shows
let pictures = 0;
async function look(browser, engine, [width, height], colorScheme, state, reach) {
    const id = `${engine.name()}-${width}-${colorScheme}-${state.replaceAll(' ', '_')}`;
    const page = await browser.newPage({ viewport: { width, height }, colorScheme });
    const shoot = async (part) => { await page.screenshot({ path: `${out}/${id}${part}.png` }); pictures += 1; };
    const errors = [];
    page.on('console', (m) => m.type() === 'error' && errors.push(m.text().slice(0, 160)));
    page.on('pageerror', (e) => errors.push(e.message));
    try {
        await before?.(page, colorScheme);
        await page.goto(url, { waitUntil: 'load' });
        await page.waitForTimeout(1500);
        const opened = await reach(page);
        await page.waitForTimeout(500);
        const under = opened ? await covered(page, opened) : [];
        const result = { covered: under, errors, ...await page.evaluate(faults) };
        for (const [kind, list] of Object.entries(result)) for (const fault of new Set(list)) ((found[kind] ??= {})[fault] ??= []).push(id);
        // Few enough pictures to open them all: the whole page once per size and theme, then one per state. WebKit: the first screen.
        if (state !== 'start') await shoot('');
        else if (engine === webkit) await shoot('-0');
        else {
            const tall = await page.evaluate(() => document.documentElement.scrollHeight);
            for (let y = 0, i = 0; i === 0 || (y + 80 < tall && i < 12); y += height - 80, i += 1) { // per screen, never one long page
                await page.evaluate((top) => scrollTo({ top, behavior: 'instant' }), y);
                await page.waitForTimeout(250);
                await shoot(`-${i}`);
            }
        }
    } catch (error) {
        ((found.errors ??= {})[`state not reached: ${error.message.split('\n')[0]}`] ??= []).push(id);
    }
    await page.close();
}

for (const engine of quick ? [chromium] : [chromium, webkit]) {
    const browser = await engine.launch();
    const jobs = SIZES.flatMap((size) => themes.flatMap((scheme) => Object.entries(states).map(([state, reach]) => [size, scheme, state, reach])));
    // Four pages at a time: about a minute for six states, and the Mac stays usable.
    await Promise.all(Array.from({ length: 4 }, async () => { for (let job = jobs.shift(); job; job = jobs.shift()) await look(browser, engine, ...job); }));
    await browser.close();
}

writeFileSync(`${out}/faults.json`, JSON.stringify(found, null, 1));
for (const kind of ['covered', 'sideways', 'cut', 'errors', 'holes', 'small', 'hues']) {
    const list = Object.entries(found[kind] ?? {});
    console.log(`${kind}: ${list.length}`);
    for (const [fault, places] of list.slice(0, 12)) console.log(`  ${fault}  [${places.length}×, first ${places.sort()[0]}]`);
    if (list.length > 12) console.log(`  … ${list.length - 12} more in faults.json`);
}
console.log(`${pictures} pictures in ${resolve(out)}. A picture that you did not open does not count.`);
process.exitCode = ['covered', 'sideways', 'cut', 'errors'].some((kind) => Object.keys(found[kind] ?? {}).length) ? 1 : 0;
