/**
 * Grade ONE task brief and pick the worker cell for each pool.
 *
 * Jev judges exactly one thing — the task's TIER (plus a few diagnostics).
 * Every mapping from that tier to a model, an effort and a dispatch line is
 * done by the code below, from the table in `cells.ts`. A probability is
 * evidence; the cell it implies is arithmetic, and the boss still owns the
 * final grade.
 *
 * Pure: no I/O, no clock, no env. The CLI does the HTTP call.
 */
import type { JevAnswers, JevChoiceAnswer, JevNoulAnswer, JevQuestions } from "@/lib/financials/jev/client";
import { jevUsd } from "@/lib/financials/jev/client";
import type { Cell, Pool, Tier } from "@/lib/jev-router/cells";
import { CELLS, LADDER, TIER_START } from "@/lib/jev-router/cells";

/** A prior miss counts as reported from here up — below it the brief is only hinting. */
const PRIOR_MISS_TRUE = 0.7;

export const TIERS: readonly Tier[] = ["mechanical", "standard", "hard", "hardest"];

const TIER_CRITERIA: Readonly<Record<Tier, string>> = {
  mechanical:
    "Rename, move, boilerplate, apply a line-by-line spec, read-only sweep to locate code. Nothing to decide.",
  standard:
    "The brief says exactly what to change and where; the worker applies it, adds tests and error handling. Any miss is caught by tsc, tests, or the boss's review.",
  hard: "The worker must DECIDE something the brief leaves open — a data shape, an algorithm, a migration step, concurrency, a scoring or legal judgement, an adversarial review.",
  hardest:
    "Frontier work, or a wrong-but-compiling answer would be expensive: publishes data about a company or person, touches money, production data, or is irreversible.",
};

/** The one-line "why" that goes on the boss's grade line. */
const TIER_REASON: Readonly<Record<Tier, string>> = {
  mechanical: "nothing to decide — rename, move, boilerplate, apply a spec",
  standard: "brief says what to change and where; tsc, tests and review catch a miss",
  hard: "worker must decide something the brief leaves open",
  hardest: "a wrong-but-compiling answer would be expensive",
};

export function buildQuestions(): JevQuestions {
  return {
    fits: {
      type: "noul",
      instructions:
        "Is this a software task a coding agent could be dispatched on (edit code, write a script, sweep a codebase, review a diff, write a migration)? Not: a question to answer in chat, a product decision, an empty or nonsense brief.",
      criteria: {
        true: "It describes work on a codebase that an agent could carry out and hand back as a diff, a script, or a written review.",
        false: "It is a question to answer in conversation, a product or commercial decision, or it is empty, nonsense, or too vague to dispatch on.",
      },
    },
    tier: { type: "choice", instructions: "How hard is this task for the coding agent that will do it?", criteria: TIER_CRITERIA },
    prior_miss: {
      type: "noul",
      instructions: "Does the brief say an earlier attempt at this same task failed, was rejected, or came back shallow?",
      criteria: {
        true: "The brief mentions a previous attempt that failed, was rejected, was incomplete, or has to be redone.",
        false: "The brief reads as a first attempt at this work.",
      },
    },
    open_decision: {
      type: "noul",
      instructions: "Does the worker have to make a design choice the brief does not settle?",
      criteria: {
        true: "At least one decision — a data shape, an algorithm, a sequence, a trade-off — is left to the worker.",
        false: "Every choice that matters is already settled in the brief.",
      },
    },
    costly_if_wrong: {
      type: "noul",
      instructions:
        "Would a wrong answer that still compiles and passes tests be expensive — published data, money, production, legal, irreversible?",
      criteria: {
        true: "A silently wrong result would reach published data, money, production data, a legal position, or could not be undone.",
        false: "A wrong result would be caught cheaply and reverted without cost.",
      },
    },
  };
}

export type Gate = "act" | "confirm" | "unsure";

export interface RouteResult {
  readonly tier: Tier;
  readonly tierProbabilities: Readonly<Record<Tier, number>>;
  readonly confidence: number; // p of the chosen tier
  readonly gate: Gate; // >0.9 act · 0.5–0.9 confirm · <0.5 unsure
  readonly fits: number;
  readonly priorMiss: number;
  readonly openDecision: number;
  readonly costlyIfWrong: number;
  readonly claude: Cell;
  readonly codex: Cell;
  readonly inputTokens: number;
  readonly usd: number;
}

function noul(answers: JevAnswers, id: string): number {
  const answer = answers[id];
  if (answer == null || answer.type !== "noul") {
    throw new Error(`jev-router: answer "${id}" is missing or is not a noul`);
  }
  return (answer as JevNoulAnswer).noul;
}

function choice(answers: JevAnswers, id: string): JevChoiceAnswer {
  const answer = answers[id];
  if (answer == null || answer.type !== "choice") {
    throw new Error(`jev-router: answer "${id}" is missing or is not a choice`);
  }
  return answer as JevChoiceAnswer;
}

/** Re-derived, never read off `.choice` — one answer in 300 disagrees with its own distribution. */
function argmaxTier(probabilities: Readonly<Record<string, number>>): { tier: Tier; probabilities: Record<Tier, number> } {
  const out = {} as Record<Tier, number>;
  for (const tier of TIERS) {
    const p = probabilities[tier];
    if (typeof p !== "number" || !Number.isFinite(p)) {
      throw new Error(`jev-router: tier distribution has no finite probability for "${tier}"`);
    }
    out[tier] = p;
  }
  let best: Tier = TIERS[0] as Tier;
  for (const tier of TIERS) {
    if (out[tier] > out[best]) best = tier;
  }
  return { tier: best, probabilities: out };
}

function gateOf(confidence: number): Gate {
  if (confidence > 0.9) return "act";
  if (confidence >= 0.5) return "confirm";
  return "unsure";
}

/**
 * The pool's cell on the tier's starting ladder step, one step up after a reported miss.
 *
 * The ladder itself — which model and effort sits on each step — is chosen by
 * cost per solve in the routing reference; the pools are measured on different
 * boards, so scores are never compared here.
 */
export function pickCell(pool: Pool, tier: Tier, priorMiss: boolean): Cell {
  const ladder = LADDER[pool];
  const step = Math.min(TIER_START[pool][tier] + (priorMiss ? 1 : 0), ladder.length - 1);
  const id = ladder[step];
  const cell = CELLS.find((candidate) => candidate.pool === pool && candidate.id === id);
  if (cell == null) throw new Error(`jev-router: ladder step ${step} of pool "${pool}" names no cell`);
  return cell;
}

export function resolveRoute(answers: JevAnswers, usage: { inputTokens: number }): RouteResult {
  const { tier, probabilities } = argmaxTier(choice(answers, "tier").probabilities);
  const confidence = probabilities[tier];
  const priorMiss = noul(answers, "prior_miss");
  const escalate = priorMiss >= PRIOR_MISS_TRUE;

  return {
    tier,
    tierProbabilities: probabilities,
    confidence,
    gate: gateOf(confidence),
    fits: noul(answers, "fits"),
    priorMiss,
    openDecision: noul(answers, "open_decision"),
    costlyIfWrong: noul(answers, "costly_if_wrong"),
    claude: pickCell("claude", tier, escalate),
    codex: pickCell("codex", tier, escalate),
    inputTokens: usage.inputTokens,
    usd: jevUsd(usage.inputTokens),
  };
}

function sk(value: number, decimals: number): string {
  return value.toFixed(decimals).replace(".", ",");
}

function cellLine(label: string, cell: Cell): string {
  return `${label} → ${cell.model} @ ${cell.effort} · ${Math.round(cell.pass1 * 100)} % score · ${sk(cell.usdPerSolve, 2)} $/solve · ${cell.board} · ${cell.dispatch}`;
}

export function formatRoute(result: RouteResult): string {
  const lines: string[] = [`tier: ${result.tier} · p=${sk(result.confidence, 2)} · ${result.gate}`];

  if (result.gate === "unsure") {
    lines.push(`distribution: ${TIERS.map((tier) => `${tier} ${sk(result.tierProbabilities[tier], 2)}`).join(" · ")}`);
  }

  lines.push(
    `signals: fits ${sk(result.fits, 2)} · prior miss ${sk(result.priorMiss, 2)} · open decision ${sk(result.openDecision, 2)} · costly if wrong ${sk(result.costlyIfWrong, 2)}`,
    cellLine("Claude", result.claude),
    cellLine("Codex ", result.codex),
    `grade line: <name>: ${result.tier} — ${TIER_REASON[result.tier]} → ${result.claude.model} @ ${result.claude.effort} | ${result.codex.model} @ ${result.codex.effort}`,
    `jev: ${result.inputTokens} input tokens · ${sk(result.usd, 5)} $`,
  );

  return lines.join("\n");
}
