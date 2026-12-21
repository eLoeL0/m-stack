# eFaktura system map for ticket work

Paths verified against `main` on 25.09.2026. Re-check a path before you cite it — the repo moves fast.
Bilingual visual version (junior-friendly): https://claude.ai/artifact/6HoPDvCZhj3dwZND1H9bLh

## 1 · Ticket door → where to look first

| Ticket sounds like | Path through the system | Start reading |
|---|---|---|
| Invoice looks wrong (number, due date, logo, PDF) | FA → invoices API → PDF engine → DB | `apps/fa/src/app/[orgSlug]/…`, `apps/api/src/routes/v1/invoices/`, `packages/pdf-engine` |
| Peppol will not send / "not in Peppol" | FA → Peppol routes → `jobs/peppol-send.ts` → Peppol network | `apps/api/src/routes/v1/peppol*.ts`, `apps/api/src/services/peppol` — load `efaktura-peppol` |
| Invoice did not arrive / received docs wrong | Peppol network → received docs → eDoklad / FA | `apps/api/src/routes/v1/peppol.ts` (received), `routes/v1/documents.ts`, `apps/edoklad` |
| Import from another program | FA → `services/invoice-import` → `packages/einvoice-validation` → DB | `apps/api/src/services/invoice-import`, `routes/v1/accounting-export.ts` |
| Sign-up, IČO, login e-mail | web → `apps/moja` (sign-in lives here) → `middleware/auth.ts` → company registers | `apps/moja`, `apps/api/src/middleware/auth.ts`, `routes/v1/agent/company-lookup` |
| Bank payments do not match | banks → `jobs/bank-sync.ts` → `routes/v1/bank` → invoices | `apps/api/src/routes/v1/bank`, `apps/api/src/jobs/bank-sync.ts` |
| Konektor / accounting program (Pohoda, Omega, Money S3, MRP) | `apps/connector` → API → accounting program | `apps/connector`, `packages/accounting-export`, `docs/money-s3`, `docs/omega`, `docs/pohoda`, `docs/mrp` |
| Plans, prices, limits, "upgrade" walls | `middleware/plan-enforcement.ts` → `routes/v1/billing.ts` → `packages/billing` → Stripe | load `efaktura-billing`; prices only from `pnpm tsx scripts/sales-quote.ts` |
| Page will not load | customer network ⟷ our servers | KB card `customer/network-unreachable-triage` (usually not a code ticket) |
| API partner problem | `apps/developers` → `middleware/api-key-auth.ts` → API | `apps/api/src/routes/v1`, `apps/api/src/routes/sapi`, `packages/api-sdk` |
| Wrong company got the document / data of another firm | RLS + routing | load `efaktura-tenancy-rls` — danger zone |

Other apps: `apps/sklad` (warehouse), `apps/autopark`, `apps/eucto`, `apps/mobile*`, owner portal `apps/web/src/app/(owner)`.
Background jobs: `apps/api/src/jobs/` (recurring invoices, reminders, exports, SFTP ingest). OCR: `apps/api/src/services/ocr`.

## 2 · Twin surfaces — the width sweep checklist

A bug found in one place usually lives in its twins. Check every row that applies:

| Axis | Twins to check |
|---|---|
| App | FA ⟷ eDoklad ⟷ sklad ⟷ moja ⟷ mobile (they copy components; `fix(fa,edoklad)` commits are common) |
| Direction | issued ⟷ received documents; invoice ⟷ credit note ⟷ proforma ⟷ advance invoice |
| View | list ⟷ detail ⟷ stat cards / dashboard ⟷ filters ⟷ search |
| Output | screen ⟷ PDF ⟷ e-mail ⟷ UBL/Peppol XML ⟷ CSV/Excel export ⟷ accounting export |
| Entry point | UI ⟷ public REST API `routes/v1` ⟷ agent/MCP `routes/v1/agent`, `routes/mcp` ⟷ SAPI `routes/sapi` ⟷ import ⟷ background job |
| Shared code | the same helper in `packages/utils`, `packages/types`, `packages/ui` — fix it there once instead of in each app |
| Locale | SK ⟷ CZ ⟷ EN strings; `1 234,56 €` money format via `formatMoney` |
| Layout | phone (<768) ⟷ desktop; light ⟷ dark |
| Data age | new records ⟷ records already stored with the wrong value (needs a backfill?) |

## 3 · Finding connections (blast radius)

Every path absolute — `/abs/repo` below means the output of `git rev-parse --show-toplevel` in your lane.

```bash
# Who uses this symbol / file?
grep -rn "symbolName" /abs/repo/apps /abs/repo/packages --include='*.ts' --include='*.tsx'
# Which packages depend on a package you are changing (the "..." prefix = dependents)
pnpm exec turbo ls --filter='...@efaktura/ui'
# Which packages your diff touches (vs origin/main)
TURBO_SCM_BASE=origin/main pnpm exec turbo ls --affected
# Why is the code like this? (intent, earlier fixes, reverted attempts)
git -C /abs/repo log -S "exact code fragment" --oneline
git -C /abs/repo log --oneline -- path/to/file | head -20
```

The LSP tool (`findReferences`) is sharper than grep for TypeScript symbols — use it when a name is common.

Consumers that are easy to forget:

- **API partners and the public REST API** — changing a response shape breaks integrations we cannot see.
- **Mobile apps** — they ship on the store's clock; an API change reaches old app builds.
- **Konektor and accounting exports** — bookkeepers' programs read our numbers.
- **Emitted artifacts** — PDF, e-mail, UBL. Once sent, they cannot be recalled.
- **Background jobs and crons** — run without a user watching.
- **Stored data** — a fix for new records leaves old records wrong.

## 4 · Where the intended behaviour is written down

In this order:

1. Tests next to the code (`*.test.ts`) — they state what someone decided.
2. Code comments and `git log -S` on the exact lines — a "bug" is sometimes a deliberate choice.
3. Specs: `docs/superpowers/specs/`, `docs/` topic folders.
4. Support KB cards: `apps/api/src/services/support/knowledge/INDEX.md` → `cards/*` (verified facts customers were told).
5. Known-issues ledger: `docs/quality/product-experience-known-issues.md` — the ticket may already be recorded; resolving it means removing the row.
6. Slovak law / accounting rules — only from a source you can cite. Never invent a legal rule.

When sources disagree (a comment says "abs on purpose", the client says "wrong"), the intended behaviour is a 🟣 decision for the user, not yours.

## 5 · Danger zones — say so in the PAB and ask before changing

Money and prices · tenant walls (RLS, org scoping) · database migrations · the live database (read-only, `SET LOCAL` only) · real Peppol sending · deleting things and backups · the public API contract · auth and sessions.

## 6 · Sibling skills

| Need | Skill |
|---|---|
| Run FA/API locally, seed a user, ports 3071/3001/3076 | `efaktura-local-verify` |
| Migrations, `check:db` | `efaktura-migrations` |
| Billing, Stripe, plans | `efaktura-billing` |
| Peppol | `efaktura-peppol` |
| Tenant scoping | `efaktura-tenancy-rls` |
| Deploy topology, Vercel/Railway | `efaktura-deploy` |
| Product facts, ticket DB access | `efaktura-helpdesk` |
| Sales/pricing question instead of a bug | `sales-reply` |
| Screenshot review (only on `/uicheck`) | `efaktura-ui-review` |
