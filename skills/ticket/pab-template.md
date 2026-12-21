# PAB: the short brief before "go"

The user reads this, then says **go**. **About 15 lines. Simple words. TL;DR first.**
The deep work (width sweep, connections, sources) still happens. Here you show only what it found.
The user replies **details** to see the full lists.

Evidence labels on the Cause line:
- **Reproduced**: seen failing (test, local run, screenshot, query).
- **Read in code**: seen at `file:line`, not run.
- **Assumed**: neither. An assumed cause never goes into the plan.

---

```markdown
## 🎫 #<n>: <what is broken, ≤8 words>

**Hard?** 🟢 No · <why, ≤8 words>   **Risky?** 🟡 A bit · <why, ≤8 words>

**TL;DR:** <≤25 words: what is wrong + what we do>. 🛠 <N> code change · 💬 <M> answer only.

**Thread so far** (only when the thread went back and forth)
👤 12.10 Client: PDF says 14 days to pay
💬 13.10 Roman: asked for a screenshot
👤 15.10 Client: sent it, still wrong

| # | They ask | Solution | Type | How we know |
|---|---|---|---|---|
| A1 | PDF says 14 days, settings say 30 | We fix the PDF to use your setting | 🛠 Code change | we saw it break · 📸 1 |
| A2 | Fix the 3 invoices already sent | Send them again after the fix | 💬 Answer only | we read how it works |

**Past tickets:** #705 (25.09, Martin): same empty window, fixed then · still true ✓ | none found (words: <stems>)
**Cause:** <1–2 lines, `file:line` + evidence label. Deliberate? Quote the comment or commit.>
**Fix:**
- <file> — <change>
- Test: <test file> — <client's case, red today, green after>
- Same fault also in: <places, each "in fix" or "not, why"> | none (checked: <axes>)
**Risk:** <Low | Medium | High> — <one line + the one thing most likely to break>
**On screen** (inline, every box labelled; see SKILL.md „Show it" and step 8 „Proposal shots"):
![A1 today: <what is wrong>](/Users/martinhatlas/Projects/eFaktura/.claude/ticket-shots/<n>/A1-before-<what>.png)
![A1 proposed: <what changes>](/Users/martinhatlas/Projects/eFaktura/.claude/ticket-shots/<n>/A1-proposal-<what>.png)
All shots: 🖼 [index.html](file:///Users/martinhatlas/Projects/eFaktura/.claude/ticket-shots/<n>/index.html)
🧭 **Beyond the fast path:** <one line, only if you have one; never needed to close the ticket>

🟣 **YOUR CALL** <only if something is genuinely the user's: 2–3 options, one ← RECOMMENDED>
→ Reply **go** to build it, or tell me what to change.
```

## Hard? and Risky? (one dot each, always)

| | 🟢 | 🟡 | 🔴 |
|---|---|---|---|
| **Hard?** | No: answer only, or one small change with a known cause | Some: several files, or the cause took digging | Yes: cause unclear, several apps, data repair, migration |
| **Risky?** | Low: one place, every caller read, tests cover it | A bit: shared code or several callers | High: money, tenant walls, migrations, public API, login, PDF / e-mail / UBL output, a production data write, a price or legal claim in the reply |

## The Ask → solution table (every time)

- **One row per ask**, the client's and the user's. The user's own asks start with "(you)".
- **Type is one of two, never blank:** `🛠 Code change` (exactly the rows the Fix lines cover) or `💬 Answer only` (no code: a setting, works as designed, the client's side, a question, a data decision).
- **Words a 10-year-old gets.** ≤12 words per cell. No file names, no code words (API, endpoint, query, cache, deploy, migration). `file:line` lives on the Cause and Fix lines only.
- **How we know**: "we saw it break" (Reproduced), "we read how it works" (Read in code), "a past ticket + we checked it today", plus the 📸 number. Not known yet → Solution "We ask them: <question>", How we know "not sure yet".
- A 🟣 row says "Your call, see below".

## Works as designed / client's side / question

Same header, Hard/Risky, TL;DR, thread and table (every row `💬 Answer only`), then one **Why** line with its source. No Fix or Risk lines.

Bugs found on the way that are **not** the client's fault pattern never go in the PAB. They wait for the footnotes under the reply (`¹ ²`).
