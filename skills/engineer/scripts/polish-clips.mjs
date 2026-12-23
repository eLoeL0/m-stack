// Find a recording of a real app that moves the way your part should move, and look at it frame by frame.
//
// node polish-clips.mjs find <words…>                      the 10 best clips: code, length, title, tags, what happens
// node polish-clips.mjs show <code> <out folder>           12 frames over the whole clip in one picture
// node polish-clips.mjs show <code> <out folder> 1.2 1.8   12 frames between two times (seconds): the movement itself
//
// Source: github.com/21ar/open-ui, fixed to one version. It downloads the index and one clip, never the whole library (5 GB).
// Exit code 1 = nothing found, or the library cannot be reached. Then use the web search of polish.md, part 5.
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const LIBRARY = 'https://raw.githubusercontent.com/21ar/open-ui/e12565d59c7d980fa5bb6c4682a8d550dbc22db5/library';
const FRAMES = 12;

const stop = (message, code = 1) => { console.error(message); process.exit(code); };
const download = async (path) => {
    const response = await fetch(`${LIBRARY}/${path.split('/').map(encodeURIComponent).join('/')}`).catch((error) => stop(`library not reachable: ${error.message}`));
    return response.ok ? response : stop(`library not reachable: HTTP ${response.status} for ${path}`);
};

const [command, ...args] = process.argv.slice(2);
const [code, out, from, to] = args;
const valid = (command === 'find' && args.length > 0) || (command === 'show' && out && (from === undefined || Number(to) > Number(from)));
if (!valid) stop('usage: node polish-clips.mjs find <words…> | show <code> <out folder> [from to]', 2);

const [head, ...rows] = [...(await (await download('index/inventory.csv')).text()).matchAll(/((?:(?:"(?:[^"]|"")*"|[^,"\r\n]*),)*(?:"(?:[^"]|"")*"|[^,"\r\n]*))(?:\r?\n|$)/g)]
    .map(([, line]) => [...line.matchAll(/(?:^|,)(?:"((?:[^"]|"")*)"|([^,"]*))/g)].map(([, quoted, plain]) => quoted?.replaceAll('""', '"') ?? plain));
const clips = rows.map((row) => Object.fromEntries(head.map((name, i) => [name, row[i]])))
    .filter((clip) => clip.video && ['shots', 'appsites'].includes(clip.section));

if (command === 'find') {
    const words = args.join(' ').toLowerCase().match(/[a-z0-9]+/g) ?? [];
    const score = new Map(clips.map((clip) => [clip, 0]));
    for (const word of words) {
        const starts = new RegExp(`\\b${word.replace(/(?<=...)s$/, '')}`, 'i');
        const hits = clips.map((clip) => [clip, 3 * starts.test(clip.title) + 2 * starts.test(clip.interaction) + starts.test(clip.description)]).filter(([, points]) => points);
        for (const [clip, points] of hits) score.set(clip, score.get(clip) + points * Math.log(clips.length / hits.length)); // a rare word counts more
    }
    const best = [...score].filter(([, points]) => points > 0).sort((a, b) => b[1] - a[1]).slice(0, 10);
    if (!best.length) stop(`no clip for "${args.join(' ')}". Tags: ${[...new Set(clips.flatMap((clip) => clip.interaction.split(', ')))].filter(Boolean).sort().join(', ')}`);
    for (const [clip] of best) console.log(`${clip.reference_code} · ${Number(clip['duration seconds']).toFixed(1)} s · ${clip.title}\n  ${clip.interaction}\n  ${clip.description}\n`);
} else {
    const clip = clips.find((entry) => entry.reference_code === code) ?? stop(`no clip with the code ${code}`);
    mkdirSync(out, { recursive: true });
    const video = join(out, `${code}.mp4`);
    if (!existsSync(video)) writeFileSync(video, Buffer.from(await (await download(clip.video)).arrayBuffer()));
    const start = Number(from ?? 0);
    const step = (Number(to ?? clip['duration seconds']) - start) / FRAMES;
    const picture = join(out, `${code}${from === undefined ? '' : `-${from}-${to}`}.png`);
    const phone = clip.section === 'shots' ? 'crop=iw*2/3:ih,' : ''; // the phone stands in the middle, the rest is an empty background
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-ss', String(start), '-i', video, '-vf', `fps=${1 / step}:round=up:start_time=0,${phone}scale=480:-2,tile=4x${FRAMES / 4}`, '-frames:v', '1', picture], { stdio: 'inherit' });
    console.log(`${clip.title}\n${clip.description}\n${picture}\nleft to right, seconds: ${Array.from({ length: FRAMES }, (_, i) => (start + i * step).toFixed(2)).join(' ')}`);
}
