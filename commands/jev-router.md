---
description: Grade a task brief with Jev and print the best Claude AND Codex worker cell by measured price/performance (cost per solve)
---
Run, from any folder, with the whole of `$ARGUMENTS` as the brief:

    zsh -lc 'cd /Users/martinhatlas/Projects/m-stack/tools/jev-router && pnpm -s jev:route -- "<brief>"'

(`zsh -lc` because TYPESAFE_API_KEY lives in ~/.zshrc.) Print its output verbatim to the user. Then:
- gate `act` → use the printed cells as the worker grade line, fill `<name>` and dispatch per the pool in use (Claude by default, Codex only when the user asked for Codex — never both in one run).
- gate `confirm` → print the line, say in one sentence which of the two neighbouring tiers you would pick and why, and proceed on your pick.
- gate `unsure` or exit 1 → Jev could not grade it; grade it yourself per the routing table and say so.
Jev's answer is a witness, not the judge — the boss owns the final grade.
