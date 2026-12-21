# Worker routing by price, quality and speed — per model and per effort

**The rule:** pick the **cheapest cell whose misses you can afford**. A cell is one model at one
effort. Three numbers decide, in this order: does the score clear the task's bar · cost per solved
task (cost per task ÷ score) · minutes per task. Raw score alone never decides, and neither does the
price per token.

**The routing — two pools, never mixed in one run** (Claude re-derived 21.12.2026 for Opus 5.6 and
Sonnet 5.6, Codex 10.12.2026):

| Skill | Seat | Cell | Evidence | **$/solve** |
|---|---|---|---|---|
| **teamwork** — Claude only | boss | the session model, never switched — **run the session on Opus 5.6 · high** | intelligence 61,2 @ 2,12 $; `xhigh` adds 0,8 for +58 % cost, `max` adds 3,6 for 5,4× the cost | — |
| teamwork | read-only lookup or sweep — the boss sees at a glance if the answer is wrong | **Sonnet 5.6 · low** | code 45,1 @ 0,56 $ · 13 min | **1,25 $** |
| teamwork | mechanical edit — every change spelled out, a gate catches a miss | **Sonnet 5.6 · medium** | code 49,8 @ 0,74 $ · 15 min | **1,48 $** |
| teamwork | standard coder (plan says what and where; worker writes tests + error paths) · code facts that the design rests on | **Opus 5.6 · low** | code 58,5 @ 1,32 $ · 13 min · best SWE-Atlas cell of the pool (59,9) | **2,26 $** |
| teamwork | judgement, review, a build that leaves a decision open, **every terminal-heavy task** | **Opus 5.6 · high** | code 59,0 @ 1,89 $ · 18 min · intelligence 61,2 · TB4 64,6 | **3,21 $** |
| teamwork | hardest: a change where a silent mistake is very expensive, or a task that already missed twice | **Opus 5.6 · xhigh** | code 59,4 @ 3,24 $ · 24 min · intelligence 62,0 · TB4 66,7 | **5,45 $** |
| **teamwork-codex** — Codex workers (re-derived 10.12.2026 from Slopalytics, Board 7) | boss | the session model — **boss only, never a worker** | — | — |
| teamwork-codex | plan partner · attack on a design, migration or security claim · hardest · last escalation | **GPT-6.2 Astra · xhigh** | code 55,0 @ 3,40 $ (best OpenAI cell) · intelligence 61,6 @ 2,52 $ · 444 s | **6,18 $** |
| teamwork-codex | judgement worker: review, research where the finding is a judgement, hard build, terminal work that leaves a decision open, first escalation | **GPT-6.2 Sol · max** | code 50,7 @ 1,30 $ · intelligence 57,3 @ 1,01 $ · 512 s | **2,56 $** |
| teamwork-codex | coder to a frozen plan (tests, error paths) **and** terminal work with a written plan | **GPT-6.2 Sol · medium** | code 47,3 @ 0,55 $ · intelligence 52,7 @ 0,41 $ · 195 s | **1,15 $** |
| teamwork-codex | mechanical: line-by-line spec, codemod, rename, read-only sweep, inventory, micro-lookup — a gate catches a miss | **GPT-6.1 Terra · medium** | code 33,7 @ 0,27 $ · intelligence 38,2 @ 0,17 $ · 175 s | **0,79 $** |

Claude: score, cost and `$/solve` = Slopalytics "Code only" of 21.12.2026 · minutes and TB4 =
Artificial Analysis Coding Agent Index v2.1, run inside Claude Code (Board 8). Codex: Slopalytics of
10.12.2026 (Board 7). Slopalytics changed the weights of "Code only" between the two dates, so
compare cells inside one pool only.

- `teamwork` never dispatches a Codex model; `teamwork-codex` never dispatches a Claude model. The
  only crossover is `teamwork-codex`'s fallback, which turns the run *into* a `teamwork` run when the
  Codex window is spent.
- **Claude dispatch.** `Agent({model: "sonnet" | "opus", effort: "low" | "medium" | "high" |
  "xhigh"})`. Verified 21.12.2026 in the subagent transcripts: the aliases resolve to
  `claude-sonnet-5-6` and `claude-opus-5-6`, and `perTurnEffort` is the effort that was passed.
  Inside a Workflow script the same cell is `agent({model, effort})`. 🔴 Never call the Agent tool
  without `effort` for a worker — it then inherits the session's effort, so an `xhigh` session pays
  `xhigh` for a rename.
- **Codex dispatch.** In `codex-worker.sh` (since 10.12.2026) `--model sol` = `gpt-6.2-sol`,
  `--model astra` = `gpt-6.2-astra`, `--model terra` = `gpt-6.1-terra`; `--model luna` is refused
  (retired). All three answered in T3's Codex catalog on 10.12.2026 with every effort low…ultra;
  Codex CLI 0.175.0 on this Mac. `codex --version` before the first dispatch of a run (≥ 0.163.0).

🟠 **Every subagent has a start price.** It opens with a ~62k-token prompt (measured 21.12.2026,
first request of a no-tool subagent; 85k in the ares repo on 20.10.2026): about 0,31 $ on Opus and
0,16 $ on Sonnet at the usual 1,25× cache-write price. A lookup of a few reads is cheaper and faster
when the boss does it.

## What changed on 21.12.2026 (Claude pool only), and why

Owner ask (21.12.2026): boss = Opus 5.6, workers = Opus 5.6 and Sonnet 5.6 at different efforts,
chosen by price, efficiency and speed from Slopalytics. Both models came out the same day.

| Seat | Was | Now | Why (Slopalytics code-only) |
|---|---|---|---|
| Boss | Opus 5.5 | **Opus 5.6**, session at `high` | intelligence 61,2 @ 2,12 $ against Opus 5.5 `max` 55,1 @ 12,22 $ |
| Micro-lookup, read-only sweep | Haiku 5.5 xhigh · Sonnet 5.5 high | **Sonnet 5.6 low** | Haiku 5.5 xhigh: 29,5 @ 1,48 $ — worse and 2,6× dearer. Haiku leaves the pool, and its 100k-token price step with it |
| Mechanical edit | Sonnet 5.5 high (32,9 @ 1,33 $) | **Sonnet 5.6 medium** | +16,9 points at 55 % of the cost |
| Standard coder | Opus 5.5 medium (41,1 @ 2,83 $) | **Opus 5.6 low** | +17,4 points at 47 % of the cost, and 13 against 17 minutes a task (AA) |
| Judgement · terminal | Opus 5.5 high (44,0 @ 3,83 $) | **Opus 5.6 high** | +15,0 points at 49 % of the cost |
| Hardest | Opus 5.5 xhigh (50,4 @ 7,64 $) | **Opus 5.6 xhigh** | +9,0 points at 42 % of the cost |
| Rule "`low` is a cliff" | true for the 5.5 models | **retired for Opus 5.6** | Opus 5.6 low keeps 98 % of its best code score at 11 % of the cost (Opus 5.5 low kept 42 %) |

The 5.5 boards (20.10.2026) decide nothing any more and left this file; git has them at `197fd4f8de`.

## Board 8 — Opus 5.6 and Sonnet 5.6, every effort (read 21.12.2026)

Four readings: Slopalytics code-only (Terminal-Bench 4.1 40 % + FrontierCode 2.0 60 %) · Artificial
Analysis intelligence, as Slopalytics shows it · Artificial Analysis Coding Agent Index v2.1
(FrontierCode 2.0 + SWE-Atlas QnA + Terminal-Bench 4, run **inside Claude Code**, with wall time) ·
CursorBench 4.1. The number after `@` is $ per task.

| Cell | Code | $/solve | Intelligence | AA in Claude Code | min/task | min/solve | TB4 | SWE-Atlas | CursorBench | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| **Sonnet 5.6 low** | 45,1 @ 0,56 | **1,25** | 45,9 @ 0,55 | 48,5 @ 0,51 | **12,9** | 26,6 | 54,0 | 48,4 | 48,5 @ 0,72 | 🟢 **read-only** — cheapest; Anthropic: at `low` it "checks its work less" |
| **Sonnet 5.6 medium** | 49,8 @ 0,74 | 1,48 | 49,1 @ 0,73 | 50,2 @ 0,66 | 15,4 | 30,7 | 56,6 | 51,3 | 51,1 @ 0,92 | 🟢 **mechanical** |
| Sonnet 5.6 high | 54,3 @ 1,34 | 2,47 | 54,2 @ 1,40 | 53,6 @ 1,00 | 17,6 | 32,9 | 58,1 | 51,6 | 53,7 @ 1,57 | 🔴 not routed — Opus low scores 4–5 points more in 24 % less time, at the same price on Slopalytics (+45 % CursorBench, +56 % AA) |
| Sonnet 5.6 xhigh | 55,3 @ 2,35 | 4,25 | 57,4 @ 2,80 | 57,2 @ 1,68 | 24,1 | 42,2 | 64,6 | 55,6 | 57,0 @ 2,57 | 🔴 dearer and lower than Opus low on all four, and 80 % slower |
| Sonnet 5.6 max | 54,4 @ 5,86 | 10,79 | 59,1 @ 7,82 | 57,3 @ 3,93 | 42,1 | 73,5 | 67,7 | 54,3 | 58,9 @ 6,24 | 🔴 never |
| **Opus 5.6 low** | 58,5 @ 1,32 | **2,26** | 58,7 @ 1,42 | 57,5 @ 1,56 | 13,4 | **23,3** | 58,6 | **59,9** | 58,9 @ 2,27 | 🟢 **standard coder + code facts** — the knee of every curve, and the fastest cell per solved task |
| Opus 5.6 medium | 58,2 @ 1,42 | 2,44 | 58,9 @ 1,58 | 57,6 @ 1,64 | 14,9 | 25,9 | 62,6 | 57,3 | 58,6 @ 2,56 | 🔴 not routed — the same score as low (−0,3 · +0,2 · +0,1 · −0,3) for 5–13 % more |
| **Opus 5.6 high** | 59,0 @ 1,89 | 3,21 | 61,2 @ 2,12 | 58,7 @ 2,06 | 18,2 | 31,0 | 64,6 | 57,8 | 61,0 @ 3,25 | 🟢 **judgement + terminal** — +2,5 intelligence and +6,0 TB4 over low |
| **Opus 5.6 xhigh** | 59,4 @ 3,24 | 5,45 | 62,0 @ 3,35 | 59,7 @ 3,11 | 24,3 | 40,6 | 66,7 | 58,1 | 60,9 @ 4,62 | 🟢 **hardest only** — +0,4 code, +0,8 intelligence, +2,1 TB4 over high |
| Opus 5.6 max | 59,8 @ 12,18 | 20,36 | 64,8 @ 11,37 | 59,8 @ 10,92 | 65,2 | 109,1 | **68,7** | 57,5 | 63,9 @ 15,62 | 🔴 never a worker — 3,4–3,8× the cost of xhigh, 65 min a task |
| Haiku 5.5 xhigh | 29,5 @ 1,48 | 5,01 | 31,2 @ 1,33 | — | — | — | — | — | 45,2 @ 0,56 | 🔴 out of the pool |
| Fable 5.2 low | 44,9 @ 3,01 | 6,70 | 50,6 @ 3,74 | 48,0 @ 2,49 | 13,4 | 27,8 | 53,0 | 59,9 | — | 🔴 never |
| Fable 5.2 xhigh | 53,2 @ 21,17 | 39,80 | 59,0 @ 18,26 | 58,5 @ 15,47 | 53,3 | 91,1 | 64,1 | 62,1 | 58,8 @ 17,84 | 🔴 never — 8–16× the cost of Opus 5.6 low for about the same score |

**What must one miss cost before the dearer cell pays?** Expected cost = cost ÷ p + (1 − p) ÷ p × cost
of one miss, with the score as p. Range over the four readings:

| Step up | Pays when one miss costs more than | So take the dearer cell when |
|---|---|---|
| Sonnet low → Sonnet medium | 1–3,5 $ | files change |
| Sonnet medium → Opus low | 2,6–7,9 $ | the worker writes tests or error paths, or finds facts that the design rests on |
| Opus low → Opus high | 15–61 $ | no gate catches the miss: a judgement, a review, an open decision, a live box |
| Opus high → Opus xhigh | 58–190 $ (CursorBench: never) | production data, money, a legal position, two misses already |
| Opus xhigh → Opus max | 172 $ and up | never |

Limits of this board:

- 🟠 **Day-one data.** Slopalytics has no speed and no time for the 5.6 models yet, so the minutes come
  from Artificial Analysis. Re-read when it fills in.
- 🟠 A TB4 cell is 198 attempts. 58,6 / 62,6 / 64,6 / 66,7 rises steadily, but one step is inside the
  noise, so the terminal rule rests on the full step from low to high.
- 🔵 On SWE-Atlas (questions about a codebase) more effort does not help Opus: low 59,9, high 57,8. That
  is why code facts go to `low`.
- 🔵 Artificial Analysis saw 6–11 % of the Opus 5.6 tasks on SWE-Atlas and TB4 stopped by a safety
  filter. If a security or cryptography brief comes back refused or oddly weak, do it on the boss.
- 🔵 Anthropic's advice is to start at `medium` and to use `low` where quality holds. It holds on all four
  readings. The ledger moves it if our own code says otherwise.

## What changed on 10.12.2026 (Codex pool only), and why

Owner ask (10.12.2026): "price to performance maximization", analyse the code-only and the
intelligence scores of Slopalytics, pick models and efforts. Data: Board 7.

| Seat | Was | Now | Why |
|---|---|---|---|
| Codex mechanical + micro-lookup | Luna 6 max (code 20,2 @ 0,20 $, 728 s) | **GPT-6.1 Terra medium** | code 33,7 @ 0,27 $, 175 s: +67 % score for +33 % cost, 4× faster. Terra low (20,8 @ 0,11 $) already beats Luna max on both indices, so Luna is dominated everywhere — retired (owner also said "not Luna", 26.11.2026) |
| Codex coder to a plan + terminal with a plan | Luna 6 max / GPT-6.1 Sol medium | **GPT-6.2 Sol medium** | the knee of both curves: +8,0 code points over the cheaper hull cell for +0,14 $ (59 pts/$). Sol high and xhigh add only 0,3–0,8 code points for +29–56 % cost |
| Codex judgement / hard build / first escalation | Astra 6 medium (4,23 $) | **GPT-6.2 Sol max** | on both hulls. Equals GPT-6.2 Astra medium (code 50,7 vs 51,4 · intelligence 57,3 vs 57,0) at 70 % / 63 % of its cost. 🟠 The one routed `max` cell: the "never max" rule came from Claude cells whose max is below xhigh; Sol 6.2 max is above xhigh on both indices (+2,6 / +1,6). Slow: 512 s a task |
| Codex plan partner + hardest + last escalation | Astra 6 medium / xhigh | **GPT-6.2 Astra xhigh** | best OpenAI code score (55,0) and 61,6 intelligence. Astra medium and high sit below the value line (Sol max beats medium; high gives less than xhigh per $). Astra max: +0,5 intelligence for +59 % cost and a lower code score (52,9) — never |
| Codex ladder | Luna → Sol 6.1 medium → Astra medium → Astra xhigh | **Terra 6.1 medium → Sol 6.2 medium → Sol 6.2 max → Astra 6.2 xhigh** | each step is a hull cell; nothing above Astra xhigh is worth its price (the boss or a Claude cell takes over) |
| Never routed | — | Luna 6 (any), GPT-6 Sol, GPT-6.1 Sol, GPT-6 Astra, GPT-5.6 *, any `ultra` | dominated or deprecated on Slopalytics; `ultra` is not measured |

## Board 7 — Slopalytics (slopalytics.com, data in its bundle; read 10.12.2026) — decides the Codex pool

Slopalytics shows Artificial Analysis numbers per model **and per effort**: the AA Intelligence
Index, and a "Code only" score = Terminal-Bench 4.0 + FrontierCode 2.0, equal weight. Each has its
own cost per task (USD, API prices). HULL = on the convex value line (no cell is both cheaper and
better, and no mix of two cells beats it). pts/$ = the extra score per extra dollar over the cell
above.

**Code only (TB4 + FrontierCode 2.0)**

| Cell | Score | $/task | $/solve | Step from the cell above | Verdict |
|---|---|---|---|---|---|
| GPT-6.1 Terra low | 20,8 | 0,107 | 0,51 | — | 🔴 `low` = cliff (intelligence 29,4) |
| GPT-6 Luna max | 20,2 | 0,200 | 0,99 | — | 🔴 dominated by Terra low; 728 s a task |
| **GPT-6.1 Terra medium** | 33,7 | 0,265 | 0,79 | +12,9 for +0,16 $ (82 pts/$) | 🟢 HULL · **mechanical** |
| GPT-6.2 Sol low | 34,0 | 0,274 | 0,81 | +0,3 for +0,01 $ | ⚪ off the code hull; `low` |
| GPT-6.1 Terra high | 39,2 | 0,410 | 1,05 | +5,2 for +0,14 $ | ⚪ below the line to Sol medium |
| **GPT-6.2 Sol medium** | 47,3 | 0,546 | 1,15 | +8,0 for +0,14 $ (59 pts/$) | 🟢 HULL · **coder + terminal** — the knee |
| GPT-6.2 Sol high | 47,6 | 0,703 | 1,48 | +0,3 for +0,16 $ (1,9 pts/$) | 🔴 waste |
| GPT-6.2 Sol xhigh | 48,1 | 0,854 | 1,78 | +0,5 for +0,15 $ (3,3 pts/$) | 🔴 waste |
| **GPT-6.2 Sol max** | 50,7 | 1,296 | 2,56 | +2,6 for +0,44 $ (5,9 pts/$) | 🟢 HULL · **judgement / hard** |
| GPT-6.2 Astra medium | 51,4 | 1,849 | 3,60 | +0,7 for +0,55 $ (1,3 pts/$) | ⚪ below the line |
| GPT-6.2 Astra high | 52,3 | 2,847 | 5,44 | +0,9 for +1,00 $ (1,0 pts/$) | ⚪ below the line |
| **GPT-6.2 Astra xhigh** | 55,0 | 3,401 | 6,18 | +2,7 for +0,55 $ (4,9 pts/$) | 🟢 HULL · **plan partner / hardest** |
| GPT-6.2 Astra max | 52,9 | 5,383 | 10,18 | below xhigh | 🔴 never |

**Intelligence (AA Intelligence Index)**

| Cell | Score | $/task | Step from the cell above | Verdict |
|---|---|---|---|---|
| GPT-6.1 Terra medium | 38,2 | 0,169 | — | ⚪ off the intelligence hull (Sol low 40,6 @ 0,184 $) — fine for mechanical work, where code decides |
| **GPT-6.2 Sol medium** | 52,7 | 0,406 | +12,1 over Terra medium for +0,24 $ | 🟢 HULL |
| GPT-6.2 Sol high | 54,9 | 0,564 | +2,2 for +0,16 $ (14 pts/$) | 🟡 HULL, but its code score does not move (47,6) |
| GPT-6.2 Sol xhigh | 55,7 | 0,648 | +0,8 for +0,08 $ (10 pts/$) | 🟡 HULL, same code problem |
| **GPT-6.2 Sol max** | 57,3 | 1,014 | +1,6 for +0,37 $ (4,2 pts/$) | 🟢 HULL — equals Astra medium (57,0 @ 1,618 $) |
| GPT-6.2 Astra high | 60,1 | 2,074 | +2,8 for +1,06 $ (2,7 pts/$) | ⚪ just below the line to xhigh |
| **GPT-6.2 Astra xhigh** | 61,6 | 2,521 | +1,5 for +0,45 $ (3,3 pts/$) | 🟢 HULL |
| GPT-6.2 Astra max | 62,1 | 3,998 | +0,5 for +1,48 $ (0,4 pts/$) | 🔴 never |

Why one pick per seat, both indices read together:
- **Sol medium is the knee of both curves.** Below it the score falls 13+ points (Sol low, Terra
  high); above it Sol high and xhigh buy intelligence but almost no code score.
- **Sol max is the only Sol step above medium worth paying for**: it is on both hulls and matches
  Astra medium at 63–70 % of the price. It is slow (512 s a task, 46k tokens), so it is a judgement
  seat, not the default coder.
- **Astra pays only at xhigh**: the best code score of any OpenAI cell, +4,3 code and +4,3
  intelligence over Sol max for 2,6× the price — worth it once per run (the plan partner) or where a
  wrong answer is expensive.
- **Speed** (output tokens/s): Sol 6.2 70–79, Terra 6.1 62–68, Astra 6.2 ~50. Time per task: Terra
  medium 175 s, Sol medium 195 s, Sol max 512 s, Astra xhigh 444 s.
- **Real use in T3 Code** (Slopalytics `t3-usage.json`, 10.11.–09.12.2026, Codex harness): failed
  turns 1,8–2,6 % for every GPT-6.x model — the failure rate does not separate the models, so it
  does not move a pick.
- Caveat: the costs are API prices. On a ChatGPT login the cost is window budget, which follows the
  same token counts, so the ranking holds.

🔵 **Re-read 21.12.2026:** the order of the four Codex cells is unchanged (Terra medium 33,4 · Sol
medium 46,3 · Sol max 50,7 · Astra 6.2 xhigh 55,8). GPT-6.2 Astra is now marked deprecated and
GPT-6.3 Astra is out (medium 51,1 @ 1,21 $ · high 52,6 @ 2,49 $ · xhigh 53,5 @ 3,49 $ · max 55,5 @
6,79 $). The Codex pool was not re-derived on this date.

## How the boss picks a cell

Grade every worker on its own line before dispatch — `<name>: <shape> — <why> → <model> @ <effort>`.
Answer these in order; the first "yes" decides.

1. **Does the worker change something where a silent mistake is very expensive** (production data,
   money, a legal position, irreversible), **or did the task already miss twice?** → **Opus 5.6 xhigh** · GPT-6.2 Astra xhigh.
2. **Does it drive a terminal** (box operations, build or infra debugging, pipeline runs, long shell
   sessions)? A worker that only runs the gates of its own edit does not count. → **Opus 5.6 high** ·
   **GPT-6.2 Sol medium**, or **GPT-6.2 Sol max** when the work also leaves a decision open. Never
   Sonnet or Terra.
3. **Must the worker decide something the plan leaves open** — or is the finding itself a judgement
   (review, an attack on a design, a recommendation)? → **Opus 5.6 high** · GPT-6.2 Sol max (the plan
   partner and an attack on a migration or security claim: GPT-6.2 Astra xhigh).
4. **Does it build to a plan that says what and where**, with tests and error paths to write — or
   collect facts from the code that the design will rest on? → **Opus 5.6 low** · GPT-6.2 Sol medium.
5. **Is every edit spelled out line by line**, with a gate that catches a miss? → **Sonnet 5.6
   medium** · GPT-6.1 Terra medium.
6. **Is it read-only and easy to check** (locate, list, count, grep-and-tabulate)? A few reads: the
   boss does it. More: → **Sonnet 5.6 low** · GPT-6.1 Terra medium.

🔴 **Never start below the task's step "to try".** A Hard task on a cheap cell costs a revise round,
which costs more than the right cell first.

## Escalation

**Escalate on evidence, not in advance.** Each step re-runs once, with the failure in the brief.

- Claude: Sonnet 5.6 low → Sonnet 5.6 medium → Opus 5.6 low → Opus 5.6 high → Opus 5.6 xhigh.
- Codex: GPT-6.1 Terra medium → GPT-6.2 Sol medium → GPT-6.2 Sol max → GPT-6.2 Astra xhigh. Nothing
  above Astra xhigh: a miss there goes to the boss or a Claude cell.
- A task that already missed on its judgement cell goes straight to the last step. A miss on the last
  Claude step goes to the boss.

## Adjusting from our own results — the ledger

The boards price a first attempt. Only our own runs price a miss here. So the boss keeps
`~/.claude/teamwork-ledger.md`: **one row per worker, written at Verify** —
`date · repo · shape · cell · verdict (pass / revise / escalated) · one-line reason with the run time`.

- **Read it at intake.** It is the only evidence about how a cell does on *this* code.
- **Count only rows of the same model version.** A 5.5 row says nothing about a 5.6 cell: every streak
  and every earned trial from before 21.12.2026 is void.
- **Move a shape one step up** when its cell has 2 or more revise rows among its last 5 rows for that
  shape. Say so on the grade line ("ledger: 2 of 5 revised").
- **Try one step cheaper once** after 5 first-pass rows in a row on a shape where a gate catches a
  miss. A miss on the trial moves it straight back.
- **Re-derive this file** when a board adds a new model or a new effort; the ledger never replaces a
  board, it only moves a shape by one step.

## Sources

- Slopalytics (Artificial Analysis numbers per model and effort): https://slopalytics.com/?linear=cost-intelligence — model records in `/assets/index-BR13tzhG.js` (read 21.12.2026); the rows of Board 7 from `/assets/index-CayPLvn_.js` (read 10.12.2026); real T3 usage in `/data/t3-usage.json` (no 5.6 rows yet)
- AA Coding Agent Index v2.1: https://artificialanalysis.ai/agents/coding-agents — rows in the page's embedded data, `agentWallTimeSec` = time per task (read 21.12.2026)
- CursorBench 4.1: https://cursor.com/cursorbench (read 21.12.2026)
- Anthropic: https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6 · https://platform.claude.com/docs/en/build-with-claude/effort · https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6 · https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-6 (read 21.12.2026)
- Prices per million tokens (in / out): Opus 5.6 4 $ / 20 $ · Sonnet 5.6 2 $ / 10 $ · GPT-6.2 Sol 2 $ / 10 $ · GPT-6.2 Astra 8 $ / 40 $ · GPT-6.1 Terra 1 $ / 5 $

Update this file first, then `~/Projects/m-stack/tools/jev-router/cells.ts`, then the three teamwork skills and
`~/.claude/CLAUDE.md`. Re-check when Slopalytics publishes speed for the 5.6 models.
