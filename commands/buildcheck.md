---
description: Post-build audit, bug sweep, polish, and optimization pass (mirrors Cursor's !buildcheck)
---

Run the full post-build audit defined in `.cursor/rules/buildcheck.mdc`. Read that file first for the complete pipeline, then execute it on the latest build in this session (or on the scope `$ARGUMENTS` if provided).

Summary of the pipeline — see the rule for full detail:

1. **Scope & context** — reconstruct what was built from conversation + recent git diff
2. **Completeness check** — compare requirements to shipped code; resolve TODO/FIXME/HACK/XXX
3. **Bug sweep** — `npx tsc --noEmit` + `pnpm run build` (must exit 0, max 3 retries); check null/undefined, error boundaries, resource leaks, race conditions
4. **Performance & optimization** — re-renders, duplicate fetches, bundle size, server/client boundary, granular Suspense
5. **UX polish** — loading skeletons, error fallbacks, empty/edge states
6. **Code quality** — remove dead code, console.log, `any`, `@ts-ignore`, silent catches; Zod on API endpoints
7. **Final verification** — typecheck + build must pass, report what was fixed

Apply the rules from `.cursor/rules/performance.mdc` as the quality bar. Do not ask clarifying questions — make reasonable decisions and note them.
