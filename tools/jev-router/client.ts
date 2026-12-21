/**
 * Jev (TypeSafe System One) — a typed judgement primitive, used here as a
 * SECOND READER of Czech annual accounts.
 *
 * WHY A CLIENT OF ITS OWN
 *   Three of the four readers in the CZ ladder feed the same parser
 *   (`lib/justice/cz-robust-parser.ts`), so "cross-engine agreement" is often
 *   one parser agreeing with itself. Jev is the only genuinely independent
 *   judgement in the stack, which is exactly why its answers have to be
 *   distrusted mechanically before they are read.
 *
 * WHAT IT IS AND IS NOT
 *   It is a WITNESS, never the judge. It returns typed answers plus calibrated
 *   probabilities — never text — and it sees TEXT ONLY. It cannot open a PDF,
 *   read a scan or look at a table image.
 *
 * 🔴 THE THREE HARD-WON RULES, all enforced by `validateJevAnswers` below.
 *   1. One answer in 300 (measured 17.09.2026, contact-check dry run) came back
 *      with a `choice` that was NOT the argmax of its own distribution. Never
 *      read `.choice` without re-deriving the argmax.
 *   2. A `choice`'s probabilities sum to 1, so something ALWAYS wins — even on
 *      a page where nothing fits. Every Choice needs a separate existence
 *      `noul`, and the caller gates on the noul first.
 *   3. Typed does not mean sane. Validate the shape, the keys, the range and
 *      the sum before acting; raise instead of quietly skewing a number that
 *      will be published as a fact about a company.
 *
 * COST — $0,042 per million input tokens, output tokens free. Every independent
 * question belongs in ONE call: they run in parallel and an extra question is
 * nearly free (measured: 4 questions ≈ 1 244 input tokens vs 1 question ≈ 739).
 */

const ENDPOINT = "https://api.typesafe.ai/v1/systemone";
const MODEL = "jev-latest";

/** Total attempts, not retries. Only 429 and 5xx are retried. */
const MAX_ATTEMPTS = 3;
const BACKOFF_BASE_MS = 500;

/** Probabilities are allowed to miss 1 by this much before we call the answer malformed. */
const SUM_TOLERANCE = 0.02;

/** The API caps a Choice at 255 options. Past it, split the question in two stages. */
export const MAX_CHOICE_OPTIONS = 255;

// ── Questions ─────────────────────────────────────────────────────────────

/**
 * A yes/no judgement. The returned number IS the answer — near 0,5 means torn,
 * not "medium confidence". `criteria` is optional but worth writing: it is what
 * stops "true" and "false" meaning different things to us and to the model.
 */
export interface JevNoulQuestion {
  readonly type: "noul";
  readonly instructions: string;
  readonly criteria?: { readonly true: string; readonly false: string };
}

/** Pick one of the offered ids. `criteria` is an OBJECT of id → what it means. */
export interface JevChoiceQuestion {
  readonly type: "choice";
  readonly instructions: string;
  readonly criteria: Readonly<Record<string, string>>;
}

export type JevQuestion = JevNoulQuestion | JevChoiceQuestion;

/**
 * Question ids are for OUR code only — they never reach the model, so the whole
 * meaning has to live in `instructions`.
 */
export type JevQuestions = Readonly<Record<string, JevQuestion>>;

// ── Answers ───────────────────────────────────────────────────────────────

export interface JevNoulAnswer {
  readonly type: "noul";
  /** P(true), 0..1. */
  readonly noul: number;
}

export interface JevChoiceAnswer {
  readonly type: "choice";
  readonly choice: string;
  readonly probabilities: Readonly<Record<string, number>>;
  readonly confidence?: number;
}

export type JevAnswer = JevNoulAnswer | JevChoiceAnswer;
export type JevAnswers = Readonly<Record<string, JevAnswer>>;

// ── Validation ────────────────────────────────────────────────────────────

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function isProbability(value: unknown): value is number {
  return typeof value === "number" && Number.isFinite(value) && value >= 0 && value <= 1;
}

/**
 * Throws a descriptive Error naming the offending question id on ANY violation.
 * Returns the answers typed, so a caller that got a value can act on it.
 */
export function validateJevAnswers(questions: JevQuestions, raw: unknown): JevAnswers {
  if (!isRecord(raw)) {
    throw new Error(`jev: answers payload is not an object (got ${typeof raw})`);
  }

  const out: Record<string, JevAnswer> = {};

  for (const [id, question] of Object.entries(questions)) {
    const answer = raw[id];
    if (!isRecord(answer)) {
      throw new Error(`jev: answer "${id}" is missing or not an object`);
    }

    if (question.type === "noul") {
      if (!isProbability(answer.noul)) {
        throw new Error(`jev: answer "${id}" noul is not a probability in 0..1 (got ${JSON.stringify(answer.noul)})`);
      }
      out[id] = { type: "noul", noul: answer.noul };
      continue;
    }

    const options = Object.keys(question.criteria);
    if (typeof answer.choice !== "string" || !options.includes(answer.choice)) {
      throw new Error(`jev: answer "${id}" chose ${JSON.stringify(answer.choice)}, which was not offered`);
    }

    const probabilities = answer.probabilities;
    if (!isRecord(probabilities)) {
      throw new Error(`jev: answer "${id}" has no probability distribution`);
    }
    const keys = Object.keys(probabilities);
    if (keys.length !== options.length || !keys.every((key) => options.includes(key))) {
      throw new Error(
        `jev: answer "${id}" probability keys [${keys.join(", ")}] differ from the offered options [${options.join(", ")}]`,
      );
    }

    let sum = 0;
    for (const key of keys) {
      const p = probabilities[key];
      if (!isProbability(p)) {
        throw new Error(`jev: answer "${id}" probability for "${key}" is not in 0..1 (got ${JSON.stringify(p)})`);
      }
      sum += p;
    }
    if (Math.abs(sum - 1) > SUM_TOLERANCE) {
      throw new Error(`jev: answer "${id}" probabilities sum to ${sum}, not 1`);
    }

    // 🔴 Rule 1. A choice that is not its own argmax is a broken answer, not a
    // close call — the contact-check run hit exactly this once in 300.
    const chosen = probabilities[answer.choice] as number;
    const best = Math.max(...keys.map((key) => probabilities[key] as number));
    if (chosen < best) {
      const argmax = keys.find((key) => probabilities[key] === best);
      throw new Error(
        `jev: answer "${id}" chose "${answer.choice}" (p=${chosen}) but its own argmax is "${argmax}" (p=${best})`,
      );
    }

    const validated: JevChoiceAnswer = {
      type: "choice",
      choice: answer.choice,
      probabilities: { ...(probabilities as Record<string, number>) },
      ...(isProbability(answer.confidence) ? { confidence: answer.confidence } : {}),
    };
    out[id] = validated;
  }

  return out;
}

// ── The call ──────────────────────────────────────────────────────────────

function apiKey(): string {
  const key = process.env.TYPESAFE_API_KEY;
  if (!key) {
    throw new Error(
      "jev: TYPESAFE_API_KEY is not set — it lives in ~/.zshrc, so run through a login shell or pass --env-file=.env.local",
    );
  }
  return key;
}

function sleep(ms: number, signal?: AbortSignal): Promise<void> {
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => {
      signal?.removeEventListener("abort", onAbort);
      resolve();
    }, ms);
    const onAbort = () => {
      clearTimeout(timer);
      reject(new Error("jev: aborted while backing off"));
    };
    signal?.addEventListener("abort", onAbort, { once: true });
  });
}

/**
 * One HTTP call, every question answered in parallel by the model.
 *
 * Throws on a non-2xx with the body's first 500 characters in the message, and
 * on any validation violation. Only 429 and 5xx are retried (up to
 * `MAX_ATTEMPTS`, exponential backoff) — a 4xx that is not 429 is our bug and
 * retrying it just burns time.
 *
 * The answers come back ALREADY VALIDATED: there is no path in this module that
 * hands a caller an unchecked distribution.
 */
/** What one call cost. Output tokens are free, so only `inputTokens` reaches the money. */
export interface JevUsage {
  inputTokens: number;
  outputTokens: number;
}

/** TypeSafe list price, 17.09.2026: $0,042 per million input tokens; output tokens are free. */
export const JEV_USD_PER_INPUT_TOKEN = 0.042 / 1_000_000;

export function jevUsd(inputTokens: number): number {
  return inputTokens * JEV_USD_PER_INPUT_TOKEN;
}

export async function askJev(
  state: unknown,
  questions: JevQuestions,
  opts?: { signal?: AbortSignal; onUsage?: (usage: JevUsage) => void },
): Promise<JevAnswers> {
  const key = apiKey();
  const body = JSON.stringify({ model: MODEL, state, questions });

  let lastTransientError: Error | null = null;

  for (let attempt = 0; attempt < MAX_ATTEMPTS; attempt++) {
    if (attempt > 0) await sleep(BACKOFF_BASE_MS * 2 ** (attempt - 1), opts?.signal);

    const res = await fetch(ENDPOINT, {
      method: "POST",
      headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
      body,
      signal: opts?.signal,
    });

    if (res.ok) {
      const payload: unknown = await res.json();
      if (!isRecord(payload) || !("answers" in payload)) {
        throw new Error(`jev: response has no "answers" field: ${JSON.stringify(payload).slice(0, 500)}`);
      }
      // Reported per call, never inferred: a spend figure we computed from our own payload size
      // would drift from the bill the moment the tokeniser changes.
      if (opts?.onUsage != null && isRecord(payload.usage)) {
        const input = payload.usage.input_tokens;
        const output = payload.usage.output_tokens;
        if (typeof input === "number" && Number.isFinite(input)) {
          opts.onUsage({
            inputTokens: input,
            outputTokens: typeof output === "number" && Number.isFinite(output) ? output : 0,
          });
        }
      }
      return validateJevAnswers(questions, payload.answers);
    }

    const text = (await res.text()).slice(0, 500);
    const error = new Error(`jev: HTTP ${res.status} — ${text}`);
    if (res.status === 429 || res.status >= 500) {
      lastTransientError = error;
      continue;
    }
    throw error;
  }

  throw lastTransientError ?? new Error(`jev: gave up after ${MAX_ATTEMPTS} attempts`);
}
