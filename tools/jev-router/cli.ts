/**
 * Grade ONE task brief with Jev and print the best Claude AND Codex worker cell
 * by measured price/performance (cost per solve).
 *
 *   pnpm jev:route -- "rename getFoo to getBar across lib/"
 *   echo "<brief>" | pnpm jev:route
 *   pnpm jev:route -- --json "<brief>"
 *
 * Run through a login shell (`zsh -lc`) — TYPESAFE_API_KEY lives in ~/.zshrc.
 * Jev is a witness, not the judge: the boss owns the final grade.
 */
import { askJev, jevUsd } from "@/lib/financials/jev/client";
import type { JevUsage } from "@/lib/financials/jev/client";
import { buildQuestions, formatRoute, resolveRoute } from "@/lib/jev-router/route";

const FITS_FLOOR = 0.5;

function fail(message: string): never {
  process.stderr.write(`${message}\n`);
  process.exit(1);
}

async function readStdin(): Promise<string> {
  if (process.stdin.isTTY) return "";
  const chunks: Buffer[] = [];
  for await (const chunk of process.stdin) chunks.push(Buffer.from(chunk));
  return Buffer.concat(chunks).toString("utf8");
}

async function main(): Promise<void> {
  const argv = process.argv.slice(2);
  const json = argv.includes("--json");
  const brief = (argv.filter((arg) => arg !== "--json").join(" ").trim() || (await readStdin()).trim());

  if (brief === "") fail("jev-router: empty brief — pass it as arguments or on stdin");
  if (!process.env.TYPESAFE_API_KEY) {
    fail("jev-router: TYPESAFE_API_KEY is not set — it lives in ~/.zshrc, so run through a login shell (zsh -lc)");
  }

  let usage: JevUsage = { inputTokens: 0, outputTokens: 0 };
  const questions = buildQuestions();

  try {
    const answers = await askJev({ brief }, questions, { onUsage: (u) => (usage = u) });
    const result = resolveRoute(answers, { inputTokens: usage.inputTokens });

    if (result.fits < FITS_FLOOR) {
      fail(
        `jev-router: not a dispatchable coding task (fits ${result.fits.toFixed(2).replace(".", ",")}) — grade it yourself, cost ${jevUsd(usage.inputTokens).toFixed(5).replace(".", ",")} $`,
      );
    }

    process.stdout.write(`${json ? JSON.stringify(result, null, 2) : formatRoute(result)}\n`);
  } catch (error) {
    fail(`jev-router: ${error instanceof Error ? error.message : String(error)}`);
  }
}

void main();
