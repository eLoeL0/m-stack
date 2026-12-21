import { describe, expect, it } from "vitest";

import type { JevAnswers, JevChoiceQuestion } from "@/lib/financials/jev/client";
import type { Tier } from "@/lib/jev-router/cells";
import { CELLS, LADDER } from "@/lib/jev-router/cells";
import { buildQuestions, formatRoute, pickCell, resolveRoute } from "@/lib/jev-router/route";

function answers(opts: {
  tier: Readonly<Record<string, number>>;
  choice?: string;
  fits?: number;
  priorMiss?: number;
  openDecision?: number;
  costlyIfWrong?: number;
}): JevAnswers {
  const keys = Object.keys(opts.tier);
  const best = keys.reduce((a, b) => ((opts.tier[b] as number) > (opts.tier[a] as number) ? b : a));
  return {
    fits: { type: "noul", noul: opts.fits ?? 0.98 },
    tier: { type: "choice", choice: opts.choice ?? best, probabilities: opts.tier },
    prior_miss: { type: "noul", noul: opts.priorMiss ?? 0.05 },
    open_decision: { type: "noul", noul: opts.openDecision ?? 0.88 },
    costly_if_wrong: { type: "noul", noul: opts.costlyIfWrong ?? 0.41 },
  };
}

function dist(tier: Tier, p = 0.93): Record<string, number> {
  const rest = (1 - p) / 3;
  return {
    mechanical: tier === "mechanical" ? p : rest,
    standard: tier === "standard" ? p : rest,
    hard: tier === "hard" ? p : rest,
    hardest: tier === "hardest" ? p : rest,
  };
}

describe("pickCell", () => {
  const rows: ReadonlyArray<{ tier: Tier; priorMiss: boolean; claude: string; codex: string }> = [
    { tier: "mechanical", priorMiss: false, claude: "sonnet56-medium", codex: "terra61-medium" },
    { tier: "standard", priorMiss: false, claude: "opus56-low", codex: "sol62-medium" },
    { tier: "hard", priorMiss: false, claude: "opus56-high", codex: "sol62-max" },
    { tier: "hardest", priorMiss: false, claude: "opus56-xhigh", codex: "astra62-xhigh" },
    { tier: "standard", priorMiss: true, claude: "opus56-high", codex: "sol62-max" },
    { tier: "mechanical", priorMiss: true, claude: "opus56-low", codex: "sol62-medium" },
    { tier: "hard", priorMiss: true, claude: "opus56-xhigh", codex: "astra62-xhigh" },
    { tier: "hardest", priorMiss: true, claude: "opus56-xhigh", codex: "astra62-xhigh" },
  ];

  for (const row of rows) {
    it(`${row.tier}${row.priorMiss ? " + prior miss" : ""} → ${row.claude} + ${row.codex}`, () => {
      expect(pickCell("claude", row.tier, row.priorMiss).id).toBe(row.claude);
      expect(pickCell("codex", row.tier, row.priorMiss).id).toBe(row.codex);
    });
  }

  it("never returns the last ladder step as a first dispatch below `hardest`", () => {
    for (const pool of ["claude", "codex"] as const) {
      const last = LADDER[pool][LADDER[pool].length - 1];
      for (const tier of ["mechanical", "standard", "hard"] as const) {
        expect(pickCell(pool, tier, false).id).not.toBe(last);
      }
    }
  });

  it("names only real cells of the right pool in each ladder, with no repeats", () => {
    for (const pool of ["claude", "codex"] as const) {
      const ids = LADDER[pool];
      expect(new Set(ids).size).toBe(ids.length);
      for (const id of ids) {
        expect(CELLS.some((cell) => cell.id === id && cell.pool === pool)).toBe(true);
      }
    }
  });

  it("keeps sonnet56-low out of every ladder — only the boss knows that a job is read-only", () => {
    expect(CELLS.some((cell) => cell.id === "sonnet56-low")).toBe(true);
    for (const pool of ["claude", "codex"] as const) {
      expect(LADDER[pool]).not.toContain("sonnet56-low");
    }
  });
});

describe("resolveRoute", () => {
  it("uses the argmax of the distribution, not `.choice`, and not key order", () => {
    const shuffled: Record<string, number> = { hardest: 0.05, hard: 0.8, mechanical: 0.05, standard: 0.1 };
    const result = resolveRoute(answers({ tier: shuffled, choice: "hard" }), { inputTokens: 100 });
    expect(result.tier).toBe("hard");
    expect(result.claude.id).toBe("opus56-high");
    expect(result.codex.id).toBe("sol62-max");
  });

  it("moves one ladder step up when the brief reports a prior miss", () => {
    const plain = resolveRoute(answers({ tier: dist("standard"), priorMiss: 0.69 }), { inputTokens: 10 });
    expect(plain.claude.id).toBe("opus56-low");
    expect(plain.codex.id).toBe("sol62-medium");

    const missed = resolveRoute(answers({ tier: dist("standard"), priorMiss: 0.7 }), { inputTokens: 10 });
    expect(missed.claude.id).toBe("opus56-high");
    expect(missed.codex.id).toBe("sol62-max");
  });

  it("gates on the chosen tier's probability at the 0,5 and 0,9 boundaries", () => {
    const gate = (p: number) => resolveRoute(answers({ tier: dist("hard", p) }), { inputTokens: 1 }).gate;
    expect(gate(0.91)).toBe("act");
    expect(gate(0.9)).toBe("confirm");
    expect(gate(0.5)).toBe("confirm");
    expect(gate(0.49)).toBe("unsure");
  });

  it("carries the diagnostics and the cost through", () => {
    const result = resolveRoute(
      answers({ tier: dist("hard"), fits: 0.98, openDecision: 0.88, costlyIfWrong: 0.41 }),
      { inputTokens: 812 },
    );
    expect(result.fits).toBe(0.98);
    expect(result.openDecision).toBe(0.88);
    expect(result.costlyIfWrong).toBe(0.41);
    expect(result.inputTokens).toBe(812);
    expect(result.usd).toBeCloseTo(812 * (0.042 / 1_000_000), 12);
  });

  it("throws when an answer has the wrong type", () => {
    const broken = { ...answers({ tier: dist("hard") }), fits: { type: "choice", choice: "x", probabilities: { x: 1 } } } as JevAnswers;
    expect(() => resolveRoute(broken, { inputTokens: 1 })).toThrow(/"fits"/);
  });
});

describe("formatRoute", () => {
  it("prints both pools with Slovak decimal commas", () => {
    const text = formatRoute(resolveRoute(answers({ tier: dist("hard") }), { inputTokens: 812 }));
    const lines = text.split("\n");
    expect(lines[0]).toBe("tier: hard · p=0,93 · act");
    expect(lines[1]).toBe("signals: fits 0,98 · prior miss 0,05 · open decision 0,88 · costly if wrong 0,41");
    expect(lines[2]).toBe(
      'Claude → claude-opus-5-6 @ high · 59 % score · 3,21 $/solve · Slopalytics code 21.12.2026 · Agent({model: "opus", effort: "high"})',
    );
    expect(lines[3]).toBe(
      "Codex  → gpt-6.2-sol @ max · 51 % score · 2,56 $/solve · Slopalytics code 10.12.2026 · codex-worker.sh --model sol --effort max",
    );
    expect(lines[4]).toBe(
      "grade line: <name>: hard — worker must decide something the brief leaves open → claude-opus-5-6 @ high | gpt-6.2-sol @ max",
    );
    expect(lines[5]).toBe("jev: 812 input tokens · 0,00003 $");
  });

  it("prints the full distribution only when the gate is unsure", () => {
    const unsure = formatRoute(resolveRoute(answers({ tier: { mechanical: 0.1, standard: 0.3, hard: 0.35, hardest: 0.25 } }), { inputTokens: 5 }));
    expect(unsure.split("\n")[1]).toBe("distribution: mechanical 0,10 · standard 0,30 · hard 0,35 · hardest 0,25");
    const sure = formatRoute(resolveRoute(answers({ tier: dist("hard") }), { inputTokens: 5 }));
    expect(sure).not.toContain("distribution:");
  });
});

describe("buildQuestions", () => {
  it("asks exactly the five ids, with the four tier options", () => {
    const questions = buildQuestions();
    expect(Object.keys(questions).sort()).toEqual(["costly_if_wrong", "fits", "open_decision", "prior_miss", "tier"]);
    const tier = questions.tier as JevChoiceQuestion;
    expect(tier.type).toBe("choice");
    expect(Object.keys(tier.criteria)).toEqual(["mechanical", "standard", "hard", "hardest"]);
    for (const [id, question] of Object.entries(questions)) {
      if (id === "tier") continue;
      expect(question.type).toBe("noul");
    }
  });
});
