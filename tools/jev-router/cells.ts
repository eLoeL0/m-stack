/**
 * The worker cells we are allowed to dispatch, as data.
 *
 * Source of truth: `.claude/skills/teamwork/references/deepswe-routing.md`
 * (Claude cells 21.12.2026, Codex cells 10.12.2026). Update that file first, then this table — never
 * the other way round.
 *
 * Each pool is an ordered ladder chosen there by cost per solve; a tier starts
 * on a fixed step and a reported miss moves one step up. Slopalytics re-weighted
 * its code score between the two readings, so `pass1` is display-only: it is never
 * compared across pools, and the ladder step — not the score — decides the route.
 */

export type Pool = "claude" | "codex";
export type Tier = "mechanical" | "standard" | "hard" | "hardest";

export interface Cell {
  readonly id: string;
  readonly pool: Pool;
  readonly model: string; // model id as the provider names it
  readonly effort: "low" | "medium" | "high" | "xhigh" | "max";
  /** Pass rate on `board`, 0..1. Comparable only inside one pool. */
  readonly pass1: number;
  readonly usdPerTask: number;
  readonly usdPerSolve: number;
  readonly board: "Slopalytics code 21.12.2026" | "Slopalytics code 10.12.2026";
  /** The exact dispatch form the boss pastes. */
  readonly dispatch: string;
}

export const CELLS: readonly Cell[] = [
  // In no ladder: boss-picked read-only sweeps only. A brief does not reliably say that nothing gets edited.
  { id: "sonnet56-low",    pool: "claude", model: "claude-sonnet-5-6", effort: "low",    pass1: 0.451, usdPerTask: 0.56, usdPerSolve: 1.25, board: "Slopalytics code 21.12.2026", dispatch: 'Agent({model: "sonnet", effort: "low"})' },
  // Never terminal-heavy work.
  { id: "sonnet56-medium", pool: "claude", model: "claude-sonnet-5-6", effort: "medium", pass1: 0.498, usdPerTask: 0.74, usdPerSolve: 1.48, board: "Slopalytics code 21.12.2026", dispatch: 'Agent({model: "sonnet", effort: "medium"})' },
  { id: "opus56-low",      pool: "claude", model: "claude-opus-5-6",   effort: "low",    pass1: 0.585, usdPerTask: 1.32, usdPerSolve: 2.26, board: "Slopalytics code 21.12.2026", dispatch: 'Agent({model: "opus", effort: "low"})' },
  { id: "opus56-high",     pool: "claude", model: "claude-opus-5-6",   effort: "high",   pass1: 0.59,  usdPerTask: 1.89, usdPerSolve: 3.21, board: "Slopalytics code 21.12.2026", dispatch: 'Agent({model: "opus", effort: "high"})' },
  { id: "opus56-xhigh",    pool: "claude", model: "claude-opus-5-6",   effort: "xhigh",  pass1: 0.594, usdPerTask: 3.24, usdPerSolve: 5.45, board: "Slopalytics code 21.12.2026", dispatch: 'Agent({model: "opus", effort: "xhigh"})' },
  // Never terminal-heavy work.
  { id: "terra61-medium",  pool: "codex",  model: "gpt-6.1-terra",     effort: "medium", pass1: 0.337, usdPerTask: 0.27, usdPerSolve: 0.79, board: "Slopalytics code 10.12.2026", dispatch: "codex-worker.sh --model terra --effort medium" },
  { id: "sol62-medium",    pool: "codex",  model: "gpt-6.2-sol",       effort: "medium", pass1: 0.473, usdPerTask: 0.55, usdPerSolve: 1.15, board: "Slopalytics code 10.12.2026", dispatch: "codex-worker.sh --model sol --effort medium" },
  { id: "sol62-max",       pool: "codex",  model: "gpt-6.2-sol",       effort: "max",    pass1: 0.507, usdPerTask: 1.30, usdPerSolve: 2.56, board: "Slopalytics code 10.12.2026", dispatch: "codex-worker.sh --model sol --effort max" },
  { id: "astra62-xhigh",   pool: "codex",  model: "gpt-6.2-astra",     effort: "xhigh",  pass1: 0.55,  usdPerTask: 3.40, usdPerSolve: 6.18, board: "Slopalytics code 10.12.2026", dispatch: "codex-worker.sh --model astra --effort xhigh" },
];

/** Each pool's ladder, cheapest first; the last step is escalation only, never a first dispatch below `hardest`. */
export const LADDER: Readonly<Record<Pool, readonly string[]>> = {
  claude: ["sonnet56-medium", "opus56-low", "opus56-high", "opus56-xhigh"],
  codex: ["terra61-medium", "sol62-medium", "sol62-max", "astra62-xhigh"],
};

/** The ladder step each tier starts on; a reported prior miss adds one, capped at the last step. */
export const TIER_START: Readonly<Record<Pool, Readonly<Record<Tier, number>>>> = {
  claude: { mechanical: 0, standard: 1, hard: 2, hardest: 3 },
  codex: { mechanical: 0, standard: 1, hard: 2, hardest: 3 },
};
