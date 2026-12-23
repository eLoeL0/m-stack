# m-stack

Our own skills, commands, and rules for Claude Code and Codex. Private: do not make it public. It names clients' ticket tools and the server.

Claude Code and Codex read these files through links, so a change here works at once in every project.

## What is here

| Folder | What it is | Live? |
|---|---|---|
| `skills/` | `engineer`, `engineer-codex`, `teamwork`, `teamwork-light`, `teamwork-codex`, `ticket`, `ticket-light`, `ticket-find`, `ui-stack`, `video-edit-flow`, `gridlines` | Yes, linked |
| `commands/` | `/buildcheck`, `/design-duel`, `/handoff`, `/safemode`, `/jev-router` | Yes, linked |
| `claude/` | `CLAUDE.md` (the rules), the writing guide, hooks, helper scripts, the status line, the Figma links | Yes, linked |
| `claude/settings.example.json` | A copy of `~/.claude/settings.json` from 21.12.2026, without the GitHub token | No, copy |
| `codex/` | `AGENTS.md` (the Codex rules) and the Codex version of `teamwork` | Yes, linked |
| `tools/jev-router/` | Picks a worker model for a task. `/jev-router` runs it | Yes |
| `efirma-copies/` | Skills and commands that work only with the code of the eFirma project (`/git:*`, `/import`, `cz-fy-run`, and more) | No, copies from 21.12.2026. The live files are in the eFirma repo |

## Change something

1. Edit the file in this folder, not the link.
2. Commit it here and push it to `origin main` in the same turn. Never commit a password or a token. Never merge a skill change into eFirma, eFaktura, or another project.

`engineer` and `engineer-codex` are siblings: change both. The polish guide for UI work (`references/polish.md`, `scripts/polish-*.mjs`) exists once, in `skills/engineer`. After a change in `skills/teamwork/references/deepswe-routing.md`, change `tools/jev-router/cells.ts` too, then run `pnpm test` in `tools/jev-router`.

## Set up on a new Mac

1. Clone this repo to `~/Projects/m-stack`.
2. Run `bash install.sh`. It only makes links. It stops if a real file is in the way.
3. Copy `claude/settings.example.json` to `~/.claude/settings.json` and put your token in place of `SET-ME`.
4. Run `pnpm install` in `tools/jev-router`.

The `ticket` skills also need the eFaktura checkout: their database and screenshot scripts live there.

## Left out on purpose

- `daily-report`.
- Skills made by other people (`animate`, `shadcn`, `graphify`, `extract-taste`, `catch-up`, and more).
- The eFaktura team skills (`efaktura-*`, `ticket-agent`, `ticket-work`, `sales-reply`). They live in the eFaktura repo.
- `~/.claude/teamwork-ledger.md`, the memory files, and all session history.
