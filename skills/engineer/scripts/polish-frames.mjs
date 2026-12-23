// Freeze a movement at the given times and photograph `clip`. `run` starts the movement.
//
// import { frames } from '…/polish-frames.mjs';
// const box = await page.locator('.card').boundingBox();
// await frames(page, `${out}/wave`, [0, 60, 120, 200, 320], box, () => page.getByText('+5 %').click());
export async function frames(page, name, times, clip, run) {
    await run();
    await page.evaluate(() => { window.runs = document.getAnimations().filter((a) => a.playState !== 'finished'); });
    for (const time of times) {
        await page.evaluate((at) => window.runs.forEach((a) => { a.pause(); a.currentTime = at; }), time);
        await page.screenshot({ path: `${name}-${String(time).padStart(4, '0')}.png`, clip });
    }
    await page.evaluate(() => window.runs.forEach((a) => (a.effect?.getComputedTiming().endTime === Infinity ? a.play() : a.finish())));
}
