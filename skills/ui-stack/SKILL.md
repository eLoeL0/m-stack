---
name: ui-stack
description: Use when building, restyling or reviewing UI in a React, Next.js or HTML project, before installing any UI package — component kit, dialog or menu primitives, command palette, toast, drawer or bottom sheet, icon set, chart, KPI card, dashboard block, glow or marquee effect, theme, or component catalog — and when choosing between shadcn/ui, Base UI, Radix, Mantine, daisyUI, Tremor, Magic UI, Sonner, Vaul, cmdk, Tabler, Recharts or Storybook.
---

# UI Stack

Pick the UI library for a need, in the stack the project already has. These libraries are per-project packages. This skill decides which one, how to add it, and where its docs are.

**Core rule: the project's existing stack wins. One component kit, one primitive library, one icon set per project.**

## 1. Detect the stack (always first)

Read `package.json`, `components.json` and the main CSS file before you install anything.

| Signal | Stack | Rule |
|---|---|---|
| `components.json` exists | shadcn/ui | Add with `npx shadcn@latest add <item>`. Load the `shadcn` skill. |
| `components.json` `style` starts with `base-`, or `@base-ui/react` in deps | shadcn on Base UI | Never add `radix-ui` or `@radix-ui/*`. Toast = shadcn `toast`, not Sonner. |
| `radix-ui` or `@radix-ui/*` in deps | shadcn or custom on Radix | Never add `@base-ui/react`. Toast = shadcn `sonner`. |
| `@mantine/core` in deps | Mantine | Use Mantine packages only. No shadcn, no daisyUI, no Tailwind kit. |
| `daisyui` in deps or `@plugin "daisyui"` in CSS | daisyUI | Use daisyUI classes. Docs: `https://daisyui.com/llms.txt`. |
| `iconLibrary` in `components.json`, or one icon package in deps | That icon set | Never add a second icon package. |
| Nothing of the above | New project | Go to step 2. |

## 2. New project: pick ONE kit

| Project shape | Kit | Start |
|---|---|---|
| React or Next.js product with its own look (default) | Tailwind v4 + shadcn/ui on Base UI | `npx shadcn@latest init` (default preset `base-nova` = Base UI) |
| Same, but the user asks for Radix | Tailwind v4 + shadcn/ui on Radix | `npx shadcn@latest init` and pick a Radix preset |
| User asks for Mantine, or a back-office app needs many ready widgets shadcn lacks (rich-text editor, date-time ranges, tree, transfer list) and a stock look is fine | Mantine | `@mantine/core @mantine/hooks` + only the extras you need: `@mantine/form`, `@mantine/dates`, `@mantine/notifications`, `@mantine/charts`, `@mantine/spotlight` |
| No React: plain HTML, server templates, email-like pages, quick static prototype | Tailwind v4 + daisyUI | `npm i -D daisyui`, `@plugin "daisyui";` in CSS |

Say which kit you picked and why in one line. Do not mix kits.

## 3. Need → pick (shadcn + Tailwind stack)

| Need | Pick | How |
|---|---|---|
| Dialog, menu, popover, select, tabs, tooltip | shadcn component (wraps the project's Base UI or Radix) | `npx shadcn@latest add dialog dropdown-menu popover` |
| ⌘K command palette | shadcn `command` (built on cmdk) inside `Dialog` | `npx shadcn@latest add command dialog` |
| Toasts, stacked | Base UI project: shadcn `toast`. Radix project: shadcn `sonner` (Sonner). Mount the toaster once in the root layout. | `npx shadcn@latest add toast` or `add sonner` |
| Mobile bottom sheet or drawer | shadcn `drawer`. Base UI project: Base UI Drawer, no Vaul. Radix project: wraps Vaul. | `npx shadcn@latest add drawer`. Vaul is unmaintained (last release 1.1.2, 12.2024): use it only through shadcn, never as a direct dependency. |
| Line icons | The project's `iconLibrary`. New project: `lucide` (shadcn default). Tabler (`@tabler/icons-react`, 6 500+ icons) only if chosen at init or the user asks. | shadcn `iconLibrary: "tabler"` maps imports to Tabler |
| Charts (line, bar, area, pie, sparkline) | Recharts through shadcn `chart`. Load the `dataviz` skill first. | `npx shadcn@latest add chart` |
| KPI cards, dashboard blocks | shadcn `card` + `chart` (+ `badge` for deltas). Tremor Raw (tremor.so, copy-paste) only as a layout reference. | Never `npm i @tremor/react`: last release 01.2025, Tailwind v3 era, overlaps shadcn chart. |
| Glow, rays, beams, marquee, shimmer, number ticker | Magic UI through the shadcn registry. Load the `magic-ui` skill. | `npx shadcn@latest add @magicui/<name>` |
| Component catalog with all states | Repo has `.storybook/`, or the user names Storybook: Storybook. Else: one dev-only `/design` route that renders each component in every state. | `npx storybook@latest init` |
| Styling | Tailwind v4: CSS-first `@theme` tokens, no `tailwind.config.js` in new projects | Use semantic tokens (`bg-background`), not raw colors |
| OTP input, drag and drop, virtual lists, animated numbers, state, theme toggle | Read `~/.claude/skills/pick-ui-library/SKILL.md` | — |

**Magic UI limits:** marketing and landing pages only. One or two effects per page. Never inside forms, tables or app dashboards. Every effect must respect `prefers-reduced-motion`.

## 4. Mantine stack equivalents

| Need | Mantine |
|---|---|
| ⌘K palette | `@mantine/spotlight` |
| Toasts | `@mantine/notifications` |
| Drawer | `Drawer` from `@mantine/core` (`position="bottom"`) |
| Charts, KPI | `@mantine/charts` (Recharts inside), `Paper` + `Text` for KPI cards |
| Forms, dates | `@mantine/form`, `@mantine/dates` |
| Icons | `@tabler/icons-react` (Mantine's own docs use Tabler) |

Docs: `https://mantine.dev/llms.txt`.

## 5. Order with the other design skills

1. **Direction** — a new look: `frontend-design`. An existing product: follow its `DESIGN.md` or current tokens.
2. **Components** — `shadcn` skill (if `components.json`), else the kit docs below.
3. **Motion** — `animate` or `emil-design-eng`. Showpiece effects: `magic-ui`.
4. **Charts** — `dataviz`, then shadcn `chart` or `@mantine/charts`.
5. **Review and polish** — `impeccable` (critique, audit, polish). Alignment: `gridlines`.

## 6. Docs

If the `context7` tools are connected, use them. Else fetch these files:

| Library | Docs for agents |
|---|---|
| shadcn/ui | `https://ui.shadcn.com/llms.txt` |
| Base UI | `https://base-ui.com/llms.txt` |
| Radix Primitives | `https://www.radix-ui.com/primitives/docs` (no llms.txt) |
| Magic UI | `https://magicui.design/llms.txt` |
| Mantine | `https://mantine.dev/llms.txt` |
| daisyUI | `https://daisyui.com/llms.txt` |
| Storybook | `https://storybook.js.org/llms.txt` |
| Tabler Icons | `https://tabler.io/llms.txt` |
| Tailwind CSS | `https://tailwindcss.com/docs` (no llms.txt) |
| Recharts | `https://recharts.github.io` (no llms.txt) |
| Sonner, Vaul, cmdk | `https://sonner.emilkowal.ski`, `https://vaul.emilkowal.ski`, `https://cmdk.paco.me` |

## Common mistakes

| Mistake | Fix |
|---|---|
| `@radix-ui/*` added to a Base UI shadcn project (or the reverse) | Use the shadcn component for the project's base. |
| Sonner added to a Base UI shadcn project | shadcn `toast`. |
| Mantine or daisyUI added next to shadcn | One kit. Use the shadcn equivalent. |
| `npm i @tremor/react` | shadcn `card` + `chart`. |
| `npm i cmdk` or `npm i vaul` and a hand-built wrapper | `npx shadcn@latest add command` / `drawer`. |
| Second icon package | The configured `iconLibrary`. |
| Hand-written toast, dialog or focus trap | The kit's component. |
| Magic UI glow in an app screen, or three effects on one page | One effect, marketing pages only. |
| Storybook installed for a few components | A dev-only `/design` route. Storybook adds a second build and many dev deps. |
